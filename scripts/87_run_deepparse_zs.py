"""DP-ZS-FT (package A5): zero-shot Deepparse FastText on the Sprint 3 T0 test, inference only.

Usage (repository root; the first three stages run in ``~/.venv_deepparse``, ``score`` in ``~/.venv_dacn``):
    python -m scripts.87_run_deepparse_zs fetch
    python -m scripts.87_run_deepparse_zs lock --approval-ref <owner decision reference>
    python -m scripts.87_run_deepparse_zs infer
    python -m scripts.87_run_deepparse_zs score

Order of work (one run directory, never overwritten):
1. ``fetch`` fills the offline cache and checks the pinned Hub commit and weight hash;
2. ``lock`` writes a new resource lock only for the audited files and an explicit owner decision reference;
   the Sprint 3 template, evidence file, adapters and gate are unchanged, and the gate still validates it;
3. ``infer`` reads only sample_id/text, runs the locked adapter, stores raw native tags, then declares
   the systems, measures and seed in ``run_manifest.json`` before any score exists;
4. ``score`` re-derives every span from the raw tags and scores against gold and the frozen predictions.
Nothing here is selected on the test split, which has been observed: results are POST_HOC_SECONDARY.
Predictions contain address text, so they stay in the gitignored ``data/interim``.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SCRIPT_VERSION = "deepparse-zs-run-v1"
SYSTEM = "DP-ZS-FT"
BASELINES = ("HEUR-JW", "CRF-INDEP", "PHOBERT-CRF")
DEFAULT_OUT = Path("data/processed/evaluation/sprint04/deepparse_zs_20261103_v1")
DEFAULT_WORK = Path("data/interim/modeling/sprint04/deepparse_zs_20261103_v1")
DEFAULT_CACHE = Path("data/interim/modeling/sprint04/deepparse_cache_v1")
CORPUS_DIR = Path("data/processed/annotation/sprint03/corpus_v1_release2")
TEST_INPUT = "test_input.jsonl"

HF_REPO = "deepparse/fasttext-base"
HF_REVISION = "fd3d3b5c08c083992bc6246dc0d08708509ebf4d"  # commit whose model card declares license: mit
HF_AUDITED_REVISION = "908f403d0432a8e650da41e08d01bd33d77ac47f"  # Sprint 3 audit; same weight blob
WEIGHTS_SHA256 = "9cce032b1252c789ffaf7958f4d80d09c354f874095262259b397b5618c7691b"
HF_MODEL_DIR = "models--" + HF_REPO.replace("/", "--")
EMBEDDING_FILE = "cc.fr.300.bin"
EMBEDDING_ETAG = "3d752cc6822664b37bfeacc2ad0edc90-537"
EMBEDDING_SHA256 = "e2c87273d7ac43adb1dc56d3b6f305aec16c850c040b824f2fc44978e3bb5d52"
LOCK_NAME = "resource_lock.json"
TOKEN_RE = re.compile(r"[^\s,]+")  # same reversible raw token stream as align_native_tokens
SOURCE_FILES = (
    "scripts/87_run_deepparse_zs.py", "scripts/69_bootstrap_frozen_results.py",
    "src/evaluation/adapters/deepparse_adapter.py", "src/evaluation/adapters/deepparse_locked_adapter.py",
    "src/modeling/deepparse_training.py", "src/modeling/resources.py", "configs/deepparse_native_mapping_v1.json",
    "src/evaluation/frozen_reliability.py", "src/evaluation/stats.py", "src/evaluation/span_scorer.py",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO / path


def dump_json(path: Path, value, default=None) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=default) + "\n", encoding="utf-8")


def refuse_existing(path: Path) -> Path:
    if path.exists():
        raise FileExistsError(f"{path} already exists; refusing to overwrite. Use a _v2 directory.")
    return path


# ------------------------------------------------------------------ resources
def fetch(cache: Path) -> dict:
    """Native download into the project cache; the exact commit and weight blob are checked afterwards."""
    from deepparse.download_tools import download_fasttext_embeddings
    from huggingface_hub import snapshot_download

    cache.mkdir(parents=True, exist_ok=True)
    snapshot_download(HF_REPO, cache_dir=str(cache), revision="main")
    model_dir = cache / HF_MODEL_DIR
    revision = (model_dir / "refs" / "main").read_text(encoding="utf-8").strip()
    if revision != HF_REVISION:
        raise ValueError(f"Hub main moved to {revision}; review its license before using it")
    weights = sha256_file(model_dir / "snapshots" / revision / "model.safetensors")
    if weights != WEIGHTS_SHA256:
        raise ValueError(f"Weight hash {weights} differs from the audited blob")
    download_fasttext_embeddings(str(cache), verbose=False)
    shutil.rmtree(cache / ".locks", ignore_errors=True)  # hub lock files are not resources
    return {"revision": revision, "weights_sha256": weights, "embedding_bytes": (cache / EMBEDDING_FILE).stat().st_size}


def cache_files(cache: Path) -> dict[str, str]:
    files = {p.relative_to(cache).as_posix(): sha256_file(p) for p in sorted(cache.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts}
    # Hub keeps a .lock marker beside shared blobs; it is declared like any other file, not a partial download.
    leftovers = [name for name in files if name.endswith((".gz", ".part", ".incomplete"))]
    if leftovers:
        raise ValueError(f"Cache holds unfinished downloads: {leftovers}")
    if EMBEDDING_FILE not in files or WEIGHTS_SHA256 not in files.values():
        raise ValueError("Cache lacks the declared embedding or weight file")
    # License review covers these exact artifacts; a matching hash in the lock alone would only prove self-consistency.
    if files[EMBEDDING_FILE] != EMBEDDING_SHA256:
        raise ValueError(f"Embedding hash {files[EMBEDDING_FILE]} differs from the audited file")
    ref = cache / HF_MODEL_DIR / "refs" / "main"
    if not ref.is_file() or ref.read_text(encoding="utf-8").strip() != HF_REVISION:
        raise ValueError("Cached Hub ref is not the license-reviewed commit")
    return files


def build_lock(cache_path: str, files: dict[str, str], approval_ref: str) -> dict:
    """Both components share one directory, and the gate requires each to declare all of its files."""
    if not approval_ref.strip():
        raise ValueError("CLEARED needs an owner decision reference")
    shared = {"path": cache_path, "files": files, "license_status": "CLEARED"}
    return {
        "model_family": "DP-FT-FT",  # family key the zero-shot gate validates; not a permission to train
        "status": "ACTIVE_ZERO_SHOT_LOCK_FROM_REAL_FILES",
        "approval_ref": approval_ref,
        "supersedes_nothing": "configs/modeling/sprint03 template and evidence files stay unchanged",
        "components": {
            "base_checkpoint": {
                **shared, "revision": HF_REVISION, "audited_revision_same_blob": HF_AUDITED_REVISION,
                "weights_sha256": WEIGHTS_SHA256, "license_identifier": "MIT",
                "source_url": f"https://huggingface.co/{HF_REPO}",
                "license_evidence": [f"https://huggingface.co/{HF_REPO}/raw/{HF_REVISION}/README.md",
                                     "https://github.com/GRAAL-Research/deepparse/issues/327"],
            },
            "embedding": {
                **shared, "revision": EMBEDDING_ETAG, "revision_kind": "http_etag_not_sha256",
                "file": EMBEDDING_FILE, "license_identifier": "CC-BY-SA-3.0",
                "source_url": f"https://dl.fbaipublicfiles.com/fasttext/vectors-crawl/{EMBEDDING_FILE}.gz",
                "license_evidence": ["https://fasttext.cc/docs/en/crawl-vectors.html"],
                "notices": ["Credit the FastText vector publisher", "Cite Grave et al. 2018",
                            "ShareAlike applies when distributing adapted embeddings; none are distributed here"],
            },
        },
    }


def write_lock(cache: Path, out: Path, approval_ref: str) -> Path:
    lock_path = refuse_existing(out / LOCK_NAME)
    lock = build_lock(project_path(cache), cache_files(cache), approval_ref)
    out.mkdir(parents=True, exist_ok=True)
    dump_json(lock_path, lock)
    return lock_path


def project_path(path: Path) -> str:
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


# ------------------------------------------------------------------ inference
def load_test_samples() -> tuple[list[dict], str]:
    """Text-only input: the release hash is checked and any field beyond sample_id/text is rejected."""
    from src.evaluation.dev_runner import read_jsonl, validate_dev_samples

    path = REPO / CORPUS_DIR / TEST_INPUT
    manifest = json.loads((REPO / CORPUS_DIR / "manifest.json").read_text(encoding="utf-8"))
    digest = sha256_file(path)
    if digest != manifest["output_sha256"][TEST_INPUT]:
        raise ValueError(f"{TEST_INPUT} does not match the corpus manifest hash")
    samples = read_jsonl(path)
    validate_dev_samples(samples)
    return samples, digest


def infer(out: Path, work: Path) -> dict:
    from src.evaluation.adapters.deepparse_adapter import MAPPING_VERSION, SUPPORTED_LABELS
    from src.evaluation.adapters.deepparse_locked_adapter import LockedDeepparseFastTextAdapter

    lock_path = out / LOCK_NAME
    if not lock_path.is_file():
        raise FileNotFoundError(lock_path)
    refuse_existing(out / "run_manifest.json")
    refuse_existing(work)
    samples, input_digest = load_test_samples()
    adapter = LockedDeepparseFastTextAdapter(lock_path)  # raises unless the Sprint 3 gate passes
    work.mkdir(parents=True)
    rows = []
    with (work / "raw_native.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for sample in samples:
            output = adapter.parse_spans(sample["text"], sample["sample_id"])
            stream.write(json.dumps({"sample_id": sample["sample_id"], **output.raw_output}, ensure_ascii=False) + "\n")
            stream.flush()
            rows.append(output.to_dict())
    with (work / "predictions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    freeze = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True, check=True)
    manifest = {
        "script_version": SCRIPT_VERSION, "status": "DECLARED_BEFORE_SCORING", "declared_at": now_iso(),
        "work_package": "A5 (17k_agent_prompt_deepparse_zs.md)", "label": "POST_HOC_SECONDARY",
        "system": SYSTEM, "baselines_from_frozen_predictions": list(BASELINES),
        "mapping_version": MAPPING_VERSION, "supported_labels": list(SUPPORTED_LABELS),
        "fine_tuned": False, "t1_implemented": False, "seed_inference": "not applicable: no sampling or training",
        "measures": {"support5": "gold and predictions restricted to the 5 supported labels",
                     "full11": "all 11 labels; gold spans of unsupported labels count as FN"},
        "statistics": {"ci": "percentile sample bootstrap as WP3a", "paired": "DP-ZS-FT minus each baseline, per measure",
                       "holm_family": "3 baselines within one measure"},
        "inputs_sha256": {f"{CORPUS_DIR.as_posix()}/{TEST_INPUT}": input_digest,
                          f"{CORPUS_DIR.as_posix()}/manifest.json": sha256_file(REPO / CORPUS_DIR / "manifest.json"),
                          LOCK_NAME: sha256_file(lock_path)},
        "code_sha256": {name: sha256_file(REPO / name) for name in SOURCE_FILES},
        "runtime": {"python": platform.python_version(), "pip_freeze": freeze.stdout.splitlines(),
                    "model_version": getattr(adapter.parser, "version", None)},
        "work_files": {name: {"sha256": sha256_file(work / name), "rows": len(samples)}
                       for name in ("raw_native.jsonl", "predictions.jsonl")},
        "rows_in": len(samples), "rows_out": len(rows),
    }
    dump_json(out / "run_manifest.json", manifest)
    return {"rows": len(rows), "status": manifest["status"]}


# -------------------------------------------------------------------- scoring
def restrict_counts(by_label, label_order, labels):
    """(tp, fp, fn) per sample over ``labels`` and the exact-match flag on that same label set."""
    indices = [label_order.index(label) for label in labels]
    counts = by_label[:, indices, :].sum(axis=1)
    return counts, ((counts[:, 1] + counts[:, 2]) == 0).astype(int)


def native_tag(component) -> str:
    tag = component[1]
    return tag[0] if isinstance(tag, (tuple, list)) else tag


def alignment_summary(rows: list[dict]) -> dict:
    """Coverage counts tokens of rejected samples as uncovered, so rejection cannot inflate it."""
    tags, reasons, errors = Counter(), Counter(), Counter()
    total = aligned_tokens = mapped_tokens = aligned_samples = 0
    for row in rows:
        text = row["raw_text"]
        count = len(TOKEN_RE.findall(text))
        total += count
        tags.update(native_tag(c) for c in row["raw_output"]["native_tokens"])
        if row["trace"].get("alignment") != "ORDERED_EXACT_ROUND_TRIP":
            errors[row.get("error") or "UNKNOWN"] += 1
            continue
        aligned_samples += 1
        aligned_tokens += count
        for entry in row["trace"]["mapping_log"]:
            reasons[entry["reason"]] += 1
            if entry["schema_label"]:
                mapped_tokens += len(TOKEN_RE.findall(text[entry["start"]:entry["end"]]))
    return {"n_samples": len(rows), "aligned_samples": aligned_samples, "rejected_samples": len(rows) - aligned_samples,
            "raw_tokens": total, "aligned_tokens": aligned_tokens, "mapped_tokens": mapped_tokens,
            "token_alignment_coverage": aligned_tokens / total if total else None,
            "token_mapped_share": mapped_tokens / total if total else None,
            "abstained_samples": sum(bool(row["abstain"]) for row in rows),
            "native_tag_tokens": dict(sorted(tags.items())), "mapping_group_reasons": dict(sorted(reasons.items())),
            "rejection_errors": dict(sorted(errors.items()))}


def remap_mismatches(rows: list[dict]) -> list[str]:
    """Every stored prediction must be reproducible from the raw native tags alone."""
    from src.evaluation.adapters.deepparse_adapter import map_native_output

    bad = []
    for row in rows:
        try:
            got = [span.to_dict() for span in map_native_output(row["raw_text"], row["raw_output"]["native_tokens"])[0]]
        except ValueError:
            got = None
        want = None if row["trace"].get("alignment") == "REJECTED" else row["spans"]
        if got != want:
            bad.append(row["sample_id"])
    return bad


def system_row(fr, m69, system: str, measure: str, counts, exact) -> dict:
    sums = counts.sum(axis=0)
    row = {"system": system, "measure": measure, "n_samples": len(counts), "gold_spans": int(sums[0] + sums[2]),
           "tp": int(sums[0]), "fp": int(sums[1]), "fn": int(sums[2])}
    for name, stat in (("precision", fr.precision_stat), ("recall", fr.recall_stat), ("f1", fr.f1_stat)):
        result = m69.fmt_ci(fr.bootstrap(stat, counts))
        row.update({name: result["estimate"], f"{name}_ci_low": result["ci_low"], f"{name}_ci_high": result["ci_high"],
                    f"{name}_status": result["status"]})
    result = m69.fmt_ci(fr.bootstrap(lambda units: float(units.mean()), exact.astype(float)))
    row.update({"exact_n": int(exact.sum()), "exact_rate": result["estimate"], "exact_ci_low": result["ci_low"],
                "exact_ci_high": result["ci_high"], "exact_status": result["status"]})
    return row


def label_rows(fr, m69, system: str, data: dict, labels) -> list[dict]:
    rows = []
    for index, label in enumerate(labels):
        counts = data["by_label"][:, index, :]
        sums = counts.sum(axis=0)
        support = int(sums[0] + sums[2])
        base = {"system": system, "label": label, "gold_support": support, "tp": int(sums[0]), "fp": int(sums[1]),
                "fn": int(sums[2]), "support_flag": fr.support_flag(support)}
        if support == 0:
            rows.append({**base, "f1": None, "ci_low": None, "ci_high": None, "status": fr.support_flag(0)})
            continue
        result = m69.fmt_ci(fr.bootstrap(fr.f1_stat, counts))
        rows.append({**base, "f1": result["estimate"], "ci_low": result["ci_low"], "ci_high": result["ci_high"],
                     "status": result["status"]})
    return rows


def score(out: Path, work: Path) -> dict:
    from src.evaluation import frozen_reliability as fr
    from src.evaluation.adapters.deepparse_adapter import SUPPORTED_LABELS
    from src.evaluation.dev_runner import read_jsonl
    from src.evaluation.schema import SPAN11_LABELS

    m69 = importlib.import_module("scripts.69_bootstrap_frozen_results")
    refuse_existing(out / "metrics.json")
    manifest = json.loads((out / "run_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "DECLARED_BEFORE_SCORING":
        raise ValueError("Run manifest was not declared before scoring")
    for name, info in manifest["work_files"].items():
        if sha256_file(work / name) != info["sha256"]:
            raise ValueError(f"{name} differs from the run manifest")
    changed = [name for name, digest in manifest["code_sha256"].items() if sha256_file(REPO / name) != digest]
    if changed:
        raise ValueError(f"Code changed after inference: {changed}")

    paths = fr.test_prediction_paths()
    paths = {name: paths[name] for name in BASELINES}
    frozen = fr.verify_frozen_hashes(paths)  # stops before any statistic if a hash differs
    golds, excluded = fr.load_gold("test")
    rows = read_jsonl(work / "predictions.jsonl")
    remapped = remap_mismatches(rows)
    if remapped:
        raise ValueError(f"Predictions differ from the raw native tags: {remapped}")
    systems = {name: m69.load_system(name, path, golds, excluded) for name, path in paths.items()}
    for name in BASELINES:
        micro = systems[name]["metrics"]["t0_exact_span"]["micro"]
        if (micro["precision"], micro["recall"], micro["f1"]) != fr.PUBLISHED_T0[name]:
            raise ValueError(f"{name}: published T0 score not reproduced")
    systems[SYSTEM] = m69.load_system(SYSTEM, work / "predictions.jsonl", golds, excluded)
    if not systems[SYSTEM]["all_predicted_khong_ro"]:
        raise ValueError("DP-ZS-FT has no T1 head but a system was predicted")

    labels = list(SPAN11_LABELS)
    measures = {"support5": list(SUPPORTED_LABELS), "full11": labels}
    order = (SYSTEM, *BASELINES)
    system_rows, comparisons = [], []
    for measure, chosen in measures.items():
        reduced = {name: restrict_counts(systems[name]["by_label"], labels, chosen) for name in order}
        system_rows.extend(system_row(fr, m69, name, measure, *reduced[name]) for name in order)
        family = []
        for baseline in BASELINES:
            result = fr.paired_comparison(fr.f1_stat, reduced[SYSTEM][0], reduced[baseline][0],
                                          reduced[SYSTEM][1], reduced[baseline][1])
            family.append({"measure": measure, **m69._comparison_row("T0_micro_F1", SYSTEM, baseline, len(golds), result, {})})
        for key in ("p_randomization", "p_mcnemar"):
            for row, adjusted in zip(family, fr.holm_adjust([r[key] for r in family])):
                row[key.replace("p_", "p_holm_")] = adjusted
        comparisons.extend(family)
    per_label = [row for name in order for row in label_rows(fr, m69, name, systems[name], labels)]
    alignment = alignment_summary(rows)
    tables = out / "tables"
    tables.mkdir()
    m69.write_csv(tables / "system_metrics.csv", system_rows)
    m69.write_csv(tables / "label_metrics.csv", per_label)
    m69.write_csv(tables / "paired_comparisons.csv", comparisons)
    scalar = {k: v for k, v in alignment.items() if not isinstance(v, dict)}
    m69.write_csv(tables / "alignment.csv", [scalar])
    m69.write_csv(tables / "native_tags.csv", [{"native_tag": tag, "tokens": count}
                                               for tag, count in alignment["native_tag_tokens"].items()])
    dump_json(out / "metrics.json", {"label": "POST_HOC_SECONDARY", "alignment": alignment, "systems": system_rows,
                                     "labels": per_label, "comparisons": comparisons, "t1": "NOT_IMPLEMENTED"},
              default=m69._json_default)
    outputs = [out / "metrics.json", *sorted(tables.glob("*.csv"))]
    manifest.update({"status": "COMPLETE", "finished_at": now_iso(), "seed_bootstrap": fr.SEED,
                     "n_resamples": fr.N_RESAMPLES, "frozen_predictions": frozen,
                     "gold_test_sha256": sha256_file(fr.CORPUS_DIR / "test_benchmark_t0.jsonl"),
                     "outputs_sha256": {p.relative_to(out).as_posix(): sha256_file(p) for p in outputs}})
    dump_json(out / "run_manifest.json", manifest)
    return {row["measure"] + "|" + row["system"]: row["f1"] for row in system_rows}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stage", choices=("fetch", "lock", "infer", "score"))
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--work-dir", type=Path, default=DEFAULT_WORK)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--approval-ref", help="owner decision that clears the license; required by the lock stage")
    args = parser.parse_args(argv)
    if args.stage == "lock" and not args.approval_ref:
        parser.error("the lock stage requires --approval-ref")
    out, work, cache = resolve(args.output), resolve(args.work_dir), resolve(args.cache_dir)
    if args.stage == "fetch":
        result = fetch(cache)
    elif args.stage == "lock":
        result = {"lock": project_path(write_lock(cache, out, args.approval_ref))}
    elif args.stage == "infer":
        result = infer(out, work)
    else:
        result = score(out, work)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
