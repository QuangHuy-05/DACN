"""A21 step 1: per-row diagnosis of T2 new -> old on A19 (development set since report 58), report 60.

Re-runs the A19 pipeline under the A18 `full` configuration (frozen on Data 07, exactly as scored in report 58) and
writes, for every main-set row, why the primary system answered, erred or abstained, plus label-aware headroom
measures (where the gold sits in the candidate set, length share of the street, OSM points on the street).
Outputs are codes and counts only (no address text):

    python -m scripts.106_diagnose_t2_new_to_old --out-dir data/interim/evaluation/t2_diag_a19_20261109_v1
"""
from __future__ import annotations

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")
RR, C, G = S104.RR, S104.C, S104.G

from src.evaluation import t2_a18_coverage as A  # noqa: E402
from src.evaluation import t2_b1_guard as B  # noqa: E402
from src.evaluation import t2_external_bank as K  # noqa: E402

PRIMARY = S104.PRIMARY_SYSTEM
NO_B1 = "T2-COMBO-VOTE-AXIS"
LEAK = S104.MAIN_LEAK
DEFAULT_OUT = Path("data/interim/evaluation/t2_diag_a19_20261109_v1")
LOT_RE = re.compile(r"(?<![\wÀ-ỹ])(lô|ô đất|ô số|thửa đất|tờ bản đồ)(?![\wÀ-ỹ])")
BUILDING_RE = re.compile(r"(?<![\wÀ-ỹ])(tầng|tòa|toà|lầu|chung cư|cao ốc|tower|building)(?![\wÀ-ỹ])")
SETTLE_RE = re.compile(r"(?<![\wÀ-ỹ])(thôn|xóm|ấp|bản|buôn|làng|khu phố|kp|tổ dân phố|tdp|khóm|khối|khu vực|tổ|khu)(?![\wÀ-ỹ])")


def head_type(head: str) -> str:
    """Label-free type of the head of a no-street address (first matching class)."""
    h = " ".join(head.lower().split())
    if B._MARKER_RE.search(h) and not BUILDING_RE.search(h):
        return "PROJECT_AREA"  # khu đô thị, KCN, KDC, TTTM ...
    if BUILDING_RE.search(h):
        return "BUILDING"
    if LOT_RE.search(h):
        return "LOT_PARCEL"
    if SETTLE_RE.search(h):
        return "SETTLEMENT"  # thôn, ấp, khu phố, tổ ...
    return "OTHER"


class Diagnose(S104.Bank2RunA19):
    def run(self) -> dict:
        self.prepare_both_configs()
        res = self.score_config("full", set())
        table = self.ax.base.table
        rows = []
        for i in self.scored:
            q, p, cands = self.queries[i], self.parsed_new[i], self.cands[i][0]
            gold = self.gold[i].key
            L = self.layers[LEAK][i]
            ge, pe = L.ge, L.pe
            rec, rec0 = res[(LEAK, PRIMARY)][i], res[(LEAK, NO_B1)][i]
            r = rec["res"]
            code = self.codes[i]
            polys = self.cand_polys(code) if code in self.cmap else {}
            missing = [k for k, v in polys.items() if v is None]
            lengths = ge.lengths.get(A.SET_BUFFER_M, {}) if ge.usable else {}
            touched = sorted(k for k, v in lengths.items() if v >= A.SET_MIN_LEN_M)
            total = sum(lengths.get(k, 0.0) for k in touched)
            argmax = max(touched, key=lambda k: lengths[k]) if touched else None
            default = self.resolve(LEAK, i, "T2-DEFAULT-MAIN", None, "default")
            # bucket for the primary system
            if rec["answered"]:
                bucket = "ANSWER_" + ("OK" if rec["correct"] else "WRONG")
                src = "B1" if r.reason == "B1_NAME_IN_TEXT" else "STREET"
            elif q.kind == K.KIND_NO_STREET:
                bucket, src = "NO_STREET", ""
            elif not ge.usable:
                bucket, src = "GEOM_UNUSABLE:" + (ge.unusable_reason or "?"), ""
            elif ge.n_lines_any == 0:
                bucket, src = "NO_STREET_GEOMETRY", ""
            elif ge.n_lines_near == 0:
                bucket, src = "STREET_NOT_IN_NEW_WARD", ""
            elif len(touched) >= 2:
                bucket, src = f"MULTI_TOUCHED_{min(len(touched), 4)}{'+' if len(touched) >= 4 else ''}", ""
            else:
                bucket, src = "OTHER:" + r.reason, ""
            rows.append({
                "row_id": self.tb[i]["row_id"], "source": self.tb[i]["source"], "province": q.province,
                "cluster": self.clusters[i], "kind": q.kind, "has_house": int(bool(q.house)),
                "candidates": len(cands), "bucket": bucket, "answer_source": src, "reason": r.reason,
                "answered": int(rec["answered"]), "correct": int(bool(rec["correct"])),
                "answered_no_b1": int(rec0["answered"]), "correct_no_b1": int(bool(rec0["correct"])),
                "set_size": rec["set_size"], "set_hit": rec["set_hit"],
                "head_type": head_type(p.head) if q.kind == K.KIND_NO_STREET else "",
                "geom_usable": int(ge.usable), "geom_reason": ge.unusable_reason,
                "missing_old_polygons": len(missing), "gold_polygon_missing": int(gold in missing) if gold else "",
                "lines_any": ge.n_lines_any, "lines_near": ge.n_lines_near, "touched": len(touched),
                "gold_in_touched": int(gold in touched) if touched else "",
                "gold_len_share": round(lengths.get(gold, 0.0) / total, 3) if total and gold else "",
                "argmax_len_is_gold": int(argmax == gold) if argmax else "",
                "index_evidence": L.ev.decision.evidence, "points_status": pe.status,
                "points_located": pe.n_located, "points_same_parity": pe.n_same_parity,
                "default_main_correct": int(default.answer is not None and default.answer.key == gold),
            })
        return {"rows": rows}


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    out = {"rows": n, "buckets": Counter(r["bucket"] for r in rows).most_common()}
    out["answers_by_source"] = Counter((r["answer_source"], r["bucket"]) for r in rows if r["answered"]).most_common()
    ns = [r for r in rows if r["bucket"] == "NO_STREET"]
    out["no_street_head_types"] = Counter(r["head_type"] for r in ns).most_common()
    out["no_street_default_main_correct"] = sum(r["default_main_correct"] for r in ns)
    gu = [r for r in rows if r["bucket"].startswith("GEOM_UNUSABLE:WARD_INCOMPLETE")]
    out["incomplete_old_polygons"] = {"rows": len(gu), "missing_polygons_hist": Counter(r["missing_old_polygons"] for r in gu).most_common(),
                                      "gold_polygon_missing": sum(r["gold_polygon_missing"] == 1 for r in gu)}
    multi = [r for r in rows if r["bucket"].startswith("MULTI")]
    out["multi"] = {
        "rows": len(multi), "touched_hist": Counter(r["touched"] for r in multi).most_common(),
        "gold_in_touched": sum(r["gold_in_touched"] == 1 for r in multi),
        "argmax_len_is_gold": sum(r["argmax_len_is_gold"] == 1 for r in multi),
        "default_main_correct": sum(r["default_main_correct"] for r in multi),
        "with_house_number": sum(r["has_house"] for r in multi),
        "points_located_ge1": sum(r["points_located"] >= 1 for r in multi),
        "points_same_parity_ge2": sum(r["points_same_parity"] >= 2 for r in multi),
    }
    wrong = [r for r in rows if r["bucket"] == "ANSWER_WRONG"]
    out["wrong"] = Counter((r["answer_source"], r["reason"], r["index_evidence"]) for r in wrong).most_common()
    by_prov = Counter()
    for r in rows:
        by_prov[(r["province"], r["bucket"].split(":")[0].split("_TOUCHED")[0])] += 1
    out["by_province_top"] = [(p, b, c) for (p, b), c in sorted(by_prov.items(), key=lambda x: -x[1])[:40]]
    out["default_main_correct_all"] = sum(r["default_main_correct"] for r in rows)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=1000)
    args = parser.parse_args(argv)
    out = REPO / args.out_dir
    if out.exists():
        print(f"REFUSED: {out} exists", file=sys.stderr)
        return 3
    args.answers_only, args.layers_only, args.system_set = False, False, "a17"
    run = Diagnose(args)
    rows = run.run()["rows"]
    out.mkdir(parents=True)
    RR.write_csv(out / "rows.csv", rows, list(rows[0]))
    summary = summarise(rows)
    RR.dump_json(out / "summary.json", {"created_at": RR.now_iso(), "note": "A19 is a development set (report 58)",
                                        **summary})
    print(json.dumps(summary, ensure_ascii=False, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
