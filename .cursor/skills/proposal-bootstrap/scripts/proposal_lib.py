#!/usr/bin/env python3
"""Parse research_proposal_*.md into a proposal_manifest dict."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ARXIV_RE = re.compile(
    r"(?:arXiv\s*[:\s]\s*)(\d{4}\.\d{4,5}(?:v\d+)?)",
    re.IGNORECASE,
)
ARXIV_BARE_RE = re.compile(r"\b(\d{4}\.\d{4,5}(?:v\d+)?)\b")
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,3})\s+(.*\S)\s*$")
FIELD_RE = re.compile(
    r"^\*\*(Working title|Secondary title(?:\s*\([^)]+\))?|Base theory|"
    r"One added ingredient|Two added ingredients|Added ingredients|Date)\.\*\*\s*(.*)$",
    re.IGNORECASE,
)
CN_HEADER_KEYS = {
    "工作标题": "working_title",
    "次标题": "secondary_title",
    "基线理论": "base_theory",
    "基线论文": "base_theory",
    "日期": "date",
}
HEADER_TABLE_RE = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|")
RQ_RE = re.compile(r"\*\*(RQ\s*\d+)\.?\*\*[.：:]*\s*(.*)")
INVENTORY_ID_RE = re.compile(
    r"^([A-Za-z]\d+(?:[′']+)?)(?:\s*[–-]\s*([A-Za-z]\d+(?:[′']+)?))?$"
)
CLAIM_HEAD_RE = re.compile(
    r"^(Theorem|Lemma|Corollary|Proposition|Remark)\s+"
    r"([A-Za-z]\d*(?:[′']+)?(?:\.\d+)?)\s*"
    r"(?:\(([^)]*)\))?\s*"
    r"(?:[-—–.]\s*(.*))?$",
    re.IGNORECASE,
)
BOLD_CLAIM_RE = re.compile(
    r"^\*\*(Theorem|Lemma|Corollary|Proposition)\s+"
    r"([A-Za-z]\d*(?:[′']+)?(?:\.\d+)?)",
    re.IGNORECASE,
)
LEMMA_MENTION_RE = re.compile(
    r"\bLems?(?:\s+|\.\s*)([S]\.\d+(?:\s*[–-]\s*[S]\.\d+)?)",
    re.IGNORECASE,
)
SOFT_CLASS_RE = re.compile(
    r"F\s*_\s*(?:\{\\mathrm\{soft\}\}|{\\mathrm\{soft\}}|\\mathrm\{soft\}|\{soft\})",
    re.IGNORECASE,
)
QUANT_CLASS_RE = re.compile(
    r"F\s*_\s*(?:\{\\mathrm\{quant\}\}|{\\mathrm\{quant\}}|\\mathrm\{quant\}|\{quant\})",
    re.IGNORECASE,
)

KIND_PREFIX = {
    "theorem": "THM",
    "lemma": "LEM",
    "corollary": "COR",
    "proposition": "PROP",
    "remark": "REM",
}

OPTIONAL_DEST_RE = re.compile(
    r"contrast|positioning|empirical|motivation|not a theorem|"
    r"optional adaptivity|discussion only|phenomen",
    re.IGNORECASE,
)
CORE_ROLE_RE = re.compile(
    r"method|template|approximation|oracle|covering|alphabet|"
    r"\bIW\b|glue|baseline|composition|quantiz",
    re.IGNORECASE,
)
CONTRAST_ROLE_RE = re.compile(
    r"contrast|atlas|posterior|empirical|flatness|QAT",
    re.IGNORECASE,
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def slug_from_path(path: Path) -> str:
    name = path.stem
    name = re.sub(r"^research_proposal_", "", name, flags=re.IGNORECASE)
    return name.replace("_", "-")


def strip_section_number(title: str) -> str:
    t = title.strip()
    t = re.sub(r"^\d+\.\s*", "", t)
    t = t.replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", t).strip()


def heading_key(title: str) -> str:
    t = strip_section_number(title).lower()
    t_raw = strip_section_number(title)
    # Bilingual / Chinese proposal titles (match before generic 附录 → appendix).
    bilingual = (
        ("附录导航", "proof_draft_map"),
        ("证明草稿", "proof_draft_map"),
        ("待证定理", "main_claims"),
        ("定理清单", "main_claims"),
        ("相关文献", "related_work"),
        ("文献定位", "related_work"),
        ("研究动机", "motivation"),
        ("问题陈述", "problem"),
        ("形式化框架", "problem"),
        ("假设包", "assumptions"),
        ("技术路线", "roadmap"),
        ("实验计划", "experiments"),
        ("研究计划", "roadmap"),
    )
    for needle, key in bilingual:
        if needle in t_raw:
            return key
    checks = (
        ("motivation and gap", "motivation"),
        ("problem statement", "problem"),
        ("related work", "related_work"),
        ("main claims", "main_claims"),
        ("technical roadmap", "roadmap"),
        ("assumption package", "assumptions"),
        ("experiments", "experiments"),
        ("immediate next step", "immediate_next"),
        ("proof drafts (map)", "proof_draft_map"),
        ("proof drafts", "proof_draft_map"),
    )
    for needle, key in checks:
        if needle in t:
            if key == "experiments" and ("appendix" in t or "附录" in t_raw):
                continue
            return key
    if (
        t.startswith("appendix")
        or t_raw.startswith("附录")
        or re.match(r"^[a-z][′']+\.\d+", t)
    ):
        return "appendix"
    return ""


def extract_arxiv(text: str) -> str:
    if not text:
        return ""
    m = ARXIV_RE.search(text)
    if m:
        return m.group(1)
    return ""


def extract_doi(text: str) -> str:
    if not text:
        return ""
    m = DOI_RE.search(text)
    return m.group(1) if m else ""


def prime_suffix(label: str) -> tuple[str, str]:
    n = 0
    while label.endswith("′") or label.endswith("'"):
        label = label[:-1]
        n += 1
    suffix = {1: "-PRIME", 2: "-DPRIME", 3: "-TPRIME"}.get(n, "")
    return label, suffix


def canon_label(raw: str, kind: str) -> str:
    raw = raw.strip()
    raw, suffix = prime_suffix(raw)
    m = re.match(r"^([A-Za-z])\.(\d+)$", raw)
    if m:
        letter, num = m.group(1).upper(), m.group(2)
        if kind == "lemma" and letter == "S":
            return f"{letter}{num}{suffix}"
        return f"{letter}-{num}{suffix}"
    return f"{raw.upper()}{suffix}"


def obligation_id(kind: str, raw_label: str) -> str:
    prefix = KIND_PREFIX[kind]
    return f"{prefix}-{canon_label(raw_label, kind)}"


def split_table_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_table_sep(line: str) -> bool:
    s = line.strip()
    return bool(s) and set(s.replace("|", "").replace(":", "").replace("-", "").replace(" ", "")) == set()


def parse_tables(block: str) -> list[list[list[str]]]:
    tables: list[list[list[str]]] = []
    current: list[list[str]] = []
    for line in block.splitlines():
        if "|" in line:
            if is_table_sep(line):
                continue
            current.append(split_table_row(line))
        elif current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def md_cells_plain(text: str) -> str:
    t = re.sub(r"\*\*", "", text)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    return t.strip()


def split_paper_cell(cell: str) -> list[str]:
    cell = md_cells_plain(cell)
    if not cell:
        return []
    parts = re.split(r"\s*;\s*", cell)
    return [p for p in parts if p]


def class_languages(text: str) -> list[str]:
    found: list[str] = []
    if SOFT_CLASS_RE.search(text):
        found.append("F_soft")
    if QUANT_CLASS_RE.search(text):
        found.append("F_quant")
    return found


def first_paragraph(text: str, limit: int = 400) -> str:
    parts = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not parts:
        return ""
    blob = parts[0]
    blob = re.sub(r"\s+", " ", blob)
    return blob[:limit]


def extract_method(text: str) -> str:
    m = re.search(r"\*\*Method\.\*\*\s*(.+)", text, re.IGNORECASE | re.DOTALL)
    if not m:
        return ""
    rest = m.group(1).strip()
    rest = rest.split("\n\n")[0]
    return re.sub(r"\s+", " ", rest)[:400]


def looks_optional(paren: str, title: str) -> bool:
    blob = f"{paren} {title}".lower()
    return "optional" in blob


def looks_positioning(paren: str, title: str) -> bool:
    blob = f"{paren} {title}".lower()
    return "positioning" in blob or "not a theorem" in blob


def strip_md_emphasis(text: str) -> str:
    t = (text or "").strip()
    t = re.sub(r"^[*_]+|[*_]+$", "", t)
    return t.strip()


def split_inventory_labels(cell: str) -> list[str]:
    raw = md_cells_plain(cell)
    raw = re.sub(r"^(Theorem|Lemma|Corollary|Proposition|Remark)\s+", "", raw, flags=re.I)
    m = INVENTORY_ID_RE.match(raw)
    if not m:
        return []
    labels = [m.group(1)]
    if m.group(2):
        labels.append(m.group(2))
    return labels


def kind_from_inventory(content: str, status: str, n_labels: int) -> str:
    blob = f"{content} {status}"
    if n_labels > 1 and re.search(r"推论|corollary", blob, re.I):
        return "corollary"
    if re.search(r"推论|corollary", blob, re.I) and re.search(r"并入|of\s+A2", blob, re.I):
        return "corollary"
    return "theorem"


def extract_inventory_claims(main: str) -> list[tuple[dict[str, Any], str]]:
    """Theorem-inventory tables (e.g. | **A2** | N–P ⇒ AUROC | ✅ 附录 C |)."""
    out: list[tuple[dict[str, Any], str]] = []
    for table in parse_tables(main):
        if not table:
            continue
        start = 0
        head = [md_cells_plain(c).lower() for c in table[0]]
        if any(h in {"定理", "theorem", "项目"} for h in head):
            start = 1
        for row in table[start:]:
            if not row:
                continue
            labels = split_inventory_labels(row[0])
            if not labels:
                continue
            content = md_cells_plain(row[1] if len(row) > 1 else "")
            status = md_cells_plain(row[2] if len(row) > 2 else "")
            app_m = re.search(r"附录\s*([A-Za-z])|appendix\s+([A-Za-z])", status, re.I)
            appendix = (app_m.group(1) or app_m.group(2)).upper() if app_m else ""
            kind = kind_from_inventory(content, status, len(labels))
            for lab in labels:
                rec = {
                    "id": obligation_id(kind, lab),
                    "kind": kind,
                    "raw_label": lab,
                    "title": content,
                    "optional": looks_optional("", content) or "optional" in status.lower(),
                    "positioning_only": looks_positioning("", content),
                    "statement_excerpt": content,
                    "method": "",
                    "appendix_ref": appendix,
                    "class_language": class_languages(content),
                }
                out.append((rec, content))
    return out


def extract_bullet_citations(related: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    role = "related_work"
    for line in related.splitlines():
        hm = HEADING_RE.match(line)
        if hm:
            role = strip_section_number(hm.group(2))
            continue
        s = line.strip()
        if not s.startswith(("-", "*")):
            continue
        paper = re.sub(r"^[\-\*]\s*", "", s)
        if len(md_cells_plain(paper)) < 8:
            continue
        items.append(
            {
                "role": role,
                "cite": md_cells_plain(paper)[:400],
                "arxiv_id": extract_arxiv(paper),
                "doi": extract_doi(paper),
                "dest": "optional",
            }
        )
    return items


def first_author_token(cite: str) -> str:
    first = re.split(r"[–—,;]", cite)[0]
    token = re.sub(r"[^A-Za-z]", "", first.split()[0] if first.split() else "")
    return token.lower()


def route_dest(role: str, cite: str, is_base: bool, method_blob: str) -> str:
    if is_base:
        return "reference"
    role_l = role.lower()
    token = first_author_token(cite)
    if token and len(token) >= 4 and token in (method_blob or "").lower():
        if OPTIONAL_DEST_RE.search(role) or CONTRAST_ROLE_RE.search(role):
            # still optional when the role is explicitly contrast / empirical
            if CONTRAST_ROLE_RE.search(role) and not CORE_ROLE_RE.search(role):
                return "optional"
        else:
            return "core"
        return "core"
    if OPTIONAL_DEST_RE.search(role) or CONTRAST_ROLE_RE.search(role):
        if "baseline" in role_l or "base)" in role_l or role_l.endswith("base"):
            return "core"
        return "optional"
    if CORE_ROLE_RE.search(role):
        return "core"
    return "optional"


def expand_lemma_span(span: str) -> list[str]:
    span = span.replace(" ", "")
    m = re.match(r"S\.(\d+)[–-]S\.(\d+)", span, re.IGNORECASE)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return [f"S.{i}" for i in range(a, b + 1)]
    m = re.match(r"S\.(\d+)$", span, re.IGNORECASE)
    if m:
        return [f"S.{m.group(1)}"]
    return []


def expand_claim_span(span: str) -> list[str]:
    """Expand A3–A4 / D1-D2 (same letter) into individual labels."""
    span = span.replace(" ", "")
    lemmas = expand_lemma_span(span)
    if lemmas:
        return lemmas
    m = re.match(
        r"^([A-Za-z])(\d+)(?:[′']+)?[–-](?:([A-Za-z])(\d+)(?:[′']+)?)$",
        span,
    )
    if m:
        a_let, a_n, b_let, b_n = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
        if a_let.upper() == b_let.upper() and a_n <= b_n:
            return [f"{a_let}{i}" for i in range(a_n, b_n + 1)]
    return [span]


def parse_proposal(
    text: str,
    source_path: Path,
    *,
    base_arxiv: str = "",
    base_doi: str = "",
) -> dict[str, Any]:
    lines = text.splitlines()
    sections: list[tuple[int, int, str, str]] = []
    # level, start_line, raw_title, key
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2).strip()
        sections.append((level, i, title, heading_key(title)))

    def body_after(start: int, min_level: int) -> str:
        end = len(lines)
        for level, idx, _title, _key in sections:
            if idx > start and level <= min_level:
                end = idx
                break
        return "\n".join(lines[start + 1 : end])

    header_fields: dict[str, str] = {}
    working_from_h2 = ""
    for i, line in enumerate(lines[:40]):
        hm = HEADING_RE.match(line)
        if hm and len(hm.group(1)) == 2 and hm.group(2).strip().lower() != "research proposal":
            if not working_from_h2:
                working_from_h2 = hm.group(2).strip()
        fm = FIELD_RE.match(line)
        if fm:
            key = fm.group(1).lower()
            if key.startswith("working"):
                header_fields["working_title"] = fm.group(2).strip()
            elif key.startswith("secondary"):
                header_fields["secondary_title"] = fm.group(2).strip()
            elif key.startswith("base"):
                header_fields["base_theory"] = fm.group(2).strip()
            elif "ingredient" in key:
                header_fields.setdefault("ingredients", fm.group(2).strip())
            elif key.startswith("date"):
                header_fields["date"] = fm.group(2).strip()
        tm = HEADER_TABLE_RE.match(line)
        if tm:
            cn_key = CN_HEADER_KEYS.get(tm.group(1).strip())
            if cn_key and cn_key not in header_fields:
                header_fields[cn_key] = strip_md_emphasis(tm.group(2))

    region: dict[str, str] = {}
    region_level: dict[str, int] = {}
    for level, idx, title, key in sections:
        if not key or key == "appendix":
            continue
        if key in region and key != "appendix":
            continue
        region[key] = body_after(idx, level)
        region_level[key] = level

    rqs: list[dict[str, str]] = []
    for m in RQ_RE.finditer(region.get("motivation", "") + "\n" + region.get("problem", "")):
        rqs.append({"id": re.sub(r"\s+", "", m.group(1).upper()), "text": m.group(1) and m.group(2).strip()})

    citation_map: list[dict[str, Any]] = []
    related = region.get("related_work", "")
    tables = parse_tables(related)
    if tables:
        rows = tables[0]
        header = [h.lower() for h in rows[0]]
        data_rows = rows[1:] if any("role" in h or "paper" in h for h in header) else rows
        for row in data_rows:
            if len(row) < 2:
                continue
            role, papers = row[0], row[1]
            if role.lower() in {"role", "papers"}:
                continue
            for paper in split_paper_cell(papers):
                citation_map.append(
                    {
                        "role": md_cells_plain(role),
                        "cite": paper,
                        "arxiv_id": extract_arxiv(paper) or extract_arxiv(role),
                        "doi": extract_doi(paper),
                        "dest": "optional",
                    }
                )
    if not citation_map:
        citation_map.extend(extract_bullet_citations(related))

    claims: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    main = region.get("main_claims", "")
    main_lines = main.splitlines()
    claim_blocks: list[tuple[dict[str, Any], str]] = []
    i = 0
    while i < len(main_lines):
        line = main_lines[i]
        hm = HEADING_RE.match(line)
        raw_head = hm.group(2).strip() if hm and len(hm.group(1)) >= 3 else ""
        cm = CLAIM_HEAD_RE.match(raw_head) if raw_head else None
        bm = None if cm else BOLD_CLAIM_RE.match(line.strip())
        if cm or bm:
            if cm:
                kind = cm.group(1).lower()
                raw_label = cm.group(2)
                paren = cm.group(3) or ""
                title = (cm.group(4) or "").strip()
            else:
                kind = bm.group(1).lower()
                raw_label = bm.group(2)
                paren = ""
                title = re.sub(r"^\*\*[^*]+\*\*\s*", "", line.strip())
                title = title.strip(" .:—–-")
            j = i + 1
            while j < len(main_lines):
                nxt = HEADING_RE.match(main_lines[j])
                if nxt and len(nxt.group(1)) <= 3 and CLAIM_HEAD_RE.match(nxt.group(2).strip() if len(nxt.group(1)) >= 3 else ""):
                    if len(nxt.group(1)) >= 3:
                        break
                if nxt and len(nxt.group(1)) <= 2:
                    break
                if BOLD_CLAIM_RE.match(main_lines[j].strip()) and j > i:
                    break
                j += 1
            block = "\n".join(main_lines[i + 1 : j])
            oid = obligation_id(kind, raw_label)
            rec = {
                "id": oid,
                "kind": kind,
                "raw_label": raw_label,
                "title": title,
                "optional": looks_optional(paren, title + " " + raw_head),
                "positioning_only": looks_positioning(paren, title),
                "statement_excerpt": first_paragraph(block),
                "method": extract_method(block),
                "appendix_ref": "",
                "class_language": class_languages(block),
            }
            claim_blocks.append((rec, block))
            i = j
            continue
        i += 1

    if not claim_blocks:
        claim_blocks.extend(extract_inventory_claims(main))

    for rec, _block in claim_blocks:
        if rec["id"] in seen_ids:
            rec = dict(rec)
        seen_ids.add(rec["id"])
        claims.append(rec)

    roadmap = region.get("roadmap", "")
    for m in LEMMA_MENTION_RE.finditer(roadmap + "\n" + main):
        for lab in expand_lemma_span(m.group(1)):
            oid = obligation_id("lemma", lab)
            if oid not in seen_ids:
                seen_ids.add(oid)
                claims.append(
                    {
                        "id": oid,
                        "kind": "lemma",
                        "raw_label": lab,
                        "title": f"Lemma {lab} (from roadmap)",
                        "optional": False,
                        "positioning_only": False,
                        "statement_excerpt": "",
                        "method": "",
                        "appendix_ref": "",
                        "class_language": [],
                    }
                )

    proof_draft_index: list[dict[str, Any]] = []
    map_body = region.get("proof_draft_map", "")
    for table in parse_tables(map_body):
        rows = table
        header_l = [md_cells_plain(c).lower() for c in rows[0]] if rows else []
        start = (
            1
            if header_l
            and any(
                any(tok in h for tok in ("appendix", "附录", "content", "内容", "theorem"))
                for h in header_l
            )
            else 0
        )
        for row in rows[start:]:
            if len(row) < 2:
                continue
            appendix = md_cells_plain(row[0])
            content = md_cells_plain(row[1] if len(row) > 1 else "")
            src_file = md_cells_plain(row[2] if len(row) > 2 else "")
            kind_m = re.search(
                r"(Theorem|Lemma|Corollary|Proposition|Remark)s?\s+"
                r"([A-Za-z]\d*(?:[′']+)?(?:\.\d+)?(?:\s*[–-]\s*[A-Za-z]\d*(?:[′']+)?(?:\.\d+)?)?)",
                content,
                re.IGNORECASE,
            )
            labels: list[tuple[str, str]] = []
            if kind_m:
                kind = kind_m.group(1).lower().rstrip("s")
                if kind == "lemma" and "s" == kind_m.group(1)[-1].lower():
                    kind = "lemma"
                span = kind_m.group(2)
                inner = re.search(r"(S\.\d+\s*[–-]\s*S\.\d+|S\.\d+)", span, re.I)
                if inner:
                    labels = [("lemma", lab) for lab in expand_lemma_span(inner.group(1))]
                else:
                    for lab in expand_claim_span(span.strip()):
                        labels.append((kind, lab))
            def_m = re.search(r"Definition\s+([A-Za-z]\d+(?:[′']+)?)", content, re.I)
            if def_m:
                labels.append(("theorem", def_m.group(1)))
            uniq_labels: list[tuple[str, str]] = []
            seen_lab: set[str] = set()
            for kind, lab in labels:
                key = obligation_id(kind, lab)
                if key in seen_lab:
                    continue
                seen_lab.add(key)
                uniq_labels.append((kind, lab))
            labels = uniq_labels
            if not labels:
                if re.search(r"合成|核对|文献|survey|导航", content, re.I):
                    continue
                # Appendix S.3 → Lemma S.3; Appendix A′ → Theorem A′
                am = re.match(
                    r"^(?:Appendix\s+)?([A-Za-z]\d*(?:[′']+)?(?:\.\d+)?)$",
                    appendix,
                    re.IGNORECASE,
                )
                if am:
                    lab = am.group(1)
                    kind = "lemma" if re.match(r"S\.\d+", lab, re.I) else "theorem"
                    labels.append((kind, lab))
            for kind, lab in labels:
                oid = obligation_id(kind, lab)
                proof_draft_index.append(
                    {
                        "obligation_id": oid,
                        "appendix": appendix,
                        "anchor": f"Appendix {appendix}" if not appendix.lower().startswith("appendix") else appendix,
                        "source_file": src_file,
                        "status": "working_draft_unverified",
                    }
                )
                for rec in claims:
                    if rec["id"] == oid and not rec["appendix_ref"]:
                        rec["appendix_ref"] = appendix

    # Extra lemmas named only in the map (e.g. S.3)
    for seed in proof_draft_index:
        if seed["obligation_id"] not in seen_ids:
            seen_ids.add(seed["obligation_id"])
            lab = seed["obligation_id"].split("-", 1)[-1]
            kind = next(
                (k for k, p in KIND_PREFIX.items() if seed["obligation_id"].startswith(p + "-")),
                "lemma",
            )
            claims.append(
                {
                    "id": seed["obligation_id"],
                    "kind": kind,
                    "raw_label": lab,
                    "title": f"{kind} {lab} (from proof-draft map)",
                    "optional": False,
                    "positioning_only": False,
                    "statement_excerpt": "",
                    "method": "",
                    "appendix_ref": seed["appendix"],
                    "class_language": [],
                }
            )

    experiments = {"present": False, "items": []}
    if "experiments" in region:
        experiments["present"] = True
        for raw in region["experiments"].splitlines():
            s = raw.strip()
            if s.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "-", "*")):
                item = re.sub(r"^[\d.\-\*]+\s*", "", s)
                item = re.sub(r"\*\*", "", item)
                if item:
                    experiments["items"].append(item)

    assumptions: list[str] = []
    for raw in region.get("assumptions", "").splitlines():
        s = raw.strip()
        if s.startswith("**") and s.endswith("**") is False:
            assumptions.append(re.sub(r"\*\*", "", s))
        elif s.startswith(("**Shift", "**Target", "**Noise", "**Quant", "**Estimation", "- ")):
            assumptions.append(re.sub(r"^\-\s*", "", re.sub(r"\*\*", "", s)))

    base_cite = header_fields.get("base_theory", "")
    resolved_arxiv = (base_arxiv or extract_arxiv(base_cite)).strip()
    resolved_doi = (base_doi or extract_doi(base_cite)).strip()
    year_m = re.search(r"\b(19|20)\d{2}\b", base_cite)

    method_blob = " ".join(c.get("method", "") for c in claims)
    base_tokens = {t.lower() for t in re.findall(r"[A-Za-z]{4,}", base_cite)} | (
        {"yang"} if "yang" in base_cite.lower() else set()
    )
    for item in citation_map:
        cite_l = item["cite"].lower()
        is_base = False
        if resolved_arxiv and item["arxiv_id"] == resolved_arxiv:
            is_base = True
        elif base_tokens and any(tok in cite_l for tok in base_tokens if tok not in {"with", "from", "that", "this"}):
            # Yang–Srebro vs Yang; Schmidt-Hieber vs schmidt
            last_names = [t for t in base_tokens if t[0].isupper() or t in {"yang", "srebro", "hieber", "schmidt"}]
            if any(n in cite_l for n in ("yang", "srebro", "schmidt", "hieber")):
                is_base = True
        item["dest"] = route_dest(item["role"], item["cite"], is_base, method_blob)

    if resolved_arxiv or base_cite:
        already = any(c.get("dest") == "reference" for c in citation_map)
        if not already:
            citation_map.insert(
                0,
                {
                    "role": "Base theory",
                    "cite": base_cite or "Base theory",
                    "arxiv_id": resolved_arxiv,
                    "doi": resolved_doi,
                    "dest": "reference",
                },
            )
        else:
            for c in citation_map:
                if c.get("dest") == "reference" and not c.get("arxiv_id"):
                    c["arxiv_id"] = resolved_arxiv
                    c["doi"] = c.get("doi") or resolved_doi

    conflicts = detect_conflicts(
        claims=claims,
        text=text,
        main=main,
        resolved_arxiv=resolved_arxiv,
        resolved_doi=resolved_doi,
        proof_draft_index=proof_draft_index,
        source_path=source_path,
    )

    depth = "full" if experiments["present"] else "focused"

    return {
        "schema_version": "1.0",
        "package": "proposal-bootstrap",
        "source_path": str(source_path).replace("\\", "/"),
        "slug": slug_from_path(source_path),
        "working_title": header_fields.get("working_title") or working_from_h2,
        "secondary_title": header_fields.get("secondary_title", ""),
        "date": header_fields.get("date", ""),
        "base_paper": {
            "cite": base_cite,
            "title": working_from_h2,
            "arxiv_id": resolved_arxiv,
            "doi": resolved_doi,
            "year": int(year_m.group(0)) if year_m else None,
        },
        "added_ingredients": [header_fields["ingredients"]] if header_fields.get("ingredients") else [],
        "research_questions": rqs,
        "citation_map": citation_map,
        "claims": claims,
        "assumptions": assumptions,
        "roadmap": roadmap.strip()[:2000],
        "experiments": experiments,
        "depth_default": depth,
        "proof_draft_index": proof_draft_index,
        "conflicts": conflicts,
    }


def detect_conflicts(
    *,
    claims: list[dict[str, Any]],
    text: str,
    main: str,
    resolved_arxiv: str,
    resolved_doi: str,
    proof_draft_index: list[dict[str, Any]],
    source_path: Path,
) -> list[dict[str, Any]]:
    conflicts: list[dict[str, Any]] = []
    n = 1

    def add(severity: str, kind: str, message: str, locations: list[str]) -> None:
        nonlocal n
        conflicts.append(
            {
                "id": f"CFL-{n:03d}",
                "severity": severity,
                "kind": kind,
                "message": message,
                "locations": locations,
            }
        )
        n += 1

    if not resolved_arxiv and not resolved_doi:
        add(
            "block",
            "missing_base_identifier",
            "Base theory has no arXiv id or DOI. Pass --base-arxiv / --base-doi after the user confirms; do not guess.",
            ["header:Base theory"],
        )

    ids = [c["id"] for c in claims]
    if len(ids) != len(set(ids)):
        add("block", "duplicate_obligation_id", "Two claims normalized to the same obligation id.", ["main_claims"])

    # Per-claim §4 vs appendix class language
    appendix_blocks: dict[str, str] = {}
    for m in re.finditer(
        r"^##\s+(?:Appendix\s+|附录\s*)?([A-Za-z]\d*(?:[′']+)?)[.\s—–-].+$",
        text,
        re.MULTILINE,
    ):
        lab = md_cells_plain(m.group(1))
        start = m.start()
        appendix_blocks[lab] = text[start : start + 2500]

    for rec in claims:
        if rec.get("positioning_only"):
            continue
        app = rec.get("appendix_ref") or ""
        app_text = ""
        for key, blob in appendix_blocks.items():
            if app and (app == key or app in key or key in app):
                app_text = blob
                break
            if rec["id"].endswith(canon_label(rec.get("raw_label", ""), rec["kind"])):
                if rec["raw_label"].replace("′", "'") in key.replace("′", "'"):
                    app_text = blob
                    break
        body_lang = set(rec.get("class_language") or [])
        app_lang = set(class_languages(app_text)) if app_text else set()
        if body_lang and app_lang and body_lang != app_lang:
            add(
                "block",
                "class_language_mismatch",
                f"{rec['id']}: main-claims class {sorted(body_lang)} vs appendix class {sorted(app_lang)}.",
                [f"main_claims:{rec['id']}", f"appendix:{app or rec['id']}"],
            )

    # Softmax-VC style: A′ appendix titled quantized while §4 is truncated softmax
    if "THM-A-PRIME" in ids:
        if re.search(r"quantized\s+softmax", text, re.I) and re.search(
            r"truncated\s+\(clipped\)\s+softmax|truncated softmax", main, re.I
        ):
            if not any(c["kind"] == "class_language_mismatch" for c in conflicts):
                add(
                    "block",
                    "class_language_mismatch",
                    "Theorem A′ is stated for truncated softmax in §4 but appendix / draft language also treats quantized softmax as a class.",
                    ["main_claims:THM-A-PRIME", "Appendix A′"],
                )

    seed_ids = {s["obligation_id"] for s in proof_draft_index}
    for rec in claims:
        if rec["kind"] in {"theorem", "lemma", "corollary", "proposition"} and not rec.get("positioning_only"):
            if rec["id"] not in seed_ids and rec.get("kind") == "theorem":
                add(
                    "warning",
                    "missing_proof_seed",
                    f"{rec['id']} has no proof-draft map row.",
                    [f"main_claims:{rec['id']}"],
                )

    return conflicts


def blocking_conflicts(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    return [c for c in manifest.get("conflicts") or [] if c.get("severity") == "block"]


def seed_index_from_manifest(manifest: dict[str, Any], proposal_rel: str) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "package": "proposal-bootstrap",
        "policy": "seed_later",
        "proposal_path": proposal_rel,
        "seeds": [
            {
                "obligation_id": s["obligation_id"],
                "source": proposal_rel,
                "anchor": s.get("anchor") or s.get("appendix") or "",
                "source_file": s.get("source_file") or "",
                "status": "working_draft_unverified",
            }
            for s in manifest.get("proof_draft_index") or []
        ],
    }


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
