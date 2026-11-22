"""B1 diagnostic scoring excluding S3 answers without reviewed gold; not a B1 verdict."""
import importlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import s5_resolution_layer as metrics

b1 = importlib.import_module('scripts.125_b1_crosswalk')
s1 = importlib.import_module('scripts.120_s1_resolution_layer')
legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
s3 = importlib.import_module('scripts.121_run_t2_s3')


def main():
    target = b1.BASE / 'sensitivity_metrics.json'
    if target.exists():
        raise FileExistsError(target)
    b1.verify_inputs()
    s3.verify_score_hashes(ROOT, s3.SCORE_HASHES)
    pairs, hashes = [], {}
    for ds in (*legacy.DATASETS, 's3'):
        versions = {}
        for version in ('v6', 'v8'):
            path = b1.ANSWER_DIR / (ds + '_' + version + '.json')
            digest = b1.sha(path)
            if digest != path.with_suffix('.sha256').read_text(encoding='ascii').strip():
                raise ValueError('Frozen answer mismatch')
            value = s1.load_json(path)
            if value['dataset'] != ds or value['version'] != version or value['mismatches']:
                raise ValueError('Invalid answer receipt')
            if version == 'v8':
                s1.verify(value['provenance'])
            versions[version] = {r['row_id']: r for r in value['rows']}
            if len(versions[version]) != len(value['rows']):
                raise ValueError('Duplicate answer')
            hashes[path.relative_to(ROOT).as_posix()] = digest
        if set(versions['v6']) != set(versions['v8']):
            raise ValueError('Different universes')
        for row_id, old in versions['v6'].items():
            new = versions['v8'][row_id]
            if old['cluster'] != new['cluster']:
                raise ValueError('Cluster mismatch')
            pairs.append(dict(dataset=ds, row_id=row_id, cluster=old['cluster'], v6=old['answer'], v7=new['answer']))
    if len(pairs) != 2944:
        raise ValueError('Unexpected universe')
    checks = s3.read_rows(s3.CHECK / 's3_gold_check_result.csv', ('row_id', 'verdict', 'corrected_text'))
    listed = s3.read_rows(s3.CHECK / 'check_rows.csv', ('row_id',))
    if len(checks) != 337 or {r['row_id'] for r in checks} != {r['row_id'] for r in listed} or any(r['verdict'] != 'DUNG' or r['corrected_text'] for r in checks):
        raise ValueError('Review mismatch')
    checked = {r['row_id'] for r in checks}
    excluded = {r['row_id'] for r in pairs if r['dataset'] == 's3' and r['row_id'] not in checked and
                (metrics.informative(r['v6']) or metrics.informative(r['v7']))}
    # Only after all frozen answer hashes have been checked, read gold for retained rows.
    labels = {(ds, r['row_id']): json.loads(json.dumps(r['gold'])) for ds in legacy.DATASETS
              for r in legacy.load(legacy.dump_path(ds))['rows'] if r['scored']}
    table = b1.T2Table.load(b1.GAZ)
    parsed = s3.read_rows(s3.OUT / 'candidates_parsed.csv', ('row_id', 'main', 'old_text', 'cluster'))
    for r in parsed:
        if r['main'] != 'True' or r['row_id'] in excluded:
            continue
        if r['row_id'] in checked:
            gold, _, _ = s3.old_site(table, r['old_text'])
            if gold.status != 'RESOLVED':
                raise ValueError('Unresolved reviewed gold')
            labels['s3', r['row_id']] = list(gold.key)
        else:
            # Unreviewed retained rows have abstentions for both systems, so gold is unused.
            labels['s3', r['row_id']] = None
    rows = [dict(r, gold=labels[r['dataset'], r['row_id']]) for r in pairs
            if r['dataset'] != 's3' or r['row_id'] not in excluded]
    results = {ds: metrics.development_summary([r for r in rows if ds == 'pooled' or r['dataset'] == ds])
               for ds in (*legacy.DATASETS, 's3', 'pooled')}
    omitted = [r for r in pairs if r['dataset'] == 's3' and r['row_id'] in excluded]
    if len(omitted) != 3 or any(metrics.informative(r['v6']) for r in omitted):
        raise ValueError('Unexpected unreviewed answer types')
    scenarios = {}
    for label in ('all_miss', 'all_hit'):
        completed = list(rows)
        for r in omitted:
            answer = r['v7']
            key = metrics.single_key(answer) or answer['set_keys'][0]
            gold = key if label == 'all_hit' else ['__unknown__', '__unknown__', '__unknown__']
            completed.append(dict(r, gold=gold))
        scenarios[label] = {ds: metrics.development_summary([r for r in completed if ds == 'pooled' or r['dataset'] == ds])
                            for ds in ('s3', 'pooled')}
    b1.verify_inputs()
    for name, digest in hashes.items():
        if b1.sha(ROOT / name) != digest:
            raise ValueError('Answer changed during scoring')
    b1.write_json(target, dict(stage='SENSITIVITY_NOT_ASSIGNED_GOLD', excluded_s3=len(excluded), rows=len(rows),
        results=results, scenarios=scenarios, answer_sha256=hashes, ci=dict(resamples=10000, seed=20261014, cluster='new ward code'),
        note='S3 and pooled omit three unreviewed rows in results; scenarios assign hypothetical all-hit or all-miss only for bounds.'))
    print(json.dumps(dict(rows=len(rows), excluded_s3=len(excluded), results=results), ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
