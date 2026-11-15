"""A24: final reserve evaluation of T2 new -> old on all 74 unsampled pages (VietinBank + Sacombank; report 65).

Stages in the declared order (docs/sprints/sprint_04/65_a24_final_reserve_declaration.md, section 4):

    # stage 1: build candidates.csv from the visual transcription of the 74 reserve pages
    python -m scripts.110_run_t2_a24_final_reserve --prepare-candidates
    # stage 2: freeze parameters on the 1,055-row pooled dev set, run declared systems on new_text only (no gold read),
    #          save per-row outcomes with SHA-256 and write check_rows.csv
    python -m scripts.110_run_t2_a24_final_reserve --answers-only
    # stage 3 (Windows Python, PyMuPDF): build the blind gold-check HTML package for the owner
    python scripts/100_prepare_bank_gold_check.py --bank-dir data/interim/annotation/sprint04/bank3_reserve_s4_v1 --out-dir data/interim/annotation/sprint04/bank3_reserve_s4_v1/gold_check_v1 --check-file data/interim/annotation/sprint04/bank3_reserve_s4_v1/check_rows.csv --result-name bank3_gold_check_result.csv
    # stage 4: after the owner's blind gold check is complete (0 unchecked, 0 SAI), score once
    python -m scripts.110_run_t2_a24_final_reserve --out-dir data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v1
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import copy
import dataclasses
import importlib
import json
from pathlib import Path
import pickle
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
S104 = importlib.import_module("scripts.104_run_t2_a19_bank2_external")
S108 = importlib.import_module("scripts.108_run_t2_a21_dev_pooled")
S95, S97, S102 = S99.S95, S99.S97, S103.S102
RR, GS, X, V, G, C, H, F, PS, P = (
    S103.RR, S103.GS, S103.X, S103.V, S103.G, S103.C, S103.H, S103.F, S103.PS, S103.P
)

from src.evaluation import t2_a18_coverage as A  # noqa: E402
from src.evaluation import t2_a21_dev as D  # noqa: E402
from src.evaluation import t2_b1_guard as BG  # noqa: E402
from src.evaluation import t2_external_bank as K  # noqa: E402
from src.evaluation.leak_guard import normalize_for_overlap  # noqa: E402
from src.evaluation.t2_lookup import street_key  # noqa: E402

RAW_DIR = Path("data/raw/bank_notices_a19")
V_PDF = RAW_DIR / "vietinbank_20250701_appendix.pdf"
S_PDF = RAW_DIR / "sacombank_20250717_appendix.pdf"
V_SHA256 = "9840bb2727dace86b7d7af97a5670b714d6920dec482c1a845f05543547c5bd8"
S_SHA256 = "9fc7f82a5e9b587e62172158b6f602f612525b77b81fffe35fb25b45b22cd61c"

V_PAGES_DECLARED = [
    2, 3, 4, 5, 6, 8, 9, 10, 13, 15, 16, 17, 19, 22, 23, 25, 26, 27, 29, 31,
    33, 34, 35, 36, 37, 39, 40, 41, 43, 44, 45, 46, 47, 49, 50, 51, 52, 58,
    60, 61, 62, 64, 65, 66, 67, 68,
]
S_PAGES_DECLARED = [
    3, 4, 6, 7, 9, 10, 12, 17, 18, 20, 21, 24, 26, 27, 30, 31, 34, 35, 36,
    37, 38, 41, 46, 50, 52, 54, 55, 56,
]

BANK3_DIR = Path("data/interim/annotation/sprint04/bank3_reserve_s4_v1")
TRANSCRIPTION = BANK3_DIR / "transcription.csv"
CANDIDATES = BANK3_DIR / "candidates.csv"
CHECK_ROWS = BANK3_DIR / "check_rows.csv"
CHECK_RESULT = BANK3_DIR / "bank3_gold_check_result.csv"
CORRECTIONS = BANK3_DIR / "transcription_corrections.csv"  # amendment 1 (report 65, section 7.2)
CORRECTION_FIELDS = ("old_text", "new_text")
FROZEN_OUTCOMES = BANK3_DIR / "frozen_outcomes_without_gold.json"
LABEL_FREE_SUMMARY = BANK3_DIR / "label_free_counts.json"
STREETS_INTERIM = Path("data/interim/osm/bank3_streets_a24_v1")
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/t2_a24_final_reserve_20261110_v1")

GADM_V6 = Path("data/interim/osm/geo_reverse_s4_v6_x6b")
GADM_V4 = S102.GADM_V4
DEV_V6_DIR = Path("data/interim/evaluation/a23_x6b_v6_20261110")
DEV_V4_DIR = Path("data/interim/evaluation/a21_dev_pooled_20261110")
PLACES_PKL = DEV_V4_DIR / "places.pkl"

A15_CANDIDATES = Path("data/interim/annotation/sprint04/bank_branches_s4_v1/candidates.csv")
TB729_CANDIDATES = Path("data/interim/annotation/sprint04/tb729_candidates_20261019_v2/candidates.csv")
A19_CANDIDATES = Path("data/interim/annotation/sprint04/bank2_branches_s4_v1/candidates.csv")

DECLARATION = "docs/sprints/sprint_04/65_a24_final_reserve_declaration.md"
SCRIPT_VERSION = ("110_run_t2_a24_final_reserve v1.2 (amendment 1: one-ward sets reported, SAI corrections;"
                  " v1.2: C2 set-hit CI counts only >= 2-ward hits, run _v1 had CI > 1)")
CHECK_SEED = 20261110
CHECK_RANDOM = 20
POWER_MIN_ANSWERED = 150
MAIN_LEAK = "L2-TB"
LEAKS = ("L1-TB", "L2-TB")
CI_SEED = S95.CI_SEED
SET_BUFFER = S108.SET_BUFFER
SET_MIN_LEN = S108.SET_MIN_LEN
B1_PREFIX = S108.B1_PREFIX

DECLARED_SYSTEMS = ("PRIMARY", "REF-A18", "REF-A21", "SAFE")
PRIMARY_SYSTEM = "PRIMARY"
COLUMNS = S104.COLUMNS
SOURCE_MAP = S104.SOURCE_MAP
SOURCE_FILES = (
    "src/evaluation/t2_external_bank.py",
    "src/evaluation/t2_a18_coverage.py",
    "src/evaluation/t2_b1_guard.py",
    "src/evaluation/t2_a21_dev.py",
    "src/evaluation/t2_x6_polygons.py",
    "scripts/108_run_t2_a21_dev_pooled.py",
    "scripts/109_run_t2_x6_old_polygons.py",
    "scripts/110_run_t2_a24_final_reserve.py",
    *S104.SOURCE_FILES,
)


def clean(val: str | None) -> str:
    return " ".join(str(val or "").split())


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
    v_pages = sorted(pages_by_src["V_VIETINBANK"])
    s_pages = sorted(pages_by_src["S_SACOMBANK"])
    if v_pages != V_PAGES_DECLARED:
        raise ValueError(f"V pages mismatch: {v_pages} != {V_PAGES_DECLARED}")
    if s_pages != S_PAGES_DECLARED:
        raise ValueError(f"S pages mismatch: {s_pages} != {S_PAGES_DECLARED}")
    RR.write_csv(out, rows, COLUMNS)
    report = {
        "declaration": DECLARATION,
        "total_rows": len(rows),
        "v_vietinbank_rows": counts["V_VIETINBANK"],
        "s_sacombank_rows": counts["S_SACOMBANK"],
        "v_pages": v_pages,
        "s_pages": s_pages,
        "inputs": {
            str(V_PDF): RR.sha256_file(REPO / V_PDF),
            str(S_PDF): RR.sha256_file(REPO / S_PDF),
            str(TRANSCRIPTION): RR.sha256_file(REPO / TRANSCRIPTION),
        },
        "candidates_sha256": RR.sha256_file(out),
        "note": "addresses stay in data/interim (gitignored); declaration: docs/sprints/sprint_04/65",
    }
    RR.dump_json(REPO / BANK3_DIR / "extraction_report.json", report)
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, ensure_ascii=False))
    return 0


def multi_set_ci_units(recs: list[dict]) -> list[dict]:
    """Bootstrap units for the C2 set hit rate: only sets of >= 2 wards count, in the numerator and the denominator.

    v1.1 counted the hits of one-ward sets in the numerator while the denominator held only >= 2-ward sets,
    so the cluster CI could exceed 1 (run _v1). Point estimates and frozen answers are unaffected.
    """
    return [
        {"answered": r["set_size"] >= 2, "correct": r["set_size"] >= 2 and bool(r["set_hit"]), "cluster": r["cluster"]}
        for r in recs
    ]


def apply_corrections(result: dict[str, dict], corrections: list[dict]) -> tuple[dict[str, str], set[str]]:
    """Amendment 1 (report 65, section 7.2): validate SAI corrections without touching the frozen inputs.

    Returns (old_text overrides by row_id, row_ids whose new_text was wrong). A wrong new_text means the
    frozen system ran on a wrong input, so that row is dropped from every scored set (like KHONG_RO).
    Raises ValueError when a SAI row has no correction or a correction targets a row not marked SAI.
    """
    wrong = {k for k, r in result.items() if r["ket_qua"] == "SAI"}
    old_overrides: dict[str, str] = {}
    new_wrong: set[str] = set()
    for c in corrections:
        rid, field, text = clean(c.get("row_id")), clean(c.get("field")), clean(c.get("corrected_text"))
        if rid not in wrong:
            raise ValueError(f"correction for {rid!r}, which is not marked SAI")
        if field not in CORRECTION_FIELDS:
            raise ValueError(f"correction for {rid!r}: field must be one of {CORRECTION_FIELDS}, got {field!r}")
        if not text:
            raise ValueError(f"correction for {rid!r}: corrected_text is empty")
        if field == "old_text":
            if rid in old_overrides:
                raise ValueError(f"two old_text corrections for {rid!r}")
            old_overrides[rid] = text
        else:
            new_wrong.add(rid)
    missing = sorted(wrong - set(old_overrides) - new_wrong)
    if missing:
        raise ValueError(f"{len(missing)} SAI rows have no correction: {missing[:10]}")
    return old_overrides, new_wrong


def used_external_sites_a24(table) -> set[tuple[str, str, str]]:
    """Label-free site keys (new_ward_code, house_key, street_cmp_key) already present in A15, TB729, or A19."""
    sites = S104.used_external_sites(table)
    if (REPO / A19_CANDIDATES).exists():
        for r in S99.read_rows(REPO / A19_CANDIDATES):
            q, p = K.new_query(r["new_text"])
            _, reason, _, _, code = S104.match_new_a19(table, q)
            if not reason and code and (p.house or p.street):
                sites.add((code, K.house_key(p.house), K.street_cmp_key(p.street)))
    return sites


def _load_dev_rows(dev_dir: Path) -> tuple[list[dict], dict]:
    dumps = {}
    for ds in S108.DATASETS:
        with (REPO / dev_dir / f"dump_{ds}.pkl").open("rb") as fh:
            dumps[ds] = pickle.load(fh)
    rows = [r for ds in S108.DATASETS for r in dumps[ds]["rows"] if r["scored"]]
    for r in rows:
        L = r["L"]
        measurable = C.geometry_measurable(L.ge, SET_BUFFER)
        r["lengths"] = dict(L.ge.lengths.get(SET_BUFFER, {})) if measurable else None
        r["support"] = L.ev.decision.support
    return rows, dumps


def _select_vote_axis_on_dev(rows: list[dict], guard: str | None = None) -> tuple[dict, dict]:
    fam = "T2-COMBO-VOTE"
    grid = C.param_grid(fam)
    answered = np.zeros(len(grid))
    silent = np.zeros(len(grid))
    for g, p in enumerate(grid):
        for r in rows:
            ans, _ = C.apply_family(r["L"], fam, p)
            k = ans.key if ans is not None else None
            if k is not None and guard == "support1" and r["support"] <= 1:
                if not D.geometry_confirms(k, r["lengths"], SET_MIN_LEN):
                    k = None
            if k is not None:
                answered[g] += 1
                silent[g] += int(k != r["gold"])
    gi = A.coverage_operating_point(answered, silent, len(rows), 0.0, D.RISK_MAX)
    ans_n = int(answered[gi])
    sil_n = int(silent[gi])
    return grid[gi], {
        "grid_index": int(gi),
        "grid_size": len(grid),
        "params": grid[gi],
        "dev_rows": len(rows),
        "dev_street_answered": ans_n,
        "dev_street_correct": ans_n - sil_n,
        "dev_street_silent": sil_n,
    }


def freeze_dev_parameters() -> dict:
    """Deterministically freeze parameters on all 1,055 rows of the pooled development set (section 2 of report 65)."""
    G.use_profile("gadm")
    rows_v6, dumps_v6 = _load_dev_rows(DEV_V6_DIR)
    rows_v4, dumps_v4 = _load_dev_rows(DEV_V4_DIR)
    if len(rows_v6) != 1055 or len(rows_v4) != 1055:
        raise RuntimeError(f"Expected 1055 pooled dev rows, got v6={len(rows_v6)}, v4={len(rows_v4)}")

    p_v6_prim, info_v6_prim = _select_vote_axis_on_dev(rows_v6, guard=None)
    p_v6_safe, info_v6_safe = _select_vote_axis_on_dev(rows_v6, guard="support1")
    calib_v6 = [{"lengths": r["lengths"], "gold": r["gold"]} for r in rows_v6 if r["lengths"] is not None]
    tau_v6 = D.choose_tau(calib_v6, target=D.SET_HIT_TARGET, min_len=SET_MIN_LEN, k_initial=D.SET_K_INITIAL)

    p_v4_a21, info_v4_a21 = _select_vote_axis_on_dev(rows_v4, guard=None)
    calib_v4 = [{"lengths": r["lengths"], "gold": r["gold"]} for r in rows_v4 if r["lengths"] is not None]
    tau_v4 = D.choose_tau(calib_v4, target=D.SET_HIT_TARGET, min_len=SET_MIN_LEN, k_initial=D.SET_K_INITIAL)

    p_v4_a18 = dumps_v4["a19"]["frozen"]["T2-COMBO-VOTE-AXIS"]

    return {
        "dev_rows_total": len(rows_v6),
        "polygon_variant_selected": "v6",
        "systems": {
            "PRIMARY": {
                "polygons": "v6",
                "vote_axis_params": p_v6_prim,
                "vote_axis_selection": info_v6_prim,
                "b1_mode": "B1-BLOCK",
                "place": True,
                "guard": None,
                "tau": tau_v6,
                "k_initial": D.SET_K_INITIAL,
            },
            "SAFE": {
                "polygons": "v6",
                "vote_axis_params": p_v6_safe,
                "vote_axis_selection": info_v6_safe,
                "b1_mode": "B1-BLOCK",
                "place": True,
                "guard": "support1",
                "tau": tau_v6,
                "k_initial": D.SET_K_INITIAL,
            },
            "REF-A21": {
                "polygons": "v4",
                "vote_axis_params": p_v4_a21,
                "vote_axis_selection": info_v4_a21,
                "b1_mode": "B1-BLOCK",
                "place": True,
                "guard": None,
                "tau": tau_v4,
                "k_initial": D.SET_K_INITIAL,
            },
            "REF-A18": {
                "polygons": "v4",
                "vote_axis_params": p_v4_a18,
                "b1_mode": "B1",
                "place": False,
                "guard": None,
                "tau": None,
                "k_initial": 3,
            },
        },
        "dev_dumps_sha256": {
            **{f"v6/dump_{ds}.pkl": RR.sha256_file(REPO / DEV_V6_DIR / f"dump_{ds}.pkl") for ds in S108.DATASETS},
            **{f"v4/dump_{ds}.pkl": RR.sha256_file(REPO / DEV_V4_DIR / f"dump_{ds}.pkl") for ds in S108.DATASETS},
            "places.pkl": RR.sha256_file(REPO / PLACES_PKL),
        },
    }


def resolve_row_without_gold(
    L,
    cands: tuple,
    no_street_eligible: bool,
    b1_key: tuple | None,
    b1_block_key: tuple | None,
    place: tuple[str, tuple],
    sys_cfg: dict,
) -> dict:
    """Label-free single and set outcome for one row under `sys_cfg`."""
    measurable = C.geometry_measurable(L.ge, SET_BUFFER)
    lengths = dict(L.ge.lengths.get(SET_BUFFER, {})) if measurable else None
    support = L.ev.decision.support

    ans, _ = C.apply_family(L, "T2-COMBO-VOTE", sys_cfg["vote_axis_params"])
    key = ans.key if ans is not None else None
    src = "STREET" if key is not None else ""
    if key is not None and sys_cfg.get("guard") == "support1" and support <= 1:
        if not D.geometry_confirms(key, lengths, SET_MIN_LEN):
            key, src = None, "GUARD_BLOCKED"

    set_: tuple = ()
    if key is None and no_street_eligible:
        b1 = b1_block_key if sys_cfg["b1_mode"] == "B1-BLOCK" else b1_key
        if b1 is not None:
            key, src = b1, sys_cfg["b1_mode"]
        elif sys_cfg.get("place"):
            st, ks = place
            if st == "SINGLE":
                key, src = ks[0], "PLACE"
            elif st == "SET":
                set_, src = tuple(ks), "PLACE_SET"

    if key is None and not set_:
        if sys_cfg.get("tau") is not None:
            s = D.shrink_set(lengths, SET_MIN_LEN, sys_cfg["tau"], sys_cfg.get("k_initial", D.SET_K_INITIAL))
            if s:
                set_, src = tuple(s), "X3B_SET"
        else:
            keys = C.touched_keys(L.ge, cands, SET_BUFFER, SET_MIN_LEN) if L.ge is not None else None
            s = A.set_answer(keys)
            if s:
                set_, src = tuple(s), "DEFAULT_SET"

    key_to_cid = {c.key: c.cid for c in cands}
    answer_cid = key_to_cid.get(key, "") if key is not None else ""
    set_cids = tuple(key_to_cid[k] for k in set_ if k in key_to_cid) if (key is None and set_) else ()
    return {
        "key": key,
        "set_keys": tuple(set_) if (key is None and set_) else (),
        "answered": int(key is not None),
        "answer_cid": answer_cid,
        "set_cids": set_cids,
        "set_size": len(set_) if (key is None and set_) else 0,
        "source": src,
    }


class Bank3RunA24(S104.Bank2RunA19):
    """A24 final reserve runner."""

    system_set = "a24_final"
    frozen_equal_to_a14 = False
    check_rows_file = CHECK_ROWS
    label_free_file = "label_free_counts.json"
    gold_check_files = ((CHECK_ROWS, CHECK_RESULT),)

    def load_old_polygons(self, interim_dir: Path) -> None:
        import shapely

        geo = self.ax.geo
        G.use_profile("gadm")
        old_rows = GS.read_rows(REPO / interim_dir / "old_wards.csv")
        geo.old_rows = old_rows
        geo.old_poly = {}
        geo.old_info = {}
        for r in old_rows:
            if r["resolution"] == GS.B.RESOLVED and r["status"] == GS.B.STATUS_BUILT:
                key = tuple(r["key"].split("|"))
                geo.old_poly[key] = shapely.from_wkb(bytes.fromhex(r["wkb_hex"]))
                geo.old_info[key] = r
        quality = {
            r["code"]: r["quality"]
            for r in GS.read_rows(REPO / GS.P1_RUN / "tables" / "polygon_quality_units.csv")
        }
        geo.p1_new_quality = quality
        groups: dict[tuple, dict] = defaultdict(dict)
        for key, geom in geo.old_poly.items():
            groups[key[:2]][key] = geom
        geo.overlap = {}
        for members in groups.values():
            geo.overlap.update(
                G.polygon_overlap_ratios(members) if len(members) > 1 else {k: 0.0 for k in members}
            )

    def load_tb729(self) -> None:
        base = self.ax.base
        table = base.table
        rows = S99.read_rows(REPO / CANDIDATES)
        for col in ("row_id", "source", "old_text", "new_text"):
            if col not in rows[0]:
                raise ValueError(f"candidates.csv: missing column {col}")
        if len({r["row_id"] for r in rows}) != len(rows):
            raise ValueError("row_id is not unique in bank3 candidates")
        self.tb = rows
        self.queries, self.parsed_new = [], []
        rewritten = []
        for r in rows:
            q, p = K.new_query(r["new_text"])
            if q.street:
                s2, status = F.resolve_street(q.street, self.uni)
                self.a17_log[f"bank3_street_{status}"] += 1
                if status == "REWRITE":
                    rewritten.append((q.house, s2))
                    q = dataclasses.replace(q, street=s2)
            self.queries.append(q)
            self.parsed_new.append(p)
        self.cands, self.ward_used, self.codes = [], [], []
        for i, q in enumerate(self.queries):
            cands, reason, ward, prov_used, code = S104.match_new_a19(table, q)
            if not reason and prov_used != q.province:
                self.a17_log["amendment1_province_tone_matched"] += 1
                self.queries[i] = dataclasses.replace(q, province=prov_used)
            self.cands.append((tuple(cands), reason))
            self.ward_used.append(ward)
            self.codes.append(code)
        self.clusters = [c or f"NO_CODE:{r['row_id']}" for c, r in zip(self.codes, rows)]
        for r, q in zip(rows, self.queries):
            r["unit_type"] = q.ward.split(" ")[0] if q.ward else ""

        parsed_old = [K.parse_address(r["old_text"], old=True) for r in rows]
        texts, pairs = K.leak_sets(
            [r["new_text"] for r in rows],
            [r["old_text"] for r in rows],
            self.parsed_new + parsed_old,
        )
        if rewritten:
            pairs = set(pairs) | {(normalize_for_overlap(h), street_key(s)) for h, s in rewritten if h}
        self.leak_texts, self.leak_pairs = texts, pairs
        self.indexes = {
            "L1-TB": S95.R.build_reverse_street_index(table, base.snapshot, set(), texts, None),
            "L2-TB": S95.R.build_reverse_street_index(table, base.snapshot, set(), texts, pairs),
        }

        self.b1, self.b1_block, self.no_street_eligible = [], [], []
        for q, p, (cands, reason) in zip(self.queries, self.parsed_new, self.cands):
            eligible = q.kind == K.KIND_NO_STREET and not reason and len(cands) >= 2
            self.no_street_eligible.append(eligible)
            if eligible:
                names = {c.key: B1_PREFIX.sub("", c.key[2]) for c in cands}
                k_b1 = PS.name_in_text(p.head, names)
                k_blk = BG.guarded_name_in_text(p.head, names, BG.MODE_BLOCK)
            else:
                k_b1, k_blk = None, None
            self.b1.append(k_b1)
            self.b1_block.append(k_blk)
        self.a17_log["b1_answers"] = sum(k is not None for k in self.b1)
        self.a17_log["b1_block_answers"] = sum(k is not None for k in self.b1_block)

        used = used_external_sites_a24(table)
        self.overlap_used = {
            i for i, p in enumerate(self.parsed_new)
            if self.codes[i] and (p.house or p.street)
            and (self.codes[i], K.house_key(p.house), K.street_cmp_key(p.street)) in used
        }
        self.a17_log["overlap_with_a15_tb729_a19"] = len(self.overlap_used)

    def _compute_places_for_current_polygons(self, tree, feats: list[dict]) -> tuple[list[tuple[str, tuple]], dict]:
        status = Counter()
        gate = 0
        out: list[tuple[str, tuple]] = []
        for i in range(len(self.tb)):
            if not self.no_street_eligible[i]:
                out.append(("NOT_RUN", ()))
                continue
            code = self.codes[i]
            new_poly = self.new_poly.get(code) if code and code in self.cmap else None
            if new_poly is None:
                out.append(("NO_NEW_POLYGON", ()))
                status["NO_NEW_POLYGON"] += 1
                continue
            zone = new_poly.buffer(D.NEAR_NEW_WARD_DEG)
            near = [feats[j] for j in tree.query(zone, predicate="intersects")]
            hits = D.match_places(self.parsed_new[i].head, near)
            if not hits:
                out.append(("NO_MATCH", ()))
                status["NO_MATCH"] += 1
                continue
            gate += 1
            cand_keys = {c.key for c in self.cands[i][0]}
            cand_polys = {k: v for k, v in self.cand_polys(code).items() if k in cand_keys}
            st, keys = D.combine_locations([D.locate_feature(f["geom"], cand_polys) for f in hits])
            out.append((st, tuple(keys)))
            status[st] += 1
        return out, {"gate_rows_with_match": gate, "outcomes": dict(status)}

    def prepare_reserve(self) -> tuple[dict, dict]:
        import shapely

        self.t0 = self.ax.t0 = self.ax.geo.t0 = time.time()
        self.dev_frozen = freeze_dev_parameters()
        self.step("freeze_on_pooled_dev", "PASS", dev_rows=self.dev_frozen["dev_rows_total"])

        # Load gazetteer and OSM snapshot once
        self.ax.base.load_inputs()
        S95.STREETS_INTERIM = STREETS_INTERIM
        self.load_tb729()
        streets = self.build_streets()

        # Load OSM named places (X1, cutoff <= 2025-06-30)
        with (REPO / PLACES_PKL).open("rb") as fh:
            place_data = pickle.load(fh)
        feats = [f for f in place_data["features"] if D.usable_place_name(f["bare"])]
        tree = shapely.STRtree([f["geom"] for f in feats])

        # Install H2 union wrapper once on self.ward_geometry
        orig_ward_geometry = self.ward_geometry
        h2_log_ref: dict[str, Counter] = {"active": Counter()}

        def ward_geometry_h2():
            rows = orig_ward_geometry()
            geo, table = self.ax.geo, self.ax.base.table
            cov_deg = G.GADM_COVERAGE_BUFFER_M / 111_320
            for code, cands in self.cmap.items():
                q = self.wq.get(code)
                if q is None or q.status in GS.USABLE_STATUSES or q.status not in ("NO_NEW_POLYGON", "NEW_NOT_COVERED"):
                    continue
                polys = self.cand_polys(code)
                poly, reason = A.union_new_polygon(code, [c.key for c in cands], polys, table.edges)
                h2_log_ref["active"][f"h2_{q.status}_{reason}"] += 1
                if poly is None:
                    continue
                q2 = G.new_ward_quality(poly, polys, geo.overlap, True, cov_deg)
                h2_log_ref["active"][f"h2_new_quality_{q2.status}"] += 1
                if q2.status in GS.USABLE_STATUSES:
                    self.new_poly[code] = poly
                    self.wq[code] = q2
            return rows

        self.ward_geometry = ward_geometry_h2

        self.poly_variants: dict[str, dict] = {}
        for variant, gadm_dir in (("v6", GADM_V6), ("v4", GADM_V4)):
            h2_log_ref["active"] = Counter()
            self.load_old_polygons(gadm_dir)
            wards = [dict(w) for w in self.ward_geometry()]
            for w in wards:
                q = self.wq.get(w["new_ward_code"])
                if q is not None:
                    w["quality"] = q.status
            counts = self.build_layers()
            places, place_stats = self._compute_places_for_current_polygons(tree, feats)
            self.poly_variants[variant] = {
                "gadm_dir": str(gadm_dir),
                "wards": wards,
                "counts": counts,
                "layers": copy.deepcopy(self.layers),
                "places": places,
                "place_stats": place_stats,
                "h2_log": dict(h2_log_ref["active"]),
            }
            self.step(f"build_layers_{variant}", "DONE", usable_wards=sum(w["quality"] in GS.USABLE_STATUSES for w in wards))

        return streets, {"usable_features": len(feats), "report": place_data["report"]}

    def resolve_declared_without_gold(self) -> dict[str, dict[str, list[dict]]]:
        """Compute label-free outcomes for all 4 declared systems under both leak filters (`L1-TB`, `L2-TB`)."""
        out: dict[str, dict[str, list[dict]]] = {}
        for leak in LEAKS:
            out[leak] = {}
            for sys_name in DECLARED_SYSTEMS:
                sys_cfg = self.dev_frozen["systems"][sys_name]
                variant = self.poly_variants[sys_cfg["polygons"]]
                layers = variant["layers"][leak]
                places = variant["places"]
                recs = []
                for i in range(len(self.tb)):
                    rec = resolve_row_without_gold(
                        layers[i],
                        self.cands[i][0],
                        self.no_street_eligible[i],
                        self.b1[i],
                        self.b1_block[i],
                        places[i],
                        sys_cfg,
                    )
                    recs.append(rec)
                out[leak][sys_name] = recs
        return out

    def build_check_list_a24(self, main_out: dict[str, list[dict]]) -> list[dict]:
        """Every row with a single OR set answer of at least one declared system, plus 20 random others (seed 20261110)."""
        hit = []
        for i in range(len(self.tb)):
            if any(main_out[s][i]["answered"] or main_out[s][i]["set_size"] > 0 for s in DECLARED_SYSTEMS):
                hit.append(i)
        rest = [i for i in range(len(self.tb)) if i not in set(hit)]
        rng = random.Random(CHECK_SEED)
        extra = sorted(rng.sample(rest, min(CHECK_RANDOM, len(rest))))
        rows = [{"row_id": self.tb[i]["row_id"], "why": "SINGLE_OR_SET_ANSWER_BY_DECLARED_SYSTEM"} for i in hit]
        rows += [{"row_id": self.tb[i]["row_id"], "why": "RANDOM_OTHER"} for i in extra]
        return sorted(rows, key=lambda r: r["row_id"])

    def serializable_outcomes(self, main_out: dict[str, list[dict]]) -> dict:
        rows = []
        for i, r in enumerate(self.tb):
            entry = {"row_id": r["row_id"], "systems": {}}
            for s in DECLARED_SYSTEMS:
                o = main_out[s][i]
                entry["systems"][s] = {
                    "answered": o["answered"],
                    "answer_cid": o["answer_cid"],
                    "set_cids": list(o["set_cids"]),
                    "set_size": o["set_size"],
                    "source": o["source"],
                }
            rows.append(entry)
        return {
            "declaration": DECLARATION,
            "leak_filter": MAIN_LEAK,
            "dev_frozen_systems": self.dev_frozen["systems"],
            "rows": rows,
        }

    def score_all(
        self,
        outcomes_by_leak: dict[str, dict[str, list[dict]]],
        unclear_ids: set[str],
        old_overrides: dict[str, str] | None = None,
    ) -> dict:
        base = self.ax.base
        old_overrides = old_overrides or {}
        self.gold, self.parsed_old = [], []
        for r in self.tb:
            # amendment 1: gold and filters use the owner-corrected old address when the row was marked SAI
            g, p = K.parse_old_gold(base.table, old_overrides.get(r["row_id"], r["old_text"]))
            self.gold.append(g)
            self.parsed_old.append(p)
        self.filter_status = []
        for i in range(len(self.tb)):
            g, (cands, reason) = self.gold[i], self.cands[i]
            if g.status != "RESOLVED":
                s = f"GOLD_{g.status}"
            elif not K.same_site(self.parsed_old[i], self.parsed_new[i]):
                s = "ADDRESS_CHANGED"
            elif reason:
                s = "NO_NEW_WARD"
            elif not any(c.key == g.key for c in cands):
                s = "NEW_WARD_INCONSISTENT"
            elif len(cands) < 2:
                s = "SINGLE_CANDIDATE"
            elif i in self.overlap_used:
                s = "OVERLAP_USED_SET"
            else:
                s = "MAIN"
            self.filter_status.append(s)

        dedupe = self.dedupe_rows()
        drop = {i for i, r in enumerate(self.tb) if r["row_id"] in unclear_ids}
        self.pool_all = [
            i for i, s in enumerate(self.filter_status)
            if s in ("MAIN", "SINGLE_CANDIDATE") and i not in drop
        ]
        self.pool_dup = [i for i, s in enumerate(self.filter_status) if s == "MAIN" and i not in drop]
        self.scored = [i for i in self.pool_dup if i in dedupe]

        scored_results: dict[tuple[str, str], list[dict]] = {}
        for leak in LEAKS:
            for sys_name in DECLARED_SYSTEMS:
                recs = []
                for i, o in enumerate(outcomes_by_leak[leak][sys_name]):
                    gold_key = self.gold[i].key
                    ans = bool(o["answered"])
                    corr = bool(ans and gold_key is not None and o["key"] == gold_key)
                    set_keys = o["set_keys"]
                    set_size = len(set_keys) if not ans else 0
                    set_hit = int(set_size > 0 and gold_key is not None and gold_key in set_keys)
                    recs.append({
                        "i": i,
                        "row_id": self.tb[i]["row_id"],
                        "cluster": self.clusters[i],
                        "kind": self.queries[i].kind,
                        "unit_type": self.tb[i]["unit_type"],
                        "answered": int(ans),
                        "correct": int(corr),
                        "silent": int(ans and not corr),
                        "set_size": set_size,
                        "set_hit": set_hit,
                        "set_cids": o["set_cids"],
                        "source": o["source"],
                    })
                scored_results[(leak, sys_name)] = recs
        return scored_results

    def summarize_scored(self, scored_results: dict[tuple[str, str], list[dict]]) -> list[dict]:
        base = self.ax.base
        rows = []
        for leak in LEAKS:
            for sys_name in DECLARED_SYSTEMS:
                recs = scored_results[(leak, sys_name)]
                subsets = {"main": [recs[i] for i in self.scored]}
                if leak == MAIN_LEAK:
                    provinces = Counter(self.queries[i].province for i in self.scored)
                    subsets.update({
                        "all rows incl. single candidate": [recs[i] for i in self.pool_all],
                        "duplicate sites kept": [recs[i] for i in self.pool_dup],
                        "source V VietinBank": [
                            recs[i] for i in self.scored if self.tb[i]["source"] == "V_VIETINBANK"
                        ],
                        "source S Sacombank": [
                            recs[i] for i in self.scored if self.tb[i]["source"] == "S_SACOMBANK"
                        ],
                        **{
                            f"province {p}": [recs[i] for i in self.scored if self.queries[i].province == p]
                            for p, n in sorted(provinces.items()) if n >= 30
                        },
                    })
                for label, sub in subsets.items():
                    if not sub:
                        continue
                    m = S108.metrics(sub)
                    ci_single = base.accepted_ci(
                        [{"answered": bool(r["answered"]), "correct": bool(r["correct"]), "cluster": r["cluster"]} for r in sub]
                    )
                    set_multi_sub = multi_set_ci_units(sub)
                    ci_set = base.accepted_ci(set_multi_sub) if m["set_rows"] > 0 else {}
                    sys_cfg = self.dev_frozen["systems"][sys_name]
                    rows.append({
                        "system": sys_name,
                        "polygons": sys_cfg["polygons"],
                        "leak_filter": leak,
                        "subset": label,
                        "rows": m["rows"],
                        "clusters": len({r["cluster"] for r in sub}),
                        "answered": m["answered"],
                        "correct": m["correct"],
                        "silent_errors": m["errors"],
                        "coverage": m["coverage"],
                        "accepted_accuracy": m["accuracy"],
                        "accepted_ci_low": ci_single.get("accepted_accuracy_ci_low"),
                        "accepted_ci_high": ci_single.get("accepted_accuracy_ci_high"),
                        "clusters_with_answers": ci_single.get("clusters_with_answers"),
                        "set_rows": m["set_rows"],
                        "set_hits": m["set_hits"],
                        "set_hit_rate": m["set_hit_rate"],
                        "set_hit_ci_low": ci_set.get("accepted_accuracy_ci_low"),
                        "set_hit_ci_high": ci_set.get("accepted_accuracy_ci_high"),
                        "mean_set_size": m["mean_set_size"],
                        "set1_rows": m["set1_rows"],
                        "set1_hits": m["set1_hits"],
                        "informative_coverage": m["info_coverage"],
                        # amendment 1 (7.1): descriptive only, one-ward sets left out
                        "informative_coverage_excl_set1": (
                            round((m["answered"] + m["set_rows"]) / m["rows"], 4) if m["rows"] else None
                        ),
                        "informative_correct_rate": m["info_correct_rate"],
                        "power_flag": "UNDERPOWERED" if m["answered"] < POWER_MIN_ANSWERED else "ADEQUATE",
                    })
        return rows

    def evaluate_criteria(
        self,
        main_rows: list[dict],
        scored_results: dict[tuple[str, str], list[dict]],
    ) -> tuple[list[dict], list[dict]]:
        prim_row = next(
            r for r in main_rows if r["system"] == PRIMARY_SYSTEM and r["leak_filter"] == MAIN_LEAK
        )
        prim_recs = [scored_results[(MAIN_LEAK, PRIMARY_SYSTEM)][i] for i in self.scored]
        ref18_recs = [scored_results[(MAIN_LEAK, "REF-A18")][i] for i in self.scored]
        clusters = [r["cluster"] for r in prim_recs]

        compare_rows = []
        for ref_name in ("REF-A18", "REF-A21", "SAFE"):
            ref_recs = [scored_results[(MAIN_LEAK, ref_name)][i] for i in self.scored]
            info_a = [int(r["answered"] or r["set_size"] > 0) for r in prim_recs]
            info_b = [int(r["answered"] or r["set_size"] > 0) for r in ref_recs]
            corr_a = [int(r["correct"]) for r in prim_recs]
            corr_b = [int(r["correct"]) for r in ref_recs]
            ans_a = [int(r["answered"]) for r in prim_recs]
            ans_b = [int(r["answered"]) for r in ref_recs]
            err_a = [int(r["silent"]) for r in prim_recs]
            err_b = [int(r["silent"]) for r in ref_recs]
            compare_rows.append({
                "system": PRIMARY_SYSTEM,
                "reference": ref_name,
                "rows": len(prim_recs),
                "delta_info_rows": sum(info_a) - sum(info_b),
                "p_info_rows": round(P.cluster_sign_flip(info_a, info_b, clusters, seed=CI_SEED)["p_value"], 4),
                "delta_answered": sum(ans_a) - sum(ans_b),
                "p_answered": round(P.cluster_sign_flip(ans_a, ans_b, clusters, seed=CI_SEED)["p_value"], 4),
                "delta_correct": sum(corr_a) - sum(corr_b),
                "p_correct": round(P.cluster_sign_flip(corr_a, corr_b, clusters, seed=CI_SEED)["p_value"], 4),
                "delta_errors": sum(err_a) - sum(err_b),
                "p_errors": round(P.cluster_sign_flip(err_a, err_b, clusters, seed=CI_SEED)["p_value"], 4),
            })

        c_vs_a18 = next(r for r in compare_rows if r["reference"] == "REF-A18")
        c5_pass = prim_row["answered"] >= POWER_MIN_ANSWERED
        power_suffix = "" if c5_pass else " (UNDERPOWERED)"

        c1_pass = prim_row["accepted_ci_low"] is not None and prim_row["accepted_ci_low"] >= 0.80
        c2_pass = (
            prim_row["set_hit_rate"] is not None and prim_row["set_hit_rate"] >= 0.95
            and prim_row["set_hit_ci_low"] is not None and prim_row["set_hit_ci_low"] >= 0.90
        )
        c3_pass = prim_row["informative_coverage"] is not None and prim_row["informative_coverage"] >= 0.45
        err_bound_ok = (
            c_vs_a18["delta_correct"] >= 0
            and c_vs_a18["delta_errors"] <= 0.10 * c_vs_a18["delta_correct"]
        )
        c4_pass = (
            c_vs_a18["delta_info_rows"] > 0
            and c_vs_a18["p_info_rows"] < 0.05
            and err_bound_ok
        )

        criteria = [
            {
                "criterion": "C1",
                "system": PRIMARY_SYSTEM,
                "metric": "accepted_ci_low >= 0.80",
                "estimate": prim_row["accepted_accuracy"],
                "ci_low": prim_row["accepted_ci_low"],
                "ci_high": prim_row["accepted_ci_high"],
                "verdict": ("PASS" if c1_pass else "FAIL") + power_suffix,
            },
            {
                "criterion": "C2",
                "system": PRIMARY_SYSTEM,
                "metric": "set_hit_rate (>=2 wards) >= 0.95 and set_hit_ci_low >= 0.90",
                "estimate": prim_row["set_hit_rate"],
                "ci_low": prim_row["set_hit_ci_low"],
                "ci_high": prim_row["set_hit_ci_high"],
                "verdict": "PASS" if c2_pass else "FAIL",
            },
            {
                "criterion": "C3",
                "system": PRIMARY_SYSTEM,
                "metric": "informative_coverage >= 0.45",
                "estimate": prim_row["informative_coverage"],
                "ci_low": None,
                "ci_high": None,
                "verdict": "PASS" if c3_pass else "FAIL",
            },
            {
                "criterion": "C3-S1",
                "system": PRIMARY_SYSTEM,
                "metric": "descriptive (amendment 1): informative coverage without one-ward sets; ci_low = set1 rows,"
                          " ci_high = set1 hits",
                "estimate": prim_row["informative_coverage_excl_set1"],
                "ci_low": prim_row["set1_rows"],
                "ci_high": prim_row["set1_hits"],
                "verdict": "DESCRIPTIVE",
            },
            {
                "criterion": "C4",
                "system": PRIMARY_SYSTEM,
                "metric": "vs REF-A18: delta_info_rows > 0 (p < 0.05) and delta_errors <= 0.10 * delta_correct",
                "estimate": c_vs_a18["delta_info_rows"],
                "ci_low": c_vs_a18["delta_correct"],
                "ci_high": c_vs_a18["delta_errors"],
                "verdict": ("PASS" if c4_pass else "FAIL") + power_suffix,
            },
            {
                "criterion": "C5",
                "system": PRIMARY_SYSTEM,
                "metric": "single_answered >= 150",
                "estimate": prim_row["answered"],
                "ci_low": POWER_MIN_ANSWERED,
                "ci_high": None,
                "verdict": "PASS" if c5_pass else "UNDERPOWERED",
            },
        ]
        return criteria, compare_rows

    def execute(self) -> int:
        if not self.args.answers_only and self.out.exists():
            print(f"REFUSED: {self.out} already exists (no overwrite); choose a new _vN directory", file=sys.stderr)
            return 3
        streets, place_meta = self.prepare_reserve()
        outcomes_by_leak = self.resolve_declared_without_gold()
        main_out = outcomes_by_leak[MAIN_LEAK]
        check = self.build_check_list_a24(main_out)
        serialized = self.serializable_outcomes(main_out)

        if self.args.answers_only:
            check_path = REPO / self.check_rows_file
            outcomes_path = REPO / FROZEN_OUTCOMES
            if check_path.exists() or outcomes_path.exists():
                print(
                    f"REFUSED: {check_path} or {outcomes_path} already exists; stage 2 is written once",
                    file=sys.stderr,
                )
                return 3
            RR.write_csv(check_path, check, ["row_id", "why"])
            RR.dump_json(outcomes_path, serialized)
            lf_summary = {
                "created_at": RR.now_iso(),
                "declaration": DECLARATION,
                "rows": len(self.tb),
                "overlap_with_a15_tb729_a19_rows": len(self.overlap_used),
                "check_rows_total": len(check),
                "check_rows_by_reason": dict(Counter(r["why"] for r in check)),
                "dev_frozen": self.dev_frozen,
                "single_answered_all_rows": {s: sum(x["answered"] for x in main_out[s]) for s in DECLARED_SYSTEMS},
                "set_ge2_answered_all_rows": {
                    s: sum(x["set_size"] >= 2 for x in main_out[s]) for s in DECLARED_SYSTEMS
                },
                "set1_answered_all_rows": {
                    s: sum(x["set_size"] == 1 for x in main_out[s]) for s in DECLARED_SYSTEMS
                },
                "single_by_source_all_rows": {
                    s: dict(Counter(x["source"] for x in main_out[s] if x["answered"])) for s in DECLARED_SYSTEMS
                },
                "set_by_source_all_rows": {
                    s: dict(Counter(x["source"] for x in main_out[s] if x["set_size"] > 0)) for s in DECLARED_SYSTEMS
                },
                "a17_log": dict(self.a17_log),
                "wards_v6": dict(Counter(w["quality"] for w in self.poly_variants["v6"]["wards"])),
                "wards_v4": dict(Counter(w["quality"] for w in self.poly_variants["v4"]["wards"])),
                "places_v6": self.poly_variants["v6"]["place_stats"],
                "places_v4": self.poly_variants["v4"]["place_stats"],
                "places_meta": place_meta,
                "streets": streets,
                "candidates_sha256": RR.sha256_file(REPO / CANDIDATES),
                "check_rows_sha256": RR.sha256_file(check_path),
                "frozen_outcomes_sha256": RR.sha256_file(outcomes_path),
            }
            RR.dump_json(REPO / LABEL_FREE_SUMMARY, lf_summary)
            print(json.dumps({
                "rows": len(self.tb),
                "overlap_with_a15_tb729_a19_rows": len(self.overlap_used),
                "check_rows_total": len(check),
                "check_rows_by_reason": lf_summary["check_rows_by_reason"],
                "single_answered_all_rows": lf_summary["single_answered_all_rows"],
                "set_ge2_answered_all_rows": lf_summary["set_ge2_answered_all_rows"],
                "set1_answered_all_rows": lf_summary["set1_answered_all_rows"],
                "check_rows_sha256": lf_summary["check_rows_sha256"],
                "frozen_outcomes_sha256": lf_summary["frozen_outcomes_sha256"],
            }, ensure_ascii=False, indent=2))
            return 0

        # Stage 4: verify blind check and frozen outcomes before reading gold
        listed = [r["row_id"] for r in S99.read_rows(REPO / self.check_rows_file)]
        if [r["row_id"] for r in check] != listed:
            print("CHECK LIST DIFFERS FROM THE ONE GIVEN TO THE OWNER: stop.", file=sys.stderr)
            return 2
        if not (REPO / FROZEN_OUTCOMES).exists():
            print(f"MISSING {FROZEN_OUTCOMES}: run --answers-only first.", file=sys.stderr)
            return 2
        stored_outcomes = json.loads((REPO / FROZEN_OUTCOMES).read_text(encoding="utf-8"))
        if stored_outcomes.get("rows") != serialized["rows"]:
            print("RECOMPUTED LABEL-FREE OUTCOMES DIFFER FROM FROZEN STAGE-2 OUTCOMES: stop.", file=sys.stderr)
            return 2
        result = {}
        for rows_file, result_file in self.gold_check_files:
            if not (REPO / result_file).exists():
                print(f"MISSING GOLD CHECK RESULT {result_file}: stop.", file=sys.stderr)
                return 2
            part = {r["row_id"]: r for r in S99.read_rows(REPO / result_file)}
            if set(part) != {r["row_id"] for r in S99.read_rows(REPO / rows_file)}:
                print(f"GOLD CHECK RESULT {result_file} DOES NOT COVER {rows_file}: stop.", file=sys.stderr)
                return 2
            result.update(part)
        pending = [k for k, r in result.items() if r["ket_qua"] not in ("DUNG", "SAI", "KHONG_RO")]
        if pending:
            print(f"GOLD CHECK: {len(pending)} rows unchecked; finish the blind check before scoring.", file=sys.stderr)
            return 2
        wrong = sorted(k for k, r in result.items() if r["ket_qua"] == "SAI")
        corrections = S99.read_rows(REPO / CORRECTIONS) if (REPO / CORRECTIONS).exists() else []
        try:
            old_overrides, new_wrong = apply_corrections(result, corrections)
        except ValueError as exc:
            print(f"GOLD CHECK: {len(wrong)} rows marked SAI; {exc}. Fill {CORRECTIONS} (amendment 1).",
                  file=sys.stderr)
            return 2
        unclear = sorted(k for k, r in result.items() if r["ket_qua"] == "KHONG_RO")
        excluded = set(unclear) | new_wrong

        self.out.mkdir(parents=True)
        manifest = {
            "stage": "DECLARED_BEFORE_SCORING",
            "script_version": SCRIPT_VERSION,
            "created_at": RR.now_iso(),
            "python": platform.python_version(),
            "package": "A24 (final reserve evaluation on 74 unsampled pages: VietinBank + Sacombank); declaration "
                       + DECLARATION,
            "systems_declared": list(DECLARED_SYSTEMS),
            "primary_system": PRIMARY_SYSTEM,
            "dev_frozen": self.dev_frozen,
            "gold_check": {
                "files": {str(f): RR.sha256_file(REPO / f) for _, f in self.gold_check_files},
                "rows": len(result),
                "khong_ro": unclear,
                "sai": wrong,
                "corrections_file": (
                    {str(CORRECTIONS): RR.sha256_file(REPO / CORRECTIONS)} if (REPO / CORRECTIONS).exists() else None
                ),
                "old_text_corrected": sorted(old_overrides),
                "new_text_wrong_excluded": sorted(new_wrong),
            },
            "input_sha256": {
                str(CANDIDATES): RR.sha256_file(REPO / CANDIDATES),
                str(FROZEN_OUTCOMES): RR.sha256_file(REPO / FROZEN_OUTCOMES),
                **{str(r): RR.sha256_file(REPO / r) for r, _ in self.gold_check_files},
            },
            "source_sha256": {p: RR.sha256_file(REPO / p) for p in SOURCE_FILES},
        }
        RR.dump_json(self.out / "run_manifest.json", manifest)
        self.step("declared", "DONE")

        scored_results = self.score_all(outcomes_by_leak, excluded, old_overrides)
        all_summary = self.summarize_scored(scored_results)
        main_rows = [r for r in all_summary if r["subset"] == "main"]
        criteria, compare_rows = self.evaluate_criteria(main_rows, scored_results)
        gold_tbl = self.gold_rows()

        # Breakdown by answer source on the main subset (counts only, no addresses)
        source_rows = []
        for sys_name in DECLARED_SYSTEMS:
            recs = [scored_results[(MAIN_LEAK, sys_name)][i] for i in self.scored]
            by_src = defaultdict(lambda: [0, 0, 0, 0])
            for r in recs:
                if r["answered"] or r["set_size"] > 0:
                    s = by_src[r["source"]]
                    s[0] += int(r["answered"])
                    s[1] += int(r["correct"])
                    s[2] += int(r["set_size"] > 0)
                    s[3] += int(r["set_hit"])
            for src, (a, c, st, sh) in sorted(by_src.items()):
                source_rows.append({
                    "system": sys_name,
                    "source": src,
                    "single_answered": a,
                    "single_correct": c,
                    "single_errors": a - c,
                    "set_rows_all": st,
                    "set_hits_all": sh,
                })

        tables = {
            "a24_main": [r for r in main_rows if r["leak_filter"] == MAIN_LEAK],
            "a24_criteria": criteria,
            "a24_compare": compare_rows,
            "a24_by_source": source_rows,
            "a24_subsets": all_summary,
            "a24_gold_and_filters": gold_tbl,
            "a24_wards_v6": self.poly_variants["v6"]["wards"],
            "a24_wards_v4": self.poly_variants["v4"]["wards"],
        }
        n_rows = {
            name: RR.write_csv(
                self.out / "tables" / f"{name}.csv",
                rows,
                list(dict.fromkeys(k for r in rows for k in r)) or ["empty"],
            )
            for name, rows in tables.items()
        }
        RR.dump_json(self.out / "metrics.json", {
            "label": "A24 final reserve T2 new->old evaluation on 74 unsampled VietinBank + Sacombank pages (report 65)",
            "criteria": criteria,
            "declared_systems": tables["a24_main"],
            "compare_vs_primary": compare_rows,
            "by_source": source_rows,
        })
        manifest.update({
            "stage": "completed",
            "finished_at": RR.now_iso(),
            "elapsed_seconds": round(time.time() - self.t0, 1),
            "max_rss_gb": round(GS.rss_gb(), 2),
            "a17_a24_log": dict(self.a17_log),
            "rows_out": {f"table:{k}": v for k, v in n_rows.items()},
            "output_sha256": {
                str(p.relative_to(self.out)).replace("\\", "/"): RR.sha256_file(p)
                for p in sorted(self.out.rglob("*"))
                if p.is_file() and p.name != "run_manifest.json"
            },
        })
        RR.dump_json(self.out / "run_manifest.json", manifest)
        print(f"done -> {self.out}")
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prepare-candidates", action="store_true",
                        help="stage 1: build candidates.csv from transcription.csv")
    parser.add_argument("--answers-only", action="store_true",
                        help="stage 2: run declared systems on new_text only (no gold read) and write check_rows.csv")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--resamples", type=int, default=10_000)
    args = parser.parse_args(argv)
    if args.prepare_candidates:
        return prepare_candidates()
    args.layers_only = False
    args.system_set = "a17"
    return Bank3RunA24(args).execute()


if __name__ == "__main__":
    raise SystemExit(main())
