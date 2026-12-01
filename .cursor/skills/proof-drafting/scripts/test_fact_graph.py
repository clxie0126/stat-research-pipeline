#!/usr/bin/env python3
"""Self-test: hashes, closer permission, cascade reopen, hop pick."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fact_graph_lib import (
    close_fact,
    dump_json,
    facts_by_id,
    illegal_closures,
    mark_drafted,
    next_open_obligation,
    rebuild_graph,
    statement_hash,
)


def write_min_workspace(root: Path) -> None:
    (root / "theory" / "statements").mkdir(parents=True)
    dump_json(
        root / "theory" / "proof_obligations.json",
        {
            "schema_version": "1.0",
            "package": "theory-specification",
            "modules": [
                {
                    "id": "M0",
                    "obligations": ["LEM-1", "THM-X", "THM-Y"],
                    "proof_dir": "theory/proofs/M0/",
                }
            ],
            "lemmas": [{"id": "LEM-1", "title": "base", "depends_on": []}],
            "theorems": [
                {"id": "THM-X", "title": "mid", "depends_on": ["LEM-1"]},
                {"id": "THM-Y", "title": "top", "depends_on": ["THM-X"]},
            ],
        },
    )
    (root / "theory" / "statements" / "lemmas.md").write_text(
        "## LEM-1 — base\n\nLemma body one.\n",
        encoding="utf-8",
    )
    (root / "theory" / "statements" / "theorems.md").write_text(
        "## THM-X — mid\n\nTheorem X body.\n\n## THM-Y — top\n\nTheorem Y body.\n",
        encoding="utf-8",
    )
    (root / "theory" / "assumptions.md").write_text(
        "**S-drop.** technical\n\nKeep support drop.\n",
        encoding="utf-8",
    )


def expect(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def test_min_workspace() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        write_min_workspace(ws)
        graph = rebuild_graph(ws)
        by_id = facts_by_id(graph)
        expect(set(by_id) == {"LEM-1", "THM-X", "THM-Y"}, f"facts={set(by_id)}")
        expect(next_open_obligation(graph) == "LEM-1", "topo next should be LEM-1")
        expect(all(f["closure"] == "open" for f in graph["facts"]), "seed must be open")
        expect(not illegal_closures(graph), "seed closer check")

        mark_drafted(graph, "LEM-1", "PROVABLE_AS_STATED")
        expect(by_id["LEM-1"]["closure"] == "drafted", "draft mark")
        try:
            close_fact(graph, "LEM-1", closer="proof-drafting", verdict="closed")
            raise AssertionError("drafting must not close")
        except PermissionError:
            pass

        close_fact(graph, "LEM-1", closer="proof-verification", verdict="closed")
        close_fact(graph, "THM-X", closer="proof-verification", verdict="closed")
        close_fact(graph, "THM-Y", closer="proof-verification", verdict="closed")
        dump_json(ws / "theory" / "fact_graph.json", graph)
        expect(next_open_obligation(graph) is None, "all closed")

        theorems = ws / "theory" / "statements" / "theorems.md"
        theorems.write_text(
            theorems.read_text(encoding="utf-8").replace("Theorem X body.", "Theorem X body changed."),
            encoding="utf-8",
        )
        graph2 = rebuild_graph(ws, graph)
        by2 = facts_by_id(graph2)
        expect(by2["LEM-1"]["closure"] == "closed", "unrelated lemma stays closed")
        expect(by2["THM-X"]["closure"] == "reopened", "edited theorem reopens")
        expect(by2["THM-Y"]["closure"] == "reopened", "descendant reopens")
        expect("THM-Y" in graph2["reopened"], "cascade list includes descendant")
        expect(by2["THM-X"]["closed_by"] is None, "closer cleared on reopen")
        expect(next_open_obligation(graph2) == "THM-X", "next after cascade is THM-X")

        try:
            mark_drafted(graph, "LEM-1")
            raise AssertionError("cannot mark-draft a still-closed fact")
        except ValueError:
            pass

        rogue = json.loads(json.dumps(graph2))
        rogue["facts"][0]["closure"] = "closed"
        rogue["facts"][0]["closed_by"] = "proof-drafting"
        expect(bool(illegal_closures(rogue)), "illegal closer detected")


def test_ood_cascade() -> None:
    src = Path(__file__).resolve().parents[4] / "done" / "OoD-CP"
    if not (src / "theory" / "proof_obligations.json").is_file():
        print("SKIP: done/OoD-CP not present")
        return
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        dest = ws / "theory"
        dest.mkdir(parents=True)
        shutil.copy2(src / "theory" / "proof_obligations.json", dest / "proof_obligations.json")
        shutil.copy2(src / "theory" / "assumptions.md", dest / "assumptions.md")
        (dest / "statements").mkdir()
        for name in ("lemmas.md", "theorems.md"):
            shutil.copy2(src / "theory" / "statements" / name, dest / "statements" / name)
        graph = rebuild_graph(ws)
        by_id = facts_by_id(graph)
        expect("THM-B2" in by_id and "THM-B3" in by_id, "OoD ids present")
        expect(by_id["THM-B2"]["hashed_from"] == "statements", "hash from theorems.md")
        expect(by_id["THM-B2"]["statement_hash"].startswith("sha256:"), "sha prefix")
        expect("THM-B2" in by_id["THM-B3"]["depends_on"], "B3 depends on B2")
        close_fact(graph, "THM-B2", closer="proof-verification", verdict="closed")
        close_fact(graph, "THM-B3", closer="proof-verification", verdict="closed")
        dump_json(ws / "theory" / "fact_graph.json", graph)
        path = ws / "theory" / "statements" / "theorems.md"
        text = path.read_text(encoding="utf-8")
        expect("THM-B2" in text, "B2 heading")
        path.write_text(text.replace("Support factor", "Support factor (edited)"), encoding="utf-8")
        graph2 = rebuild_graph(ws, graph)
        by2 = facts_by_id(graph2)
        expect(by2["THM-B2"]["statement_hash"] != by_id["THM-B2"]["statement_hash"], "hash moved")
        expect(by2["THM-B2"]["closure"] == "reopened", "B2 reopened")
        expect(by2["THM-B3"]["closure"] == "reopened", "B3 cascade reopened")
        expect(statement_hash("a") != statement_hash("b"), "hash differs")
        print(
            f"OoD-CP: facts={len(graph['facts'])} "
            f"reopened={graph2.get('reopened')}"
        )


def main() -> int:
    test_min_workspace()
    test_ood_cascade()
    print("OK: fact-graph self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
