"""A20: B1 with a project/facility guard (report 59), counted on the development sets TB729, A15 and A19.

B1 answers only no-street rows, where every street-based system abstains, so "+B1" = base system + B1 answers.
This script recounts the B1 answers under the plain rule (reproduction check: TB729 14/14, A15 9/10, A19 7/12) and
under the two guards of ``src/evaluation/t2_b1_guard.py``.  Read-only on inputs; outputs are counts and row ids.

    python -m scripts.105_run_t2_b1_guard --out-dir data/processed/evaluation/sprint04/t2_b1_guard_20261109_v1
"""
from __future__ import annotations

import argparse
from collections import Counter
import importlib
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S86 = importlib.import_module("scripts.86_run_t2_reverse")
S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")
RR, X = S104.RR, S104.X

from src.evaluation import t2_b1_guard as B  # noqa: E402
from src.evaluation import t2_external_bank as K  # noqa: E402
from src.evaluation.leak_guard import normalize_for_overlap  # noqa: E402
from src.evaluation.t2_lookup import T2Table  # noqa: E402

DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_b1_guard_20261109_v1")
TB729 = S104.TB729_CANDIDATES
A15 = S104.A15_CANDIDATES
A19 = S104.CANDIDATES
MODES = (B.MODE_PLAIN, B.MODE_BLOCK, B.MODE_SETTLE)
EXPECTED_PLAIN = {"TB729": (14, 14), "A15": (10, 9), "A19": (12, 7)}  # (answers, correct) on scored rows
DECLARATION = "docs/sprints/sprint_04/59_a20_b1_project_guard.md"
SOURCE_FILES = ("src/evaluation/t2_b1_guard.py", "scripts/105_run_t2_b1_guard.py", "src/evaluation/t2_parity_side.py")


def bare_names(cands) -> dict:
    return {c.key: re.sub(r"^(phường|xã|thị trấn)\s+", "", c.key[2]) for c in cands}


def tb729_rows(table) -> list[dict]:
    """TB729 as in scripts/95 + 102: scored = old address resolved; head = text before the last new-ward mention."""
    out = []
    for r in S104.S99.read_rows(REPO / TB729):
        q = X.parse_new(r["new_address_part"])
        cands, reason, _ = X.new_candidates(table, q)
        if q.kind != X.KIND_NO_STREET or len(cands) < 2:
            continue
        text = r["new_address_part"]
        ms = list(X.NEW_WARD_RE.finditer(text))
        gold = X.parse_old_gold(table, r["old_address_part"])  # gold read only for counting
        out.append({"row_id": r["row_id"], "cluster": r["reference_ward_code"], "head": text[:ms[-1].start()] if ms else "",
                    "names": bare_names(cands), "gold": gold.key, "scored": gold.status == "RESOLVED"})
    return out


def bank_rows(table, path: Path, a19: bool) -> list[dict]:
    """A15 / A19 as in scripts/99 and 104: scored = MAIN filter, one row per site (first row_id)."""
    rows = S104.S99.read_rows(REPO / path)
    recs = []
    for r in rows:
        q, p = K.new_query(r["new_text"])
        if a19:
            cands, reason, _, _, code = S104.match_new_a19(table, q)
        else:
            cands, reason, ward = X.new_candidates(table, q) if q.ward else ([], "NO_WARD", "")
            edges, _ = table.match_new("N2", q.province, ward) if ward else ([], "")
            codes = {e.new_ward_code for e in edges}
            code = next(iter(codes)) if len(codes) == 1 else ""
        g, po = K.parse_old_gold(table, r["old_text"])  # gold read only for counting
        main = (g.status == "RESOLVED" and K.same_site(po, p) and not reason
                and any(c.key == g.key for c in cands) and len(cands) >= 2)
        cluster = code or f"NO_CODE:{r['row_id']}"
        site = (cluster, K.house_key(p.house), K.street_cmp_key(p.street), "" if p.street else normalize_for_overlap(r["new_text"]))
        recs.append({"row_id": r["row_id"], "cluster": cluster, "head": p.head, "names": bare_names(cands),
                     "gold": g.key, "main": main, "site": site,
                     "b1_ok": q.kind == K.KIND_NO_STREET and not reason and len(cands) >= 2})
    seen, out = set(), []
    for rec in sorted(recs, key=lambda x: x["row_id"]):
        first = rec["site"] not in seen
        seen.add(rec["site"])
        if rec["b1_ok"]:
            out.append({**rec, "scored": rec["main"] and first})
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--show-heads", action="store_true", help="print heads where modes disagree (console only)")
    args = parser.parse_args(argv)
    out = REPO / args.out_dir
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    table = T2Table.load(REPO / S86.GAZETTEER_DIR)
    data = {"TB729": tb729_rows(table), "A15": bank_rows(table, A15, False), "A19": bank_rows(table, A19, True)}

    per_row, summary = [], []
    for ds, rows in data.items():
        cnt = Counter()
        for r in rows:
            keys = {m: B.guarded_name_in_text(r["head"], r["names"], m) for m in MODES}
            row = {"dataset": ds, "row_id": r["row_id"], "cluster": r["cluster"], "scored": int(r["scored"])}
            for m in MODES:
                k = keys[m]
                row[f"{m}_answered"] = int(k is not None)
                row[f"{m}_correct"] = int(k is not None and k == r["gold"])
                if r["scored"] and k is not None:
                    cnt[(m, "answered")] += 1
                    cnt[(m, "correct")] += int(k == r["gold"])
            if r["scored"] and any(row[f"{m}_answered"] for m in MODES):
                per_row.append(row)
            if args.show_heads and r["scored"] and len({keys[m] for m in MODES}) > 1:
                print(ds, r["row_id"], {m: (keys[m][2] if keys[m] else None) for m in MODES},
                      "gold:", r["gold"][2] if r["gold"] else None, "| head:", r["head"][:90])
        for m in MODES:
            a, c = cnt[(m, "answered")], cnt[(m, "correct")]
            summary.append({"dataset": ds, "mode": m, "b1_answers": a, "correct": c, "errors": a - c})
        got = (cnt[(B.MODE_PLAIN, "answered")], cnt[(B.MODE_PLAIN, "correct")])
        if got != EXPECTED_PLAIN[ds]:
            print(f"REPRODUCTION FAILED for {ds}: plain B1 {got} != {EXPECTED_PLAIN[ds]}", file=sys.stderr)
            return 2

    out.mkdir(parents=True)
    RR.write_csv(out / "b1_guard_summary.csv", summary, ["dataset", "mode", "b1_answers", "correct", "errors"])
    RR.write_csv(out / "b1_guard_rows.csv", per_row, list(per_row[0]) if per_row else ["empty"])
    RR.dump_json(out / "run_manifest.json", {
        "package": "A20 B1 project/facility guard (development sets only); declaration " + DECLARATION,
        "rule_version": B.RULE_VERSION, "created_at": RR.now_iso(),
        "inputs": {str(p): RR.sha256_file(REPO / p) for p in (TB729, A15, A19)},
        "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        "reproduction_plain_b1": EXPECTED_PLAIN,
        "note": "counts and row ids only; addresses stay in data/interim",
    })
    for r in summary:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
