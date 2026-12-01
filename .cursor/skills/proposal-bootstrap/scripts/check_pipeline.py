#!/usr/bin/env python3
"""Evaluate pre-manuscript pipeline gates (proposal → manuscript-ready)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
RGR_VALIDATE = SKILL_ROOT.parent / "reference-grounded-research" / "scripts" / "validate_delta_spec.py"
MANIFEST_VALIDATE = HERE / "validate_manifest.py"

DIGEST_HEADINGS = [
    "bibliographic lock",
    "problem setting",
    "notation",
    "definitions",
    "assumptions",
    "main methods",
    "main theorems",
    "proof architecture",
    "experiments",
    "stated limitations",
    "reusable assets",
]

PHASE_ORDER = [
    "inputs",
    "ingest",
    "delta",
    "plans",
    "theory_spec",
    "literature",
    "prove",
    "experiments",
    "manuscript_ready",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def gate(ok: bool, detail: str) -> dict[str, Any]:
    return {"ok": bool(ok), "detail": detail}


def run_validator(script: Path, target: Path) -> tuple[bool, str]:
    if not script.exists() or not target.exists():
        return False, f"missing {script.name if not script.exists() else target}"
    proc = subprocess.run(
        [sys.executable, str(script), str(target)],
        capture_output=True,
        text=True,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode == 0, out.strip().splitlines()[-1] if out.strip() else f"exit {proc.returncode}"


def heading_blob(text: str) -> str:
    return " ".join(re.findall(r"^#{1,3}\s+(.*)$", text, re.M)).lower()


def ids_in_text(text: str) -> set[str]:
    return set(re.findall(r"\b(?:THM|LEM|COR|PROP|REM)-[A-Z0-9-]+", text))


def evaluate(workspace: Path) -> dict[str, Any]:
    ws = workspace
    gates: dict[str, dict[str, Any]] = {}
    inputs = ws / "inputs"
    man_path = inputs / "proposal_manifest.json"
    manifest: dict[str, Any] = {}
    if man_path.exists():
        try:
            manifest = load_json(man_path)
        except json.JSONDecodeError as exc:
            gates["P0.manifest_parse"] = gate(False, str(exc))

    if manifest:
        ok, detail = run_validator(MANIFEST_VALIDATE, man_path)
        gates["P0.manifest"] = gate(ok, detail)
        blocks = [c for c in (manifest.get("conflicts") or []) if c.get("severity") == "block"]
        gates["P0.no_blocking_conflicts"] = gate(
            not blocks,
            "ok" if not blocks else ", ".join(c.get("id", "?") for c in blocks),
        )
        base = manifest.get("base_paper") or {}
        gates["P0.base_id"] = gate(
            bool(base.get("arxiv_id") or base.get("doi")),
            base.get("arxiv_id") or base.get("doi") or "missing",
        )
        stage_claims = [
            c
            for c in (manifest.get("claims") or [])
            if isinstance(c, dict) and not c.get("positioning_only")
        ]
        gates["P0.stage1_claims"] = gate(len(stage_claims) > 0, f"n={len(stage_claims)}")
    else:
        classic = (ws / "digest" / "reference_digest.md").exists()
        gates["P0.manifest"] = gate(
            classic, "classic workspace" if classic else "missing inputs/proposal_manifest.json"
        )
        if classic:
            gates["P0.no_blocking_conflicts"] = gate(True, "classic")
            gates["P0.base_id"] = gate(True, "classic")
            gates["P0.stage1_claims"] = gate(True, "classic")

    idea = inputs / "research_idea.md"
    log = inputs / "DOWNLOAD_LOG.md"
    ref_pdf = inputs / "reference_paper.pdf"
    props = list(inputs.glob("research_proposal*.md")) if inputs.exists() else []
    gates["P0.research_idea"] = gate(idea.exists() and idea.stat().st_size > 80, str(idea))
    gates["P0.proposal_copy"] = gate(
        bool(props) or (ws / "digest" / "reference_digest.md").exists(),
        props[0].name if props else "classic-or-missing",
    )
    gates["P0.download_log"] = gate(log.exists(), str(log))
    gates["P0.reference_pdf"] = gate(
        ref_pdf.exists() and ref_pdf.stat().st_size > 0,
        f"{ref_pdf.stat().st_size} bytes" if ref_pdf.exists() else "missing",
    )
    seed_path = ws / "plans" / "proof_seed_index.json"
    if seed_path.exists():
        ok, detail = run_validator(MANIFEST_VALIDATE, seed_path)
        gates["P0.seed_index"] = gate(ok, detail)
    else:
        classic = (ws / "digest" / "reference_digest.md").exists()
        gates["P0.seed_index"] = gate(classic, "optional on classic" if classic else "missing")

    digest = ws / "digest" / "reference_digest.md"
    if digest.exists():
        blob = heading_blob(digest.read_text(encoding="utf-8"))
        missing = [h for h in DIGEST_HEADINGS if h not in blob]
        gates["P1.digest_headings"] = gate(not missing, "ok" if not missing else f"missing {missing}")
    else:
        gates["P1.digest_headings"] = gate(False, "missing digest/reference_digest.md")
    for rel in (
        "digest/notation_map.json",
        "digest/method_skeleton.json",
        "digest/citation_seeds.json",
    ):
        p = ws / rel
        ok = False
        detail = "missing"
        if p.exists():
            try:
                data = load_json(p)
                ok = isinstance(data, dict)
                if rel.endswith("citation_seeds.json"):
                    n = len(data.get("core_citations") or [])
                    ok = n >= 1
                    detail = f"core_citations={n}"
                else:
                    detail = "parsed"
            except json.JSONDecodeError as exc:
                detail = str(exc)
        gates[f"P1.{p.name}"] = gate(ok, detail)

    delta_path = ws / "delta" / "delta_spec.json"
    delta: dict[str, Any] = {}
    if delta_path.exists():
        ok, detail = run_validator(RGR_VALIDATE, delta_path)
        gates["P2.delta_spec"] = gate(ok, detail)
        try:
            delta = load_json(delta_path)
        except json.JSONDecodeError:
            delta = {}
        if delta and stage_claims_from(manifest):
            cov = obligation_coverage(manifest, delta)
            gates["P2.manifest_obligation_coverage"] = gate(
                cov["missing"] == [],
                "ok" if not cov["missing"] else f"unmapped {cov['missing']}",
            )
        accepted = [d for d in (delta.get("deltas") or []) if d.get("status") == "accepted"]
        empty_fail = [
            d.get("id")
            for d in accepted
            if not (d.get("keep") and d.get("change") and d.get("failure_modes"))
        ]
        gates["P2.accepted_fields"] = gate(not empty_fail, "ok" if not empty_fail else str(empty_fail))
        lit_flag = (delta.get("handoff") or {}).get("literature_evidence")
        gates["P2.literature_flag_present"] = gate(isinstance(lit_flag, bool), str(lit_flag))
    else:
        gates["P2.delta_spec"] = gate(False, "missing")

    theory_plan = ws / "plans" / "theory_plan.md"
    gates["P3.theory_plan"] = gate(
        theory_plan.exists() and theory_plan.stat().st_size > 80,
        str(theory_plan),
    )
    exp_present = bool((manifest.get("experiments") or {}).get("present"))
    exp_plan = ws / "plans" / "experiment_plan.md"
    if exp_present:
        gates["P3.experiment_plan"] = gate(exp_plan.exists(), "required by proposal Experiments")
    else:
        gates["P3.experiment_plan"] = gate(
            True,
            "not required (no Experiments section)"
            if not exp_plan.exists()
            else "present though proposal has no Experiments section",
        )

    theory_status = ws / "theory" / "status.json"
    po_path = ws / "theory" / "proof_obligations.json"
    fg_path = ws / "theory" / "fact_graph.json"
    lemmas = ws / "theory" / "statements" / "lemmas.md"
    theorems = ws / "theory" / "statements" / "theorems.md"
    tstat: dict[str, Any] = {}
    if theory_status.exists():
        try:
            tstat = load_json(theory_status)
        except json.JSONDecodeError:
            tstat = {}
    gates["P4.theory_specification_complete"] = gate(
        bool(tstat.get("theory_specification_complete")),
        str(tstat.get("theory_specification_complete")),
    )
    gates["P4.statements"] = gate(lemmas.exists() and theorems.exists(), "lemmas.md + theorems.md")
    po: dict[str, Any] = {}
    if po_path.exists():
        try:
            po = load_json(po_path)
            stmt_text = ""
            if lemmas.exists():
                stmt_text += lemmas.read_text(encoding="utf-8")
            if theorems.exists():
                stmt_text += theorems.read_text(encoding="utf-8")
            stmt_ids = ids_in_text(stmt_text)
            ob_ids = {
                *(x.get("id") for x in (po.get("lemmas") or []) if isinstance(x, dict)),
                *(x.get("id") for x in (po.get("theorems") or []) if isinstance(x, dict)),
            }
            ob_ids.discard(None)
            missing = sorted(i for i in ob_ids if i not in stmt_ids)
            gates["P4.obligation_ids_in_statements"] = gate(
                not missing, "ok" if not missing else f"missing {missing[:12]}"
            )
        except json.JSONDecodeError as exc:
            gates["P4.proof_obligations"] = gate(False, str(exc))
        else:
            gates["P4.proof_obligations"] = gate(True, "parsed")
    else:
        gates["P4.proof_obligations"] = gate(False, "missing")
    gates["P4.fact_graph"] = gate(fg_path.exists(), str(fg_path))

    land = ws / "exploration" / "landscape_map.json"
    expl_status = ws / "exploration" / "status.json"
    lit_complete = False
    if expl_status.exists():
        try:
            lit_complete = bool(load_json(expl_status).get("literature_evidence_complete"))
        except json.JSONDecodeError:
            lit_complete = False
    if (delta.get("handoff") or {}).get("literature_evidence"):
        lit_complete = True
    gates["P5.landscape_map"] = gate(
        land.exists() or not lit_complete,
        "present" if land.exists() else ("pending" if not lit_complete else "flag true but map missing"),
    )
    if land.exists():
        try:
            lm = load_json(land)
            accepted_ids = {
                d.get("id") for d in (delta.get("deltas") or []) if d.get("status") == "accepted"
            }
            overlap = {o.get("delta_id"): o for o in (lm.get("delta_overlap") or []) if isinstance(o, dict)}
            bad = []
            kill = []
            for did in accepted_ids:
                if not did:
                    continue
                row = overlap.get(did) or {}
                st = row.get("overlap_status")
                rec = row.get("recommendation")
                if st in (None, "unknown") and not row.get("notes"):
                    bad.append(did)
                if rec == "kill_candidate" or st == "anticipated":
                    kill.append(did)
            gates["P5.accepted_overlap"] = gate(not bad, "ok" if not bad else f"unknown {bad}")
            gates["P5.no_unresolved_kill"] = gate(
                not kill, "ok" if not kill else f"halt_ask {kill}"
            )
        except json.JSONDecodeError as exc:
            gates["P5.landscape_parse"] = gate(False, str(exc))

    cov_ok = None
    proofs_dir = ws / "theory" / "proofs"
    if proofs_dir.exists() and any(proofs_dir.iterdir()):
        cov_script = (
            SKILL_ROOT.parent / "proof-drafting" / "scripts" / "check_proof_coverage.py"
        )
        if cov_script.exists() and po_path.exists():
            proc = subprocess.run(
                [
                    sys.executable,
                    str(cov_script),
                    "--workspace",
                    str(ws),
                    "--require-ledger",
                    "--check-fact-graph",
                ],
                capture_output=True,
                text=True,
            )
            cov_ok = proc.returncode == 0
            tail = ((proc.stdout or "") + (proc.stderr or "")).strip().splitlines()
            gates["P6.proof_coverage"] = gate(cov_ok, tail[-1] if tail else f"exit {proc.returncode}")
        else:
            gates["P6.proof_coverage"] = gate(False, "coverage script or obligations missing")
    else:
        gates["P6.proof_coverage"] = gate(True, "no proofs yet (not required until prove phase)")

    exp_ran = False
    results = ws / "experiments" / "results"
    if results.exists():
        exp_ran = (results / "fullish_summary.md").exists() or any(results.rglob("*.csv"))

    vstatus_path = ws / "verification" / "status.json"
    vstat: dict[str, Any] = {}
    if vstatus_path.exists():
        try:
            vstat = load_json(vstatus_path)
        except json.JSONDecodeError:
            vstat = {}
    gates["P7.proof_verification_complete"] = gate(
        bool(vstat.get("proof_verification_complete")),
        str(vstat.get("verdict") or vstat.get("proof_verification_complete")),
    )
    use_c_ok = True
    if vstat.get("verdict") == "FAIL":
        use_c_ok = False
    gates["P7.no_fail_verdict"] = gate(use_c_ok, str(vstat.get("verdict")))
    gates["P7.allow_experiment_design"] = gate(
        True,
        f"flag={vstat.get('allow_experiment_design')}",
    )

    allow_ms = bool(vstat.get("allow_manuscript_handoff"))
    readiness_path = ws / "reports" / "readiness_status.json"
    readiness: dict[str, Any] = {}
    if readiness_path.exists():
        try:
            readiness = load_json(readiness_path)
        except json.JSONDecodeError:
            readiness = {}
        allow_ms = allow_ms or bool(readiness.get("allow_manuscript_handoff"))
    scan_path = ws / "reports" / "proof" / "sorry_citation_scan.json"
    scan: dict[str, Any] = {}
    if scan_path.is_file():
        try:
            scan = load_json(scan_path)
        except json.JSONDecodeError:
            scan = {}
    scan_required = (
        (ws / "theory" / "lean").is_dir()
        and bool(vstat.get("proof_verification_complete"))
        and not allow_ms
        and not exp_ran
    )
    scan_ok = (
        scan.get("scope") == "package"
        and scan.get("applied") is True
        and int(scan.get("purged_count") or 0) == 0
        and not scan.get("blocked_by_prior_purge")
    )
    if not scan_required:
        gates["P7.sorry_citation_scan"] = gate(True, "not required yet")
    else:
        gates["P7.sorry_citation_scan"] = gate(
            scan_ok,
            f"scope={scan.get('scope')} purged={scan.get('purged_count')}",
        )
    lake_bin = shutil.which("lake")
    need_lake = bool(tstat.get("theory_specification_complete")) and not allow_ms
    if not need_lake:
        gates["P7.lake"] = gate(True, lake_bin or "not yet required / already manuscript-gated")
    else:
        gates["P7.lake"] = gate(bool(lake_bin), lake_bin or "lake not on PATH")
    gates["P9.allow_manuscript_handoff"] = gate(allow_ms, str(allow_ms))
    handoff = ws / "reports" / "manuscript_handoff.md"
    gates["P9.manuscript_handoff_page"] = gate(
        handoff.exists() or not allow_ms,
        "present" if handoff.exists() else ("not required until handoff" if not allow_ms else "missing"),
    )

    phase, nxt, halt = infer_phase(
        gates, exp_present, lit_complete, allow_ms, vstat, exp_ran
    )
    return {
        "workspace": str(ws).replace("\\", "/"),
        "phase": phase,
        "next": nxt,
        "halt_class": halt[0],
        "halt_reason": halt[1],
        "gates": gates,
        "policy": "auto_continue_recommended",
        "stop_line": "ready_for_manuscript",
        "updated_at": utc_now(),
    }


def stage_claims_from(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        c
        for c in (manifest.get("claims") or [])
        if isinstance(c, dict) and not c.get("positioning_only") and c.get("id")
    ]


def obligation_coverage(manifest: dict[str, Any], delta: dict[str, Any]) -> dict[str, Any]:
    want = {c["id"] for c in stage_claims_from(manifest)}
    have: set[str] = set()
    blob_parts: list[str] = []
    for d in delta.get("deltas") or []:
        for oid in d.get("theory_obligations") or []:
            blob_parts.append(str(oid))
        for cid in d.get("claim_ids") or []:
            have.add(str(cid))
    for c in delta.get("claims") or []:
        if isinstance(c, dict) and c.get("id"):
            have.add(c["id"])
        blob_parts.append(json.dumps(c, ensure_ascii=False))
    blob = " ".join(blob_parts)
    found = set(ids_in_text(blob)) | have
    # also accept CLAIM ids that equal obligation ids
    missing = sorted(i for i in want if i not in found and i not in have)
    return {"want": sorted(want), "found": sorted(found), "missing": missing}


def infer_phase(
    gates: dict[str, dict[str, Any]],
    exp_present: bool,
    lit_complete: bool,
    allow_ms: bool,
    vstat: dict[str, Any],
    exp_ran: bool,
) -> tuple[str, str, tuple[str | None, str | None]]:
    def ok(key: str) -> bool:
        return bool((gates.get(key) or {}).get("ok"))

    if not ok("P0.manifest") or not ok("P0.no_blocking_conflicts"):
        reason = (gates.get("P0.no_blocking_conflicts") or gates.get("P0.manifest") or {}).get(
            "detail", "inputs"
        )
        hclass = "external_id" if not ok("P0.base_id") else "claim_change"
        return "inputs", "stop_for_conflicts", (hclass, str(reason))
    if not ok("P0.reference_pdf"):
        return "inputs", "download_reference", ("external_id", "reference_paper.pdf missing")
    if not ok("P1.digest_headings"):
        return "ingest", "ingest", (None, None)
    if not ok("P2.delta_spec"):
        return "delta", "delta_design", (None, None)
    if not ok("P3.theory_plan"):
        return "plans", "write_theory_plan", (None, None)
    if not ok("P4.theory_specification_complete"):
        return "theory_spec", "theory-specification", (None, None)
    if not lit_complete:
        return "literature", "literature-evidence", (None, None)
    kill = gates.get("P5.no_unresolved_kill") or {}
    if kill and kill.get("ok") is False:
        return "literature", "stop_for_conflicts", ("kill_candidate", kill.get("detail"))
    if not allow_ms and not ok("P7.lake"):
        return "prove", "install_lean_toolchain", ("infra", "lake missing; Lean is required")
    if not ok("P7.proof_verification_complete"):
        return "prove", "proof-orchestra", (None, None)
    if not ok("P7.no_fail_verdict"):
        return "prove", "proof-drafting", ("claim_change", "verification FAIL")
    if not ok("P7.sorry_citation_scan"):
        return "prove", "sorry-citation-scan", (None, None)
    if exp_present and not vstat.get("allow_experiment_design"):
        return "prove", "proof-verification", (None, None)
    if exp_present and vstat.get("allow_experiment_design") and not exp_ran:
        return "experiments", "experiment-runner", (None, None)
    if allow_ms:
        return "manuscript_ready", "manuscript-writing", (None, None)
    return "prove", "proof-verification", (None, None)


def merge_state(path: Path, report: dict[str, Any], extra_decision: dict[str, Any] | None) -> dict[str, Any]:
    tmpl = {
        "schema_version": "1.0",
        "package": "proposal-bootstrap",
        "policy": "auto_continue_recommended",
        "stop_line": "ready_for_manuscript",
        "defaults": {
            "max_repair_rounds": 5,
            "literature_mode": "manifest_depth",
            "proof_scope": "all_stage1_schedule_order",
            "crowded_action": "narrow_or_defer",
            "anticipated_action": "halt_ask",
            "kill_candidate_action": "halt_ask",
            "experiments": "run_if_plan_and_gate",
            "write_manuscript": False,
            "lean_required": True,
            "lean_if_lake_missing": "halt_infra",
        },
        "decisions": [],
    }
    state = tmpl
    if path.exists():
        try:
            loaded = load_json(path)
            if isinstance(loaded, dict):
                state = {**tmpl, **loaded}
        except json.JSONDecodeError:
            pass
    state["phase"] = report["phase"]
    state["next"] = report["next"]
    state["halt_class"] = report["halt_class"]
    state["halt_reason"] = report["halt_reason"]
    state["gates"] = {k: v.get("ok") for k, v in report["gates"].items()}
    state["updated_at"] = report["updated_at"]
    if extra_decision:
        decisions = list(state.get("decisions") or [])
        extra_decision = dict(extra_decision)
        extra_decision.setdefault("at", utc_now())
        decisions.append(extra_decision)
        state["decisions"] = decisions
    return state


def print_report(report: dict[str, Any]) -> None:
    print(f"workspace: {report['workspace']}")
    print(f"phase: {report['phase']}")
    print(f"next: {report['next']}")
    if report.get("halt_class"):
        print(f"HALT {report['halt_class']}: {report.get('halt_reason')}")
    failed = [k for k, v in report["gates"].items() if not v.get("ok")]
    if failed:
        print("failed gates:")
        for k in failed:
            print(f"  - {k}: {report['gates'][k].get('detail')}")
    else:
        print("all evaluated gates ok (some may be N/A pending later phases)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check proposal→manuscript-ready pipeline gates")
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--write", action="store_true", help="Write reports/pipeline_state.json")
    parser.add_argument("--json", action="store_true", help="Print full JSON")
    parser.add_argument(
        "--record-decision",
        default="",
        help="decision key to append (use with --applied)",
    )
    parser.add_argument("--applied", default="", help="value applied for --record-decision")
    parser.add_argument("--halt-class", default="proceed")
    parser.add_argument("--reason", default="auto_continue_recommended default")
    args = parser.parse_args()
    ws = args.workspace
    if not ws.exists():
        print(f"ERROR: missing workspace {ws}", file=sys.stderr)
        return 2
    report = evaluate(ws)
    print_report(report)
    extra = None
    if args.record_decision:
        extra = {
            "decision": args.record_decision,
            "halt_class": args.halt_class,
            "applied": args.applied,
            "reason": args.reason,
        }
    if args.write or extra:
        path = ws / "reports" / "pipeline_state.json"
        state = merge_state(path, report, extra)
        write_json(path, state)
        print(f"Wrote {path}")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    if report.get("halt_class") in {
        "claim_change",
        "external_id",
        "kill_candidate",
        "infra",
    }:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
