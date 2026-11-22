"""Sprint 5 A2: label-free gate, frozen LOSO decisions, separate scoring."""
import argparse
from collections import Counter
import csv
import hashlib
import importlib
import json
from pathlib import Path
import pickle
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import s5_mondrian as m

OUT = ROOT / 'data/interim/sprint05/a2'
PUBLIC = ROOT / 'data/processed/evaluation/sprint05/a2_mondrian_20261122_v1'
S1 = ROOT / 'data/interim/sprint05/s1/development_v7'
S3 = ROOT / 'data/interim/sprint05/s3'
FEATURES = ROOT / 'data/interim/evaluation/a1_a4_20261116/a1'
DECL = ROOT / 'docs/sprints/sprint_05/14_a2_declaration.md'
SOURCES = ('tb729', 'a15', 'a19', 'a24', 'c1', 's3')


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2); f.write('\n')


def hashes(paths): return {str(p.relative_to(ROOT)): sha(p) for p in paths}
def verify(d):
    for name, expected in d.items():
        if sha(ROOT / name) != expected: raise ValueError('SHA mismatch: ' + name)


def canonical(a):
    return (tuple(m.answer_keys(a)), a['source'])


def gate():
    legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
    s3 = importlib.import_module('scripts.121_run_t2_s3')
    if OUT.exists(): raise FileExistsError(OUT)
    am = read(S1 / 'answers_manifest.json')
    if sha(S1 / 'answers_without_gold.json') != am['answer_sha256']:
        raise ValueError('S1 frozen answers SHA mismatch')
    ag = read(FEATURES / 'gate.json')
    if sha(FEATURES / 'gate_features.pkl') != ag['features_sha256']:
        raise ValueError('A1 features SHA mismatch')
    if sha(S3 / 'answers_v1/frozen_outcomes_without_gold.json') != s3.SCORE_HASHES['data/interim/sprint05/s3/answers_v1/frozen_outcomes_without_gold.json']:
        raise ValueError('S3 answers SHA mismatch')
    s3.verify_score_hashes(ROOT, s3.SCORE_HASHES)
    with (FEATURES / 'gate_features.pkl').open('rb') as f: features = pickle.load(f)['rows']
    lookup = {(x['dataset'], x['row_id']): x for x in features}
    rows = []
    for r in read(S1 / 'answers_without_gold.json')['rows']:
        feature = lookup[(r['dataset'], r['row_id'])]
        if canonical(r['v6']) != canonical(feature['primary']):
            raise ValueError('Feature/frozen baseline mismatch')
        keys = m.answer_keys(r['v6'])
        extra = m.choose_extra(keys, feature['keys'], feature['X'][:, 0])
        rows.append(dict(dataset=r['dataset'], row_id=r['row_id'], cluster=r['cluster'] or r['dataset'] + ':' + r['row_id'],
                         answer=r['v6'], extra=extra, tier=m.stratum(r['v6'])))
    with (S3 / 'prepared_v1/candidates_parsed.csv').open(encoding='utf-8-sig', newline='') as f:
        clusters = {r['row_id']: r['cluster'] for r in csv.DictReader(f)}
    for r in read(S3 / 'answers_v1/frozen_outcomes_without_gold.json')['rows']:
        if r['main']:
            a = r['systems']['PRIMARY+S1']
            rows.append(dict(dataset='s3', row_id=r['row_id'], cluster=clusters[r['row_id']] or 's3:' + r['row_id'],
                             answer=a, extra=None, tier=m.stratum(a)))
    ids = [(r['dataset'], r['row_id']) for r in rows]
    if len(ids) != len(set(ids)): raise ValueError('Duplicate rows')
    counts = {ds: dict(Counter(r['tier'] for r in rows if r['dataset'] == ds and r['tier'])) for ds in (*SOURCES, 'pooled')}
    counts['pooled'] = dict(Counter(r['tier'] for r in rows if r['tier']))
    status = 'PASS' if sum(n >= 30 for n in counts['pooled'].values()) >= 2 else 'STOP'
    paths = [DECL, Path(__file__), ROOT / 'src/evaluation/s5_mondrian.py', S1 / 'answers_without_gold.json',
             S1 / 'answers_manifest.json', FEATURES / 'gate_features.pkl', FEATURES / 'gate.json',
             S3 / 'answers_v1/frozen_outcomes_without_gold.json', S3 / 'prepared_v1/candidates_parsed.csv']
    paths += [legacy.dump_path(ds) for ds in SOURCES[:-1]]
    paths += [ROOT / k for k in s3.SCORE_HASHES if ROOT / k not in paths]
    paths += list((ROOT / 'data/processed/gazetteer/s3_v2').glob('*.csv'))
    deps = hashes(paths)
    write(OUT / 'features.json', {'rows': rows})
    write(OUT / 'gate.json', dict(stage='GATE_NO_LABELS', status=status, counts=counts,
        definitions='mode:source; single and set parents', input_sha256=deps, features_sha256=sha(OUT / 'features.json')))
    print(json.dumps(dict(status=status, counts=counts), ensure_ascii=False))


def checked_gate():
    g = read(OUT / 'gate.json'); verify(g['input_sha256'])
    if sha(OUT / 'features.json') != g['features_sha256']: raise ValueError('features SHA mismatch')
    if g['status'] != 'PASS': raise ValueError('Gate stopped')
    return g


def labels(ds):
    if ds != 's3':
        legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
        with legacy.dump_path(ds).open('rb') as f: data = pickle.load(f)
        return {r['row_id']: tuple(r['gold']) for r in data['rows'] if r['scored']}
    s3 = importlib.import_module('scripts.121_run_t2_s3')
    table = s3.T2Table.load(s3.C1.GAZETTEER)
    with (S3 / 'prepared_v1/candidates_parsed.csv').open(encoding='utf-8-sig', newline='') as f:
        data = [r for r in csv.DictReader(f) if r['main'] == 'True']
    result = {}
    for r in data:
        gold, _, _ = s3.old_site(table, r['old_text'])
        if gold.status != 'RESOLVED': raise ValueError('S3 unresolved gold')
        result[r['row_id']] = tuple(gold.key)
    return result


def decide():
    checked_gate()
    if (OUT / 'decisions.json').exists(): raise FileExistsError('decisions already exist')
    rows = read(OUT / 'features.json')['rows']
    decisions, receipts = [], {}
    for holdout in SOURCES:
        # Each fold only projects labels of the other five sources.
        calibration_labels = {ds: labels(ds) for ds in SOURCES if ds != holdout}
        pool = [r for r in rows if r['dataset'] != holdout and r['tier']]
        stats = {}
        for tier in sorted({r['tier'] for r in rows if r['tier']}):
            subset = [r for r in pool if r['tier'] == tier]
            parent = tier.split(':')[0]
            fallback = len(subset) < 10
            if fallback: subset = [r for r in pool if r['tier'].split(':')[0] == parent]
            n = len(subset)
            hits = sum(calibration_labels[r['dataset']][r['row_id']] in m.answer_keys(r['answer']) for r in subset)
            stats[tier] = dict(n=n, hits=hits, parent=fallback, lower=m.cp_lower(hits, n) if n >= 10 else 0.)
        for r in rows:
            if r['dataset'] != holdout: continue
            result, action = m.decide(r['answer'], stats[r['tier']]['lower'] if r['tier'] else 0., r['extra'])
            decisions.append(dict(dataset=holdout, row_id=r['row_id'], cluster=r['cluster'], baseline=r['answer'],
                                  tier=r['tier'], result=result, action=action))
        receipts[holdout] = stats
        del calibration_labels
    write(OUT / 'decisions.json', dict(stage='DECISIONS_FROZEN', rows=decisions, calibration=receipts))
    write(OUT / 'decisions_manifest.json', dict(stage='DECISIONS_FROZEN', gate_sha256=sha(OUT / 'gate.json'),
          decisions_sha256=sha(OUT / 'decisions.json')))
    print(json.dumps(dict(stage='DECISIONS_FROZEN', sha256=sha(OUT / 'decisions.json'), rows=len(decisions))))


def score():
    checked_gate()
    manifest = read(OUT / 'decisions_manifest.json')
    if manifest['stage'] != 'DECISIONS_FROZEN' or manifest['gate_sha256'] != sha(OUT / 'gate.json') or manifest['decisions_sha256'] != sha(OUT / 'decisions.json'):
        raise ValueError('Decision SHA mismatch')
    if (OUT / 'metrics.json').exists() or PUBLIC.exists(): raise FileExistsError('Score output exists')
    rows = read(OUT / 'decisions.json')['rows']
    by_source = {}
    for ds in SOURCES:
        gold = labels(ds)
        subset = [r for r in rows if r['dataset'] == ds]
        if {r['row_id'] for r in subset} != set(gold): raise ValueError('Label universe mismatch ' + ds)
        for r in subset: r['gold'] = gold[r['row_id']]
        by_source[ds] = summarize(subset)
    by_source['pooled'] = summarize(rows)
    pooled = by_source['pooled']; b, a = pooled['baseline'], pooled['a2']
    criteria = dict(C1=a['single'] > 0 and a['correct']/a['single'] >= .90 and
                    sum(v['a2']['single'] > 0 and v['a2']['correct']/v['a2']['single'] >= .88 for v in by_source.values() if v is not pooled) >= 5,
                    C2=a['sets'] > 0 and a['hits']/a['sets'] >= .95,
                    C3=(b['informative']-a['informative'])/pooled['rows'] <= .03,
                    C4=all(by_source[ds]['a2']['errors'] <= by_source[ds]['baseline']['errors'] for ds in SOURCES))
    report = dict(stage='SCORED', decision_sha256=manifest['decisions_sha256'], results=by_source,
                  criteria=criteria, conclusion='SUPPORTED_ON_DEV' if all(criteria.values()) else 'NEGATIVE')
    write(OUT / 'metrics.json', report)
    public = {ds: {k: v for k, v in item.items() if k not in ('ci',)} for ds, item in by_source.items()}
    write(PUBLIC / 'counts.json', dict(results=public, criteria=criteria, conclusion=report['conclusion'], decision_sha256=manifest['decisions_sha256']))
    print(json.dumps(report, ensure_ascii=False))


def summarize(rows):
    import numpy as np
    from src.evaluation.stats import cluster_bootstrap_ci
    counts, vectors = {}, {}
    for name in ('baseline', 'a2'):
        keys = [m.answer_keys(r['baseline']) if name == 'baseline' else [tuple(k) for k in r['result']] for r in rows]
        singles = [i for i, k in enumerate(keys) if len(k) == 1]
        sets = [i for i, k in enumerate(keys) if len(k) >= 2]
        correct = sum(rows[i]['gold'] in keys[i] for i in singles)
        counts[name] = dict(single=len(singles), correct=correct, errors=len(singles)-correct,
                            sets=len(sets), hits=sum(rows[i]['gold'] in keys[i] for i in sets),
                            informative=sum(bool(k) for k in keys))
        vectors[name] = keys
    def ci(indices, values):
        return cluster_bootstrap_ci(lambda x: float(np.mean(x)), values, [rows[i]['cluster'] for i in indices],
                                    n_resamples=10000, seed=20261014)
    a = vectors['a2']; b = vectors['baseline']
    single = [i for i, k in enumerate(a) if len(k) == 1]
    sets = [i for i, k in enumerate(a) if len(k) >= 2]
    return dict(rows=len(rows), baseline=counts['baseline'], a2=counts['a2'], actions=dict(Counter(r['action'] for r in rows)),
                ci=dict(single=ci(single, [int(rows[i]['gold'] in a[i]) for i in single]),
                        set=ci(sets, [int(rows[i]['gold'] in a[i]) for i in sets]),
                        delta_coverage=ci(list(range(len(rows))), [int(bool(x))-int(bool(y)) for x, y in zip(a, b)])))


def main():
    p = argparse.ArgumentParser(description=__doc__); modes = p.add_mutually_exclusive_group(required=True)
    for mode in ('gate', 'decide', 'score'): modes.add_argument('--' + mode, action='store_true')
    a = p.parse_args(); {'gate': gate, 'decide': decide, 'score': score}[next(k for k, v in vars(a).items() if v)]()


if __name__ == '__main__': main()
