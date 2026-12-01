"""Content-addressed obligation fact graph.

Facts are lemma/theorem/proposition ids from proof_obligations.json.
Statement hashes come from theory/statements/*.md (fallback: JSON title).
Only proof-verification may set closure=closed. Hash drift reopens descendants.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "1.1"
PACKAGE = "proof-drafting"
CLOSERS = {"proof-verification"}
CLOSURE_STATES = {"open", "drafted", "closed", "reopened", "blocked"}
OBLIGATION_HEADING = re.compile(
    r"^##\s+`?(?P<id>(?:LEM|THM|PROP|COR)-[A-Z0-9-]+)",
    re.MULTILINE,
)
ASSUMPTION_HEADING = re.compile(
    r"^\*\*(?P<id>(?:A|S)-[A-Za-z0-9-]+)\b",
    re.MULTILINE,
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\$\$+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def statement_hash(text: str) -> str:
    digest = hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def split_sections(text: str, heading_re: re.Pattern[str]) -> dict[str, str]:
    matches = list(heading_re.finditer(text))
    out: dict[str, str] = {}
    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[match.group("id")] = text[start:end]
    return out


def collect_statement_bodies(workspace: Path) -> dict[str, str]:
    bodies: dict[str, str] = {}
    statements = workspace / "theory" / "statements"
    if statements.is_dir():
        for path in sorted(statements.glob("*.md")):
            bodies.update(split_sections(path.read_text(encoding="utf-8"), OBLIGATION_HEADING))
    assumptions = workspace / "theory" / "assumptions.md"
    if assumptions.is_file():
        bodies.update(split_sections(assumptions.read_text(encoding="utf-8"), ASSUMPTION_HEADING))
    return bodies


def iter_registry_items(obligations: dict) -> list[dict]:
    items: list[dict] = []
    for kind in ("lemmas", "theorems"):
        for row in obligations.get(kind) or []:
            if isinstance(row, dict) and row.get("id"):
                item = dict(row)
                item["_kind"] = "lemma" if kind == "lemmas" else "theorem"
                if str(item["id"]).startswith("PROP-"):
                    item["_kind"] = "proposition"
                items.append(item)
    return items


def module_of(obligations: dict, oid: str) -> str | None:
    for mod in obligations.get("modules") or []:
        if not isinstance(mod, dict):
            continue
        if oid in [str(x) for x in (mod.get("obligations") or [])]:
            return str(mod.get("id"))
    return None


def fallback_body(item: dict) -> str:
    return "\n".join(
        [
            str(item.get("id") or ""),
            str(item.get("title") or ""),
            json.dumps(item.get("depends_on") or [], ensure_ascii=False, sort_keys=True),
        ]
    )


def empty_graph(workspace: Path) -> dict:
    return {
        "schema_version": SCHEMA,
        "package": PACKAGE,
        "workspace": str(workspace.resolve()).replace("\\", "/"),
        "updated_at": "",
        "statement_sources": [
            "theory/statements/lemmas.md",
            "theory/statements/theorems.md",
            "theory/assumptions.md",
        ],
        "facts": [],
        "edges": [],
        "reopened": [],
        "notes": (
            "closure=closed may be written only by proof-verification. "
            "Hash drift reopens a fact and all descendants."
        ),
    }


def facts_by_id(graph: dict) -> dict[str, dict]:
    return {
        str(f["id"]): f
        for f in (graph.get("facts") or [])
        if isinstance(f, dict) and f.get("id")
    }


def descendants(edges: list[dict], root: str) -> set[str]:
    adj: dict[str, list[str]] = {}
    for edge in edges:
        if not isinstance(edge, dict):
            continue
        adj.setdefault(str(edge.get("from")), []).append(str(edge.get("to")))
    seen: set[str] = set()
    stack = list(adj.get(root, []))
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(adj.get(node, []))
    return seen


def topo_ids(items: list[dict]) -> list[str]:
    ids = [str(item["id"]) for item in items]
    idset = set(ids)
    deps = {str(item["id"]): [str(d) for d in (item.get("depends_on") or []) if str(d) in idset] for item in items}
    remaining = set(ids)
    out: list[str] = []
    while remaining:
        ready = [oid for oid in ids if oid in remaining and all(d not in remaining for d in deps[oid])]
        if not ready:
            out.extend(sorted(remaining))
            break
        for oid in ready:
            remaining.remove(oid)
            out.append(oid)
    return out


def rebuild_graph(workspace: Path, previous: dict | None = None) -> dict:
    obl_path = workspace / "theory" / "proof_obligations.json"
    if not obl_path.is_file():
        raise FileNotFoundError(obl_path)
    obligations = load_json(obl_path)
    bodies = collect_statement_bodies(workspace)
    items = iter_registry_items(obligations)
    prev_facts = facts_by_id(previous or {})
    facts: list[dict] = []
    edges: list[dict] = []

    for item in items:
        oid = str(item["id"])
        body = bodies.get(oid) or fallback_body(item)
        hashed = statement_hash(body)
        depends = [str(d) for d in (item.get("depends_on") or [])]
        pred_hashes = {}
        for dep in depends:
            if dep in bodies:
                pred_hashes[dep] = statement_hash(bodies[dep])
            elif any(str(x.get("id")) == dep for x in items):
                other = next(x for x in items if str(x.get("id")) == dep)
                pred_hashes[dep] = statement_hash(fallback_body(other))
        prev = prev_facts.get(oid, {})
        closure = prev.get("closure") if prev.get("closure") in CLOSURE_STATES else "open"
        closed_by = prev.get("closed_by")
        closed_at = prev.get("closed_at")
        draft_status = prev.get("draft_status")
        reopen_reason = prev.get("reopen_reason")
        old_hash = prev.get("statement_hash")
        old_preds = prev.get("predecessor_hashes") or {}
        hash_changed = bool(old_hash) and old_hash != hashed
        pred_changed = bool(old_preds) and old_preds != pred_hashes
        if hash_changed or pred_changed:
            if closure in {"closed", "drafted"}:
                if closure == "closed":
                    closed_by = None
                    closed_at = None
                closure = "reopened"
            reopen_reason = (
                "statement_hash_changed" if hash_changed else "predecessor_hash_changed"
            )
        fact = {
            "id": oid,
            "kind": item.get("_kind"),
            "module": module_of(obligations, oid),
            "depends_on": depends,
            "statement_hash": hashed,
            "hashed_from": "statements" if oid in bodies else "registry_title",
            "draft_status": draft_status,
            "closure": closure,
            "closed_by": closed_by,
            "closed_at": closed_at,
            "reopen_reason": reopen_reason,
            "predecessor_hashes": pred_hashes,
        }
        # close_facts.py rebuilds the graph before signing. Keep prior audit
        # notes when this fact's own hashes did not move.
        if prev.get("verification_notes") and not hash_changed and not pred_changed:
            fact["verification_notes"] = prev["verification_notes"]
        facts.append(fact)
        for dep in depends:
            edges.append({"from": dep, "to": oid})

    reopened: list[str] = []
    by_id = {str(f["id"]): f for f in facts}
    seeds = [
        f
        for f in facts
        if f.get("reopen_reason") in {"statement_hash_changed", "predecessor_hash_changed"}
    ]
    for fact in seeds:
        oid = str(fact["id"])
        reopened.append(oid)
        for child in descendants(edges, oid):
            target = by_id.get(child)
            if not target:
                continue
            if target.get("closure") in {"closed", "drafted"}:
                if target.get("closure") == "closed":
                    target["closed_by"] = None
                    target["closed_at"] = None
                target["closure"] = "reopened"
            if not target.get("reopen_reason"):
                target["reopen_reason"] = f"ancestor_changed:{oid}"
            reopened.append(child)

    graph = empty_graph(workspace)
    graph["updated_at"] = utc_now()
    graph["facts"] = facts
    graph["edges"] = edges
    graph["reopened"] = sorted(set(reopened))
    return graph


def illegal_closures(graph: dict) -> list[str]:
    errors: list[str] = []
    for fact in graph.get("facts") or []:
        if not isinstance(fact, dict):
            continue
        if fact.get("closure") != "closed":
            continue
        closer = fact.get("closed_by")
        if closer not in CLOSERS:
            errors.append(
                f"{fact.get('id')}: closure=closed but closed_by={closer!r} "
                f"(only {sorted(CLOSERS)} may close)"
            )
    return errors


def mark_drafted(graph: dict, obligation_id: str, draft_status: str | None = None) -> dict:
    found = False
    for fact in graph.get("facts") or []:
        if fact.get("id") != obligation_id:
            continue
        found = True
        if fact.get("closure") == "closed":
            raise ValueError(
                f"{obligation_id} is closed; proof-drafting cannot rewrite closure. "
                "Run sync_fact_graph.py after a statement change, or ask proof-verification."
            )
        if fact.get("closure") in {None, "open", "reopened"}:
            fact["closure"] = "drafted"
        if draft_status:
            fact["draft_status"] = draft_status
        fact["reopen_reason"] = None
    if not found:
        raise KeyError(obligation_id)
    graph["updated_at"] = utc_now()
    return graph


def close_fact(
    graph: dict,
    obligation_id: str,
    *,
    closer: str,
    verdict: str,
    notes: str | None = None,
) -> dict:
    if closer not in CLOSERS:
        raise PermissionError(f"{closer} cannot close facts")
    if verdict not in {"closed", "blocked"}:
        raise ValueError("verdict must be closed or blocked")
    found = False
    for fact in graph.get("facts") or []:
        if fact.get("id") != obligation_id:
            continue
        found = True
        fact["closure"] = verdict
        if verdict == "closed":
            fact["closed_by"] = closer
            fact["closed_at"] = utc_now()
            fact["reopen_reason"] = None
        else:
            fact["closed_by"] = closer
            fact["closed_at"] = None
        if notes:
            fact["verification_notes"] = notes
    if not found:
        raise KeyError(obligation_id)
    graph["updated_at"] = utc_now()
    return graph


def next_open_obligation(
    graph: dict,
    *,
    module: str | None = None,
    require_predecessors_closed: bool = False,
) -> str | None:
    all_facts = [f for f in (graph.get("facts") or []) if isinstance(f, dict) and f.get("id")]
    by_all = {str(f["id"]): f for f in all_facts}
    candidates = [f for f in all_facts if module is None or f.get("module") == module]
    for oid in topo_ids(candidates):
        fact = by_all[oid]
        if fact.get("closure") in {"closed", "blocked"}:
            continue
        preds = [str(d) for d in (fact.get("depends_on") or []) if d in by_all]
        if any(by_all[d].get("closure") == "blocked" for d in preds):
            continue
        if require_predecessors_closed and any(
            by_all[d].get("closure") != "closed" for d in preds
        ):
            continue
        return oid
    return None


def graph_path(workspace: Path) -> Path:
    return workspace / "theory" / "fact_graph.json"


def load_or_empty(workspace: Path) -> dict:
    path = graph_path(workspace)
    if path.is_file():
        return load_json(path)
    return empty_graph(workspace)


def hop_first_phase(workspace: Path, module: str | None, obligation_id: str, graph: dict) -> str:
    """Draft unless the hop already has an informal draft and is not reopened."""
    fact = facts_by_id(graph).get(obligation_id, {})
    if fact.get("closure") == "reopened":
        return "draft"
    if fact.get("closure") == "drafted":
        return "formalize"
    status_path = workspace / "theory" / "proofs" / (module or "") / "status.json"
    if status_path.is_file():
        try:
            status = load_json(status_path)
        except json.JSONDecodeError:
            status = {}
        if status.get("status") == "draft_proved":
            return "formalize"
    return "draft"
