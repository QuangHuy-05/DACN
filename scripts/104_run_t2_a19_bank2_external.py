"""A19: third external T2 new -> old set (VietinBank + Sacombank branch notices) to score A18 once (report 57).

Stages in the declared order (docs/sprints/sprint_04/57_a19_bank2_external_declaration.md, section 6):

    # stage 1: build candidates.csv from the visual transcription of the 50 sampled pages
    python -m scripts.104_run_t2_a19_bank2_external --prepare-candidates
    # stage 2: run the frozen A18 systems on the new address only (no gold read); write check_rows.csv
    python -m scripts.104_run_t2_a19_bank2_external --answers-only
    # stage 3 (Windows Python, PyMuPDF): build the blind gold-check HTML package for the owner
    python scripts/100_prepare_bank_gold_check.py --bank-dir data/interim/annotation/sprint04/bank2_branches_s4_v1 --out-dir data/interim/annotation/sprint04/bank2_branches_s4_v1/gold_check_v1 --check-file data/interim/annotation/sprint04/bank2_branches_s4_v1/check_rows.csv --result-name bank2_gold_check_result.csv --title "Kiểm đáp án A19 (VietinBank + Sacombank)"
    # stage 4: after the owner's blind gold check, score once
    python -m scripts.104_run_t2_a19_bank2_external --out-dir data/processed/evaluation/sprint04/t2_a19_bank2_external_20261109_v1
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
import csv
import dataclasses
import importlib
import json
from pathlib import Path
import platform
import random
import re
import sys
import time

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

S99 = importlib.import_module("scripts.99_run_t2_bank_external")
S103 = importlib.import_module("scripts.103_run_t2_a18_coverage")
S95, S97, S102 = S99.S95, S99.S97, S103.S102
RR, GS, X, V, G, C, H, F, PS, P = (S103.RR, S103.GS, S103.X, S103.V, S103.G, S103.C, S103.H, S103.F, S103.PS, S103.P)

from src.evaluation import t2_a18_coverage as A  # noqa: E402
from src.evaluation import t2_external_bank as K  # noqa: E402
from src.evaluation.leak_guard import normalize_for_overlap  # noqa: E402
from src.evaluation.t2_lookup import Resolution, street_key  # noqa: E402

RAW_DIR = Path("data/raw/bank_notices_a19")
V_PDF = RAW_DIR / "vietinbank_20250701_appendix.pdf"
S_PDF = RAW_DIR / "sacombank_20250717_appendix.pdf"
V_SHA256 = "9840bb2727dace86b7d7af97a5670b714d6920dec482c1a845f05543547c5bd8"
S_SHA256 = "9fc7f82a5e9b587e62172158b6f602f612525b77b81fffe35fb25b45b22cd61c"

BANK2_DIR = Path("data/interim/annotation/sprint04/bank2_branches_s4_v1")
TRANSCRIPTION = BANK2_DIR / "transcription.csv"
CANDIDATES = BANK2_DIR / "candidates.csv"
CHECK_ROWS = BANK2_DIR / "check_rows.csv"
CHECK_RESULT = BANK2_DIR / "bank2_gold_check_result.csv"
STREETS_INTERIM = Path("data/interim/osm/bank2_streets_a19_v1")
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_a19_bank2_external_20261109_v1")
A18_FULL_BANK = Path("data/interim/evaluation/a18_coverage_20261109/full_bank.json")
A18_FULL_TB729 = Path("data/interim/evaluation/a18_coverage_20261109/full_tb729.json")
A18_REF_TB729 = Path("data/interim/evaluation/a18_coverage_20261109/ref_tb729.json")
A15_CANDIDATES = Path("data/interim/annotation/sprint04/bank_branches_s4_v1/candidates.csv")
TB729_CANDIDATES = Path("data/interim/annotation/sprint04/tb729_candidates_20261019_v2/candidates.csv")

DECLARATION = "docs/sprints/sprint_04/57_a19_bank2_external_declaration.md"
SCRIPT_VERSION = "104_run_t2_a19_bank2_external v1.1 (with_rates fix before the first scoring run)"
CHECK_SEED = 20261109
CHECK_RANDOM = 20
POWER_MIN_ANSWERED = 150
MAIN_LEAK = "L2-TB"
LEAKS = ("L1-TB", "L2-TB")
CI_SEED = S95.CI_SEED
A17_FIXES = {"gadm", "rewrite"}
B1_SYSTEMS = (G.SYS_INDEX_GEOM, C.SYS_VOTE + H.AXIS_SUFFIX)
DECLARED_SYSTEMS = ("T2-COMBO-VOTE-AXIS+B1", "T2-COMBO-CONSENSUS", "T2-GEO-GEOM", "T2-GEO-INDEX+GEOM+B1")
PRIMARY_SYSTEM = "T2-COMBO-VOTE-AXIS+B1"
COLUMNS = ["row_id", "source", "page", "stt", "unit_name", "old_text", "new_text", "extraction_method"]
SOURCE_MAP = {"V": ("vtb", "V_VIETINBANK"), "S": ("stb", "S_SACOMBANK")}
SOURCE_FILES = ("src/evaluation/t2_external_bank.py", "src/evaluation/t2_a18_coverage.py",
                "scripts/103_run_t2_a18_coverage.py", "scripts/104_run_t2_a19_bank2_external.py", *S99.SOURCE_FILES)


def clean(val: str | None) -> str:
    return " ".join(str(val or "").split())


def with_rates(m: dict) -> dict:
    """Add single-answer accuracy and set hit rate to `A.set_metrics` output (that declared module returns counts only)."""
    a, c, s, h = m["single"], m["single_correct"], m["set_rows"], m["set_hits"]
    return {**m, "single_accuracy": round(c / a, 4) if a else None, "set_hit_rate": round(h / s, 4) if s else None}


def match_new_a19(table, q: X.NewQuery):
    """Amendment 1 of report 57: try tone_variants on both province and ward when looking up the new ward."""
    if not q.ward:
        return [], "NO_WARD", "", q.province, ""
    for pr in X.tone_variants(q.province) if q.province else [""]:
        for w in X.tone_variants(q.ward):
            cands, reason, _ = table.new_to_old_candidates("N2", pr, w)
            if not reason:
                edges, _ = table.match_new("N2", pr, w)
                codes = {e.new_ward_code for e in edges}
                return cands, "", w, pr, (next(iter(codes)) if len(codes) == 1 else "")
    cands, reason, w = X.new_candidates(table, q)
    return cands, reason, w, q.province, ""


def prepare_candidates() -> int:
    for pdf, expected in ((V_PDF, V_SHA256), (S_PDF, S_SHA256)):
        p = REPO / pdf
        if not p.exists():
            print(f"MISSING PDF: {p}", file=sys.stderr)
            return 2
        actual = RR.sha256_file(p)
        if actual != expected:
            print(f"SHA256 MISMATCH for {pdf}: {actual} != {expected}", file=sys.stderr)
            return 2
    out = REPO / CANDIDATES
    if out.exists():
        print(f"REFUSED: {out} already exists", file=sys.stderr)
        return 3
    raw_rows = S99.read_rows(REPO / TRANSCRIPTION)
    rows = []
    counts = Counter()
    pages_by_src = {"V_VIETINBANK": set(), "S_SACOMBANK": set()}
    for r in raw_rows:
        code = clean(r["source"])
        if code not in SOURCE_MAP:
            raise ValueError(f"unknown source {code!r}")
        prefix, src_name = SOURCE_MAP[code]
        page = int(r["page"])
        counts[src_name] += 1
        pages_by_src[src_name].add(page)
        idx = counts[src_name]
        rows.append({
            "row_id": f"{prefix}_p{page:02d}_r{idx:03d}",
            "source": src_name,
            "page": page,
            "stt": clean(r["stt"]),
            "unit_name": clean(r["unit_name"]),
            "old_text": clean(r["old_text"]),
            "new_text": clean(r["new_text"]),
            "extraction_method": "AI_VISUAL_TRANSCRIPTION",
        })
    if len({r["row_id"] for r in rows}) != len(rows):
        raise ValueError("row_id not unique")
    RR.write_csv(out, rows, COLUMNS)
    report = {
        "declaration": DECLARATION,
        "total_rows": len(rows),
        "v_vietinbank_rows": counts["V_VIETINBANK"],
        "s_sacombank_rows": counts["S_SACOMBANK"],
        "v_pages": sorted(pages_by_src["V_VIETINBANK"]),
        "s_pages": sorted(pages_by_src["S_SACOMBANK"]),
        "inputs": {
            str(V_PDF): RR.sha256_file(REPO / V_PDF),
            str(S_PDF): RR.sha256_file(REPO / S_PDF),
            str(TRANSCRIPTION): RR.sha256_file(REPO / TRANSCRIPTION),
        },
        "candidates_sha256": RR.sha256_file(out),
        "note": "addresses stay in data/interim (gitignored); declaration: docs/sprints/sprint_04/57",
    }
    RR.dump_json(REPO / BANK2_DIR / "extraction_report.json", report)
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, ensure_ascii=False))
    return 0


def used_external_sites(table) -> set[tuple[str, str, str]]:
    """Label-free site keys (new_ward_code, house_key, street_cmp_key) already present in A15 or TB729."""
    sites: set[tuple[str, str, str]] = set()
    if (REPO / A15_CANDIDATES).exists():
        for r in S99.read_rows(REPO / A15_CANDIDATES):
            q, p = K.new_query(r["new_text"])
            _, reason, _, _, code = match_new_a19(table, q)
            if not reason and code and (p.house or p.street):
                sites.add((code, K.house_key(p.house), K.street_cmp_key(p.street)))
    if (REPO / TB729_CANDIDATES).exists():
        for r in S99.read_rows(REPO / TB729_CANDIDATES):
            q = X.parse_new(r["new_address_part"])
            _, reason, _, _, code = match_new_a19(table, q)
            if not reason and code and (q.house or q.street):
                sites.add((code, K.house_key(q.house), K.street_cmp_key(q.street)))
    return sites


class Bank2RunA19(S99.BankRunA17):
    """A19 evaluation runner for A18 configuration `full` (and descriptive `ref`)."""

    system_set = "a18_full"
    frozen_equal_to_a14 = False
    check_rows_file = CHECK_ROWS
    label_free_file = "label_free_counts.json"
    gold_check_files = ((CHECK_ROWS, CHECK_RESULT),)

    def load_tb729(self) -> None:
        base = self.ax.base
        table = base.table
        rows = S99.read_rows(REPO / CANDIDATES)
        for col in ("row_id", "source", "old_text", "new_text"):
            if col not in rows[0]:
                raise ValueError(f"candidates.csv: missing column {col}")
        if len({r["row_id"] for r in rows}) != len(rows):
            raise ValueError("row_id is not unique in bank2 candidates")
        self.tb = rows
        self.queries, self.parsed_new = [], []
        rewritten = []
        for r in rows:
            q, p = K.new_query(r["new_text"])
            if q.street:
                s2, status = F.resolve_street(q.street, self.uni)
                self.a17_log[f"bank2_street_{status}"] += 1
                if status == "REWRITE":
                    rewritten.append((q.house, s2))
                    q = dataclasses.replace(q, street=s2)
            self.queries.append(q)
            self.parsed_new.append(p)
        self.cands, self.ward_used, self.codes = [], [], []
        for i, q in enumerate(self.queries):
            cands, reason, ward, prov_used, code = match_new_a19(table, q)
            if not reason and prov_used != q.province:
                self.a17_log["amendment1_province_tone_matched"] += 1
                self.queries[i] = dataclasses.replace(q, province=prov_used)
            self.cands.append((tuple(cands), reason))
            self.ward_used.append(ward)
            self.codes.append(code)
        self.clusters = [c or f"NO_CODE:{r['row_id']}" for c, r in zip(self.codes, rows)]
        for r, q in zip(rows, self.queries):
            r["unit_type"] = q.ward.split(" ")[0] if q.ward else ""
        # Label-free leak sets from new and old texts (old parsing reads no gold label)
        parsed_old = [K.parse_address(r["old_text"], old=True) for r in rows]
        texts, pairs = K.leak_sets([r["new_text"] for r in rows], [r["old_text"] for r in rows],
                                   self.parsed_new + parsed_old)
        if rewritten:
            pairs = set(pairs) | {(normalize_for_overlap(h), street_key(s)) for h, s in rewritten if h}
        self.leak_texts, self.leak_pairs = texts, pairs
        self.indexes = {
            "L1-TB": S95.R.build_reverse_street_index(table, base.snapshot, set(), texts, None),
            "L2-TB": S95.R.build_reverse_street_index(table, base.snapshot, set(), texts, pairs),
        }
        # B1 (label-free): unique candidate whose bare name appears in the head of a village address
        self.b1 = []
        for q, p, (cands, reason) in zip(self.queries, self.parsed_new, self.cands):
            key = None
            if q.kind == K.KIND_NO_STREET and not reason and len(cands) >= 2:
                names = {c.key: re.sub(r"^(phường|xã|thị trấn)\s+", "", c.key[2]) for c in cands}
                key = PS.name_in_text(p.head, names)
            self.b1.append(key)
        self.a17_log["b1_answers"] = sum(k is not None for k in self.b1)
        # Label-free overlap with A15 or TB729
        used = used_external_sites(table)
        self.overlap_used = {
            i for i, p in enumerate(self.parsed_new)
            if self.codes[i] and (p.house or p.street)
            and (self.codes[i], K.house_key(p.house), K.street_cmp_key(p.street)) in used
        }
        self.a17_log["overlap_with_a15_or_tb729"] = len(self.overlap_used)

    def prepare_both_configs(self):
        """Build Data 07 once (under `full` selector) and freeze both `full` and `ref` parameters."""
        self.t0 = self.ax.t0 = self.ax.geo.t0 = time.time()
        orig_selector = V.choose_operating_point
        V.choose_operating_point = A.make_selector(0.10)
        try:
            _, repro_a2, _, usable_full, frozen_full, ref_d07_full = S102.rebuild_data07(
                self, A17_FIXES, self.uni, self.a17_log
            )
            params_full = copy.deepcopy(self.frozen)
            d07_outcomes_full = S103.data07_outcomes(self)
        finally:
            V.choose_operating_point = orig_selector

        if (REPO / A18_FULL_BANK).exists():
            expected_frozen = json.loads((REPO / A18_FULL_BANK).read_text(encoding="utf-8"))["frozen"]
            if frozen_full != expected_frozen:
                raise RuntimeError(f"FROZEN PARAMETERS DIFFER FROM full_bank.json: {frozen_full} != {expected_frozen}")
        self.step("freeze_on_data07_matches_a18_full", "PASS", systems=len(frozen_full))

        # Freeze `ref` parameters on the same Data 07 layers using the default selector
        frozen_ref = self.freeze_parameters()
        params_ref = copy.deepcopy(self.frozen)
        if (REPO / A18_REF_TB729).exists():
            ref_json = json.loads((REPO / A18_REF_TB729).read_text(encoding="utf-8"))
            d07_outcomes_ref = ref_json["data07"]
        else:
            d07_outcomes_ref = d07_outcomes_full
        ref_d07_ref = ref_d07_full

        # 3. Load A19 candidates and build streets + `ref` ward geometry & layers (without H2)
        S95.STREETS_INTERIM = STREETS_INTERIM
        self.load_tb729()
        streets = self.build_streets()
        wards_ref = self.ward_geometry()
        counts_ref = self.build_layers()
        layers_ref = copy.deepcopy(self.layers)

        # 4. Apply H2 union for pure-merge new wards and rebuild layers for `full`
        h2_log = Counter()
        S103.install_h2(self, h2_log)
        wards_full = [dict(w) for w in self.ward_geometry()]
        for w in wards_full:
            q = self.wq.get(w["new_ward_code"])
            if q is not None:
                w["quality"] = q.status
        counts_full = self.build_layers()
        layers_full = copy.deepcopy(self.layers)
        self.a17_log.update(h2_log)

        self.configs_data = {
            "full": {
                "frozen": frozen_full,
                "params": params_full,
                "ref_d07": ref_d07_full,
                "d07_outcomes": d07_outcomes_full,
                "wards": wards_full,
                "counts": counts_full,
                "layers": layers_full,
            },
            "ref": {
                "frozen": frozen_ref,
                "params": params_ref,
                "ref_d07": ref_d07_ref,
                "d07_outcomes": d07_outcomes_ref,
                "wards": wards_ref,
                "counts": counts_ref,
                "layers": layers_ref,
            },
        }
        # Set active state to `full`
        self.frozen = params_full
        self.layers = layers_full
        return streets

    def resolve_all_without_gold(self, cfg_name: str) -> dict[str, list[dict]]:
        """Label-free single and set outcomes for all systems under `cfg_name` (`full` or `ref`)."""
        cfg = self.configs_data[cfg_name]
        self.frozen = cfg["params"]
        self.layers = cfg["layers"]
        out: dict[str, list[dict]] = {}
        for name, fam, kind, _ in S95.TRANSFER:
            recs = []
            for i in range(len(self.tb)):
                res = self.resolve(MAIN_LEAK, i, name, fam, kind)
                ge = self.layers[MAIN_LEAK][i].ge
                cands = self.cands[i][0]
                set_cids = ()
                if res.status != "ANSWER" and ge is not None:
                    keys = C.touched_keys(ge, cands, A.SET_BUFFER_M, A.SET_MIN_LEN_M)
                    s = A.set_answer(keys)
                    if s:
                        key_to_cid = {c.key: c.cid for c in cands}
                        set_cids = tuple(key_to_cid[k] for k in s if k in key_to_cid)
                recs.append({"res": res, "answered": res.status == "ANSWER", "set_cids": set_cids})
            out[name] = recs
        for name in self.b1_systems:
            recs = []
            for i, base_rec in enumerate(out[name]):
                k = self.b1[i]
                if not base_rec["answered"] and k is not None:
                    cand = next(c for c in self.cands[i][0] if c.key == k)
                    res = Resolution(name + "+B1", "ANSWER", "B1_NAME_IN_TEXT", list(self.cands[i][0]), cand)
                    recs.append({"res": res, "answered": True, "set_cids": ()})
                else:
                    recs.append(dict(base_rec))
            out[name + "+B1"] = recs
        return out

    def build_check_list(self, full_out: dict[str, list[dict]], ref_out: dict[str, list[dict]]) -> list[dict]:
        """Declared blind check: every row with a single OR set answer of any declared system, plus 20 random others."""
        hit = []
        for i in range(len(self.tb)):
            has_ans = False
            for sys_out in (full_out, ref_out):
                for name in DECLARED_SYSTEMS:
                    r = sys_out[name][i]
                    if r["answered"] or len(r["set_cids"]) > 0:
                        has_ans = True
                        break
                if has_ans:
                    break
            if has_ans:
                hit.append(i)
        rest = [i for i in range(len(self.tb)) if i not in set(hit)]
        rng = random.Random(CHECK_SEED)
        extra = sorted(rng.sample(rest, min(CHECK_RANDOM, len(rest))))
        rows = [{"row_id": self.tb[i]["row_id"], "why": "SINGLE_OR_SET_ANSWER_BY_DECLARED_SYSTEM"} for i in hit]
        rows += [{"row_id": self.tb[i]["row_id"], "why": "RANDOM_OTHER"} for i in extra]
        return sorted(rows, key=lambda r: r["row_id"])

    def score_config(self, cfg_name: str, unclear_ids: set[str]) -> dict:
        cfg = self.configs_data[cfg_name]
        self.frozen = cfg["params"]
        self.layers = cfg["layers"]
        super().score()
        # Apply overlap_used filter and KHONG_RO exclusion
        for i in self.overlap_used:
            if self.filter_status[i] == "MAIN":
                self.filter_status[i] = "OVERLAP_USED_SET"
        dedupe = self.dedupe_rows()
        drop = {i for i, r in enumerate(self.tb) if r["row_id"] in unclear_ids}
        self.pool_all = [i for i, s in enumerate(self.filter_status) if s in ("MAIN", "SINGLE_CANDIDATE") and i not in drop]
        self.pool_dup = [i for i, s in enumerate(self.filter_status) if s == "MAIN" and i not in drop]
        self.scored = [i for i in self.pool_dup if i in dedupe]

        # Add set-answer outcomes to every record
        for (leak, name), recs in self.results.items():
            for i, rec in enumerate(recs):
                size, hit, set_cids = 0, 0, ()
                if not rec["answered"]:
                    ge = self.layers[leak][i].ge
                    cands = self.cands[i][0]
                    keys = C.touched_keys(ge, cands, A.SET_BUFFER_M, A.SET_MIN_LEN_M) if ge is not None else None
                    s = A.set_answer(keys)
                    if s:
                        size = len(s)
                        hit = int(self.gold[i].key in s) if self.gold[i].key else 0
                        key_to_cid = {c.key: c.cid for c in cands}
                        set_cids = tuple(key_to_cid[k] for k in s if k in key_to_cid)
                rec["set_size"] = size
                rec["set_hit"] = hit
                rec["set_cids"] = set_cids
        return copy.deepcopy(self.results)

    def summarize_config(self, cfg_name: str, results: dict) -> list[dict]:
        base = self.ax.base
        cfg = self.configs_data[cfg_name]
        d07_outcomes = cfg["d07_outcomes"]
        rows = []
        names = [n for n, _, _, _ in S95.TRANSFER] + [n + "+B1" for n in self.b1_systems]
        for leak in LEAKS:
            for name in names:
                recs = results[(leak, name)]
                subsets = {"main": [recs[i] for i in self.scored]}
                if leak == MAIN_LEAK and cfg_name == "full":
                    provinces = Counter(self.queries[i].province for i in self.scored)
                    subsets.update({
                        "all rows incl. single candidate": [recs[i] for i in self.pool_all],
                        "duplicate sites kept": [recs[i] for i in self.pool_dup],
                        "source V VietinBank": [recs[i] for i in self.scored if self.tb[i]["source"] == "V_VIETINBANK"],
                        "source S Sacombank": [recs[i] for i in self.scored if self.tb[i]["source"] == "S_SACOMBANK"],
                        **{f"province {p}": [recs[i] for i in self.scored if self.queries[i].province == p]
                           for p, n in sorted(provinces.items()) if n >= 30},
                    })
                for label, sub in subsets.items():
                    if not sub:
                        continue
                    ci_single = base.accepted_ci(sub)
                    m = with_rates(A.set_metrics(sub))
                    a, c = m["single"], m["single_correct"]
                    s = a - c
                    # Cluster CI for set hit rate using the same cluster ratio bootstrap as accepted_ci
                    set_sub = [{"answered": r["set_size"] > 0, "correct": bool(r["set_hit"]), "cluster": r["cluster"]}
                               for r in sub]
                    ci_set = base.accepted_ci(set_sub) if m["set_rows"] > 0 else {}
                    row = {
                        "config": cfg_name,
                        "system": name,
                        "leak_filter": leak,
                        "subset": label,
                        "rows": len(sub),
                        "clusters": len({r["cluster"] for r in sub}),
                        "answered": a,
                        "correct": c,
                        "silent_errors": s,
                        "coverage": round(a / len(sub), 4),
                        "accepted_accuracy": m["single_accuracy"],
                        "accepted_ci_low": ci_single.get("accepted_accuracy_ci_low"),
                        "accepted_ci_high": ci_single.get("accepted_accuracy_ci_high"),
                        "clusters_with_answers": ci_single.get("clusters_with_answers"),
                        "set_rows": m["set_rows"],
                        "set_hits": m["set_hits"],
                        "set_hit_rate": m["set_hit_rate"],
                        "set_hit_ci_low": ci_set.get("accepted_accuracy_ci_low"),
                        "set_hit_ci_high": ci_set.get("accepted_accuracy_ci_high"),
                        "mean_set_size": m["mean_set_size"],
                        "informative_coverage": m["informative_coverage"],
                        "informative_correct_rate": m["informative_correct_rate"],
                    }
                    if name in d07_outcomes:
                        d07_map = d07_outcomes[name]
                        d07_ids = sorted(d07_map)
                        ua = np.array([[float(d07_map[k][1]), float(d07_map[k][0])] for k in d07_ids]).reshape(-1, 2)
                        ca = [d07_map[k][2] for k in d07_ids]
                        ub = np.array([[float(r["correct"]), float(r["answered"])] for r in sub]).reshape(-1, 2)
                        cb = [r["cluster"] for r in sub]
                        res_delta = P.two_sample_cluster_delta(ua, ca, ub, cb, self.args.resamples, seed=CI_SEED)
                        verdict = P.two_sided_verdict(res_delta["ci_low"], res_delta["ci_high"]).replace("TB729", "A19")
                        d07_a = int(ua[:, 1].sum())
                        d07_c = int(ua[:, 0].sum())
                        row.update({
                            "data07_oof_answered": d07_a,
                            "data07_oof_silent": d07_a - d07_c,
                            "data07_oof_accepted_accuracy": round(d07_c / d07_a, 4) if d07_a else None,
                            "delta_data07_minus_a19": None if res_delta["estimate"] is None else round(res_delta["estimate"], 4),
                            "delta_ci_low": None if res_delta["ci_low"] is None else round(res_delta["ci_low"], 4),
                            "delta_ci_high": None if res_delta["ci_high"] is None else round(res_delta["ci_high"], 4),
                            "two_sided_verdict": verdict,
                            "power_flag": "UNDERPOWERED" if a < POWER_MIN_ANSWERED else "ADEQUATE",
                        })
                    rows.append(row)
        return rows

    def criteria_rows(self, main_rows: list[dict]) -> list[dict]:
        p = next(r for r in main_rows if r["config"] == "full" and r["system"] == PRIMARY_SYSTEM and r["leak_filter"] == MAIN_LEAK)
        c1_pass = p["accepted_ci_low"] is not None and p["accepted_ci_low"] >= 0.80
        c2_pass = (p["set_hit_rate"] is not None and p["set_hit_rate"] >= 0.95
                   and p["set_hit_ci_low"] is not None and p["set_hit_ci_low"] >= 0.90)
        c3_pass = p["informative_coverage"] is not None and p["informative_coverage"] >= 0.45
        return [
            {"criterion": "H-A19-1", "system": PRIMARY_SYSTEM, "metric": "accepted_ci_low >= 0.80",
             "estimate": p["accepted_accuracy"], "ci_low": p["accepted_ci_low"], "ci_high": p["accepted_ci_high"],
             "verdict": "PASS" if c1_pass else "FAIL"},
            {"criterion": "H-A19-2", "system": PRIMARY_SYSTEM, "metric": "set_hit_rate >= 0.95 and set_hit_ci_low >= 0.90",
             "estimate": p["set_hit_rate"], "ci_low": p["set_hit_ci_low"], "ci_high": p["set_hit_ci_high"],
             "verdict": "PASS" if c2_pass else "FAIL"},
            {"criterion": "H-A19-3", "system": PRIMARY_SYSTEM, "metric": "informative_coverage >= 0.45",
             "estimate": p["informative_coverage"], "ci_low": None, "ci_high": None,
             "verdict": "PASS" if c3_pass else "FAIL"},
            {"criterion": "H-A19-4", "system": PRIMARY_SYSTEM, "metric": "delta_data07_minus_a19 (two-sample cluster bootstrap)",
             "estimate": p.get("delta_data07_minus_a19"), "ci_low": p.get("delta_ci_low"), "ci_high": p.get("delta_ci_high"),
             "verdict": f"{p.get('two_sided_verdict')} ({p.get('power_flag')})"},
        ]

    def execute(self) -> int:
        if not self.args.answers_only and self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        streets = self.prepare_both_configs()
        full_out = self.resolve_all_without_gold("full")
        ref_out = self.resolve_all_without_gold("ref")
        check = self.build_check_list(full_out, ref_out)

        if self.args.answers_only:
            path = REPO / self.check_rows_file
            if path.exists():
                print(f"REFUSED: {path} exists; the blind check list is written once", file=sys.stderr)
                return 3
            RR.write_csv(path, check, ["row_id", "why"])
            lf_summary = {
                "created_at": RR.now_iso(),
                "declaration": DECLARATION,
                "rows": len(self.tb),
                "check_rows_total": len(check),
                "check_rows_by_reason": dict(Counter(r["why"] for r in check)),
                "full_single_answered": {k: sum(x["answered"] for x in v) for k, v in full_out.items()},
                "full_set_answered": {k: sum(len(x["set_cids"]) > 0 for x in v) for k, v in full_out.items()},
                "ref_single_answered": {k: sum(x["answered"] for x in v) for k, v in ref_out.items()},
                "ref_set_answered": {k: sum(len(x["set_cids"]) > 0 for x in v) for k, v in ref_out.items()},
                "a17_log": dict(self.a17_log),
                "wards_full": dict(Counter(w["quality"] for w in self.configs_data["full"]["wards"])),
                "wards_ref": dict(Counter(w["quality"] for w in self.configs_data["ref"]["wards"])),
                "streets": streets,
                "check_rows_sha256": RR.sha256_file(path),
            }
            RR.dump_json(REPO / BANK2_DIR / self.label_free_file, lf_summary)
            print(json.dumps({
                "rows": len(self.tb),
                "check_rows_total": len(check),
                "check_rows_by_reason": lf_summary["check_rows_by_reason"],
                "full_declared_single": {k: lf_summary["full_single_answered"][k] for k in DECLARED_SYSTEMS},
                "full_declared_set": {k: lf_summary["full_set_answered"][k] for k in DECLARED_SYSTEMS},
            }, ensure_ascii=False, indent=2))
            return 0

        # Stage 4: verify blind check before reading gold
        listed = [r["row_id"] for r in S99.read_rows(REPO / self.check_rows_file)]
        if [r["row_id"] for r in check] != listed:
            print("CHECK LIST DIFFERS FROM THE ONE GIVEN TO THE OWNER: stop.", file=sys.stderr)
            return 2
        result = {}
        for rows_file, result_file in self.gold_check_files:
            part = {r["row_id"]: r for r in S99.read_rows(REPO / result_file)}
            if set(part) != {r["row_id"] for r in S99.read_rows(REPO / rows_file)}:
                print(f"GOLD CHECK RESULT {result_file} DOES NOT COVER {rows_file}: stop.", file=sys.stderr)
                return 2
            result.update(part)
        pending = [k for k, r in result.items() if r["ket_qua"] not in ("DUNG", "SAI", "KHONG_RO")]
        wrong = [k for k, r in result.items() if r["ket_qua"] == "SAI"]
        if pending or wrong:
            print(f"GOLD CHECK: {len(pending)} rows unchecked, {len(wrong)} rows marked SAI; correct the transcription "
                  f"before scoring.", file=sys.stderr)
            return 2
        unclear = sorted(k for k, r in result.items() if r["ket_qua"] == "KHONG_RO")

        self.out.mkdir(parents=True)
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING",
            "script_version": SCRIPT_VERSION,
            "created_at": RR.now_iso(),
            "python": platform.python_version(),
            "package": "A19 (third external T2 set: VietinBank + Sacombank); declaration " + DECLARATION,
            "systems_declared": list(DECLARED_SYSTEMS),
            "primary_system": PRIMARY_SYSTEM,
            "frozen_parameters_full": self.configs_data["full"]["frozen"],
            "frozen_parameters_ref": self.configs_data["ref"]["frozen"],
            "gold_check": {
                "files": {str(f): RR.sha256_file(REPO / f) for _, f in self.gold_check_files},
                "rows": len(result),
                "khong_ro": unclear,
            },
            "input_sha256": {
                str(CANDIDATES): RR.sha256_file(REPO / CANDIDATES),
                **{str(r): RR.sha256_file(REPO / r) for r, _ in self.gold_check_files},
            },
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        self.step("declared", "DONE")

        res_ref = self.score_config("ref", set(unclear))
        res_full = self.score_config("full", set(unclear))
        summary_full = self.summarize_config("full", res_full)
        summary_ref = self.summarize_config("ref", res_ref)
        all_summary = summary_full + summary_ref
        main_rows = [r for r in all_summary if r["subset"] == "main"]
        criteria = self.criteria_rows(main_rows)
        gold_tbl = self.gold_rows()

        tables = {
            "a19_main": [r for r in main_rows if r["leak_filter"] == MAIN_LEAK],
            "a19_declared_systems": [r for r in main_rows if r["leak_filter"] == MAIN_LEAK and r["system"] in DECLARED_SYSTEMS],
            "a19_criteria": criteria,
            "a19_subsets": all_summary,
            "a19_gold_and_filters": gold_tbl,
            "a19_wards_full": self.configs_data["full"]["wards"],
            "a19_wards_ref": self.configs_data["ref"]["wards"],
        }
        n_rows = {name: RR.write_csv(self.out / "tables" / f"{name}.csv", rows,
                                     list(dict.fromkeys(k for r in rows for k in r)) or ["empty"])
                  for name, rows in tables.items()}
        RR.dump_json(self.out / "metrics.json", {
            "label": "A19 frozen A18 T2 new->old systems on VietinBank + Sacombank notices (report 57)",
            "criteria": criteria,
            "declared_systems": tables["a19_declared_systems"],
        })
        manifest.update({
            "stage": "completed",
            "finished_at": RR.now_iso(),
            "elapsed_seconds": round(time.time() - self.t0, 1),
            "max_rss_gb": round(GS.rss_gb(), 2),
            "a17_a18_log": dict(self.a17_log),
            "rows_out": {f"table:{k}": v for k, v in n_rows.items()},
            "output_sha256": {str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                              for p in sorted(self.out.rglob("*")) if p.is_file() and p.name != "run_manifest.json"},
        })
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done -> {self.out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prepare-candidates", action="store_true",
                        help="stage 1: build candidates.csv from transcription.csv")
    parser.add_argument("--answers-only", action="store_true",
                        help="stage 2: run systems on new address only (no gold read) and write check_rows.csv")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    args = parser.parse_args(argv)
    if args.prepare_candidates:
        return prepare_candidates()
    args.layers_only = False
    args.system_set = "a17"
    return Bank2RunA19(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
