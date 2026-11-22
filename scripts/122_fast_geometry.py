"""Rebuild S1 development geometry without gold; compare to frozen outcomes."""
import argparse
import importlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation.s5_geom_cache import GeometryCache
from src.evaluation.t2_lookup import T2Table, street_key

S1 = importlib.import_module('scripts.120_s1_resolution_layer')
LEGACY = importlib.import_module('scripts.119_run_t2_a1_a4')
OUT = REPO / 'data/interim/sprint05/a3_speed'
FROZEN_SHA = '8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893'


def run(dataset, mode):
    frozen_path = S1.RUN / 'answers_without_gold.json'
    if S1.sha(frozen_path) != FROZEN_SHA:
        raise ValueError('Frozen answer SHA mismatch')
    frozen = S1.load_json(frozen_path)
    expected = {(r['dataset'], r['row_id']): r for r in frozen['rows']}
    if len(expected) != len(frozen['rows']):
        raise ValueError('Duplicate frozen keys')
    build = S1.load_json(S1.V7 / 'build_report.json')
    S1.verify({**S1.build_inputs(build), **build['output_sha256']})
    before = S1.development_inputs(LEGACY)
    before.update(build['output_sha256'])
    config = S1.load_json(LEGACY.C1.A24_MANIFEST)['dev_frozen']['systems']['PRIMARY']
    if config['tau'] != .15 or config != frozen['config']:
        raise ValueError('Frozen config mismatch')
    start = time.perf_counter()
    table = T2Table.load(REPO / 'data/processed/gazetteer/s3_v2')
    places = LEGACY.load(REPO / LEGACY.S24.PLACES_PKL)
    catalogs = {n: S1.geometry_catalog(LEGACY, p, table) for n, p in (('v6', S1.V6), ('v7', S1.V7))}
    setup_seconds = time.perf_counter() - start
    print(json.dumps(dict(dataset=dataset, mode=mode, stage='setup', seconds=setup_seconds)), flush=True)
    start = time.perf_counter()
    data = LEGACY.project(LEGACY.load(LEGACY.dump_path(dataset)))
    original = LEGACY.BUILDER.resolve_dump_without_gold(data, config, places)
    # Frozen JSON turns tuple keys into lists. Compare in the same JSON value domain.
    original_bad = sum(json.loads(json.dumps(LEGACY.A2.a4_outcome(outcome))) != expected[(dataset, row['row_id'])]['v6']
                       for row, outcome in zip(data['rows'], original) if row['scored'])
    raw_bad = sum(LEGACY.A2.a4_outcome(outcome) != expected[(dataset, row['row_id'])]['v6']
                  for row, outcome in zip(data['rows'], original) if row['scored'])
    print(json.dumps(dict(dataset=dataset, stage='original_comparison', raw_mismatches=raw_bad,
                          json_mismatches=original_bad)), flush=True)
    if original_bad:
        raise ValueError('Original v6 differs from frozen JSON')
    names = {street_key(r['street']) for r in data['rows'] if r['street']} - {''}
    _, _, points = LEGACY.inference_context(dataset, data, [], names)
    preparation_seconds = time.perf_counter() - start
    print(json.dumps(dict(dataset=dataset, mode=mode, stage='preparation', seconds=preparation_seconds)), flush=True)
    cache = GeometryCache()
    geo = LEGACY.S24.G
    old_function = geo.street_lengths
    if mode == 'fast':
        geo.street_lengths = cache.street_lengths
    timings, mismatches, counts = {}, {}, {}
    try:
        for version in ('v6', 'v7'):
            start = time.perf_counter()
            geometry = S1.rebuild_geometry(LEGACY, data, catalogs[version], table)
            geom_seconds = time.perf_counter() - start
            start = time.perf_counter()
            rebuilt = S1.rebuild_row_layers(LEGACY, data, geometry, points)
            layers_seconds = time.perf_counter() - start
            start = time.perf_counter()
            outcomes = LEGACY.BUILDER.resolve_dump_without_gold(rebuilt, config, places)
            resolve_seconds = time.perf_counter() - start
            timings[version] = dict(geometry_seconds=geom_seconds, row_layers_seconds=layers_seconds, resolve_seconds=resolve_seconds)
            bad = []
            seen = set()
            for row, outcome in zip(data['rows'], outcomes):
                if not row['scored']:
                    continue
                key = (dataset, row['row_id'])
                if key in seen or key not in expected:
                    raise ValueError('Frozen row key mismatch')
                seen.add(key)
                if json.loads(json.dumps(LEGACY.A2.a4_outcome(outcome))) != expected[key][version]:
                    bad.append(row['row_id'])
            if seen != {k for k in expected if k[0] == dataset}:
                raise ValueError('Frozen row universe mismatch')
            mismatches[version], counts[version] = len(bad), len(seen)
            if version == 'v6' and any(LEGACY.A2.a4_outcome(a) != LEGACY.A2.a4_outcome(b) for a, b in zip(original, outcomes)):
                raise ValueError('v6 differs from original on full row universe')
            print(json.dumps(dict(dataset=dataset, mode=mode, version=version, seconds=timings[version], mismatches=len(bad))), flush=True)
            if bad:
                OUT.mkdir(parents=True, exist_ok=True)
                S1.write_json(OUT / (mode + '_' + dataset + '_failure.json'),
                              dict(dataset=dataset, version=version, mismatch_count=len(bad), mismatch_row_ids=bad))
                raise ValueError('Outcome mismatch; no tolerance applied')
    finally:
        geo.street_lengths = old_function
    S1.verify(before)
    result = dict(dataset=dataset, mode=mode, frozen_sha256=FROZEN_SHA, setup_seconds=setup_seconds,
                  preparation_seconds=preparation_seconds, timings=timings, mismatches=mismatches,
                  compared_rows=counts, cache_hits=cache.hits, cache_misses=cache.misses)
    OUT.mkdir(parents=True, exist_ok=True)
    S1.write_json(OUT / (mode + '_' + dataset + '.json'), result)
    return result


def summarize():
    baseline_path = OUT / 'baseline_a24.json'
    fast = {ds: S1.load_json(OUT / ('fast_' + ds + '.json')) for ds in LEGACY.DATASETS}
    if any(r['frozen_sha256'] != FROZEN_SHA or any(r['mismatches'].values()) for r in fast.values()):
        raise ValueError('Equivalence failed')
    counts = {ds: r['compared_rows'] for ds, r in fast.items()}
    if any(sum(c[v] for c in counts.values()) != 2476 for v in ('v6', 'v7')):
        raise ValueError('Frozen universe size mismatch')
    baseline_files = [OUT / ('baseline_' + ds + '.json') for ds in ('a24', 'tb729')]
    S1.write_json(OUT / 'baseline_timing.json', dict(scope='completed datasets',
                  a24_complete=baseline_path.is_file(), results=[S1.load_json(p) for p in baseline_files if p.is_file()]))
    S1.write_json(OUT / 'equivalence.json', dict(frozen_sha256=FROZEN_SHA, datasets=fast,
                  total_rows_per_version=2476, total_mismatches={v: sum(r['mismatches'][v] for r in fast.values()) for v in ('v6', 'v7')}))
    print(json.dumps(dict(stage='SUMMARY_COMPLETE', counts=counts), ensure_ascii=False), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', choices=LEGACY.DATASETS)
    parser.add_argument('--mode', choices=('baseline', 'fast'))
    parser.add_argument('--summarize', action='store_true')
    args = parser.parse_args()
    if args.summarize:
        if args.dataset or args.mode:
            parser.error('--summarize is exclusive')
        summarize()
    elif args.dataset and args.mode:
        run(args.dataset, args.mode)
    else:
        parser.error('--dataset and --mode are required')
