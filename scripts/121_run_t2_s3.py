"""S3 preparation and label-free frozen inference."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import importlib
import json
from pathlib import Path
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from src.evaluation import t2_external_bank as K
from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.s5_province_alias import normalize_address_province
from src.evaluation.t2_lookup import T2Table

C1 = importlib.import_module("scripts.118_run_t2_c1_vcb")
S24 = importlib.import_module("scripts.110_run_t2_a24_final_reserve")
BASE = REPO / "data/interim/sprint05/s3"
OUT = BASE / "prepared_v1"
STREETS = REPO / "data/interim/osm/s3_streets_s5_v1"
EXPECTED = "b9a8cb7fc2848f16d5aa93fd1b2932b216e6373a12eea629aafc5152d510ae7a"


def read_rows(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(columns) <= set(reader.fieldnames or []):
            raise ValueError(f"missing required columns: {path}")
        return list(reader)


def overlap_flags(new_text, old_text, new_site, old_site, used):
    """Compare each side separately, by normalized full text or resolved site key."""
    def hit(text, site, side):
        key = normalize_for_overlap(normalize_address_province(text))
        return bool((key and key in used[side + '_texts']) or
                    (site is not None and site in used[side + '_sites']))
    return hit(new_text, new_site, 'new'), hit(old_text, old_site, 'old')


def filter_status(gold, old, new, candidates, reason, new_overlap, old_overlap):
    """C1 filter priority, extending overlap to both sides."""
    if gold.status != 'RESOLVED': return 'GOLD_' + gold.status
    if not K.same_site(old, new): return 'ADDRESS_CHANGED'
    if reason: return 'NO_NEW_WARD'
    if not any(c.key == gold.key for c in candidates): return 'NEW_WARD_INCONSISTENT'
    if len(candidates) < 2: return 'SINGLE_CANDIDATE'
    if new_overlap or old_overlap: return 'OVERLAP_USED_SET'
    return 'MAIN'


def old_site(table, text):
    gold, parsed = K.parse_old_gold(table, normalize_address_province(text))
    site = (gold.key, K.house_key(parsed.house), K.street_cmp_key(parsed.street)) if (
        gold.status == 'RESOLVED' and (parsed.house or parsed.street)) else None
    return gold, parsed, site


def new_site(table, text, tb=False):
    normalized = normalize_address_province(text)
    if tb:
        q = S24.X.parse_new(normalized)
        p = q
    else:
        q, p = K.new_query(normalized)
    candidates, reason, ward, province, code = S24.S104.match_new_a19(table, q)
    site = (code, K.house_key(p.house), K.street_cmp_key(p.street)) if (
        not reason and code and (p.house or p.street)) else None
    return q, p, candidates, reason, code, site


def load_used(table):
    paths = {'TB729': REPO / S24.TB729_CANDIDATES, 'A15': REPO / S24.A15_CANDIDATES,
             'A19': REPO / S24.A19_CANDIDATES, 'A24': REPO / S24.CANDIDATES,
             'C1': C1.BASE / 'candidates.csv'}
    used = {name: set() for name in ('new_texts', 'old_texts', 'new_sites', 'old_sites')}
    hashes = {}
    for name, path in paths.items():
        tb = name == 'TB729'
        new_col, old_col = ('new_address_part', 'old_address_part') if tb else ('new_text', 'old_text')
        rows = read_rows(path, (new_col, old_col))
        hashes[name] = C1.sha256(path)
        for row in rows:
            for side, col in (('new', new_col), ('old', old_col)):
                text = row[col].strip()
                if text:
                    used[side + '_texts'].add(normalize_for_overlap(normalize_address_province(text)))
            if row[new_col].strip():
                *_, site = new_site(table, row[new_col], tb=tb)
                if site is not None:
                    used['new_sites'].add(site)
            if row[old_col].strip():
                *_, site = old_site(table, row[old_col])
                if site is not None:
                    used['old_sites'].add(site)
    return used, hashes


def prepare():
    path = BASE / 'candidates.csv'
    if C1.sha256(path) != EXPECTED:
        raise ValueError('candidate SHA-256 mismatch')
    C1.require_new([OUT, STREETS])
    rows = read_rows(path, ('row_id', 'source', 'page', 'stt', 'unit_name', 'old_text', 'new_text', 'extraction_method', 'note'))
    if len(rows) != 565 or len({r['row_id'] for r in rows}) != len(rows):
        raise ValueError('unexpected row count or duplicate ID')
    table = T2Table.load(C1.GAZETTEER)
    used, hashes = load_used(table)
    parsed = []
    for row in rows:
        q, pn, cands, reason, code, ns = new_site(table, row['new_text'])
        gold, po, os = old_site(table, row['old_text'])
        new_overlap, old_overlap = overlap_flags(row['new_text'], row['old_text'], ns, os, used)
        status = filter_status(gold, po, pn, cands, reason, new_overlap, old_overlap)
        cluster = code or 'NO_CODE:' + row['row_id']
        key = (cluster, K.house_key(pn.house), K.street_cmp_key(pn.street),
               '' if pn.street else normalize_for_overlap(row['new_text']))
        kind = next((x for x in ('xã', 'phường', 'đặc khu', 'thị trấn') if po.ward.lower().startswith(x + ' ')), 'unknown')
        parsed.append(dict(row=row, q=q, pn=pn, po=po, gold=gold, status=status, cluster=cluster,
                           key=key, new_overlap=new_overlap, old_overlap=old_overlap, kind=kind, candidates=len(cands)))
    # C1 deduplicates across all rows in row_id order, before selecting MAIN.
    seen = set()
    for item in sorted(parsed, key=lambda x: x['row']['row_id']):
        item['duplicate'] = item['key'] in seen
        seen.add(item['key'])
    main = [x for x in parsed if x['status'] == 'MAIN' and not x['duplicate']]
    OUT.mkdir(parents=True, exist_ok=False)
    fields = ['row_id', 'source', 'page', 'stt', 'unit_name', 'old_text', 'new_text', 'extraction_method', 'note',
              'old_ward', 'old_district', 'old_province', 'old_house', 'old_street',
              'new_ward', 'new_province', 'new_house', 'new_street', 'gold_status', 'candidate_count',
              'cluster', 'overlap_new', 'overlap_old', 'filter_status', 'duplicate_site', 'main']
    target = OUT / 'candidates_parsed.csv'
    with target.open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        for x in parsed:
            po, pn = x['po'], x['pn']
            writer.writerow({**x['row'], 'old_ward': po.ward, 'old_district': po.district,
                'old_province': po.province, 'old_house': po.house, 'old_street': po.street,
                'new_ward': pn.ward, 'new_province': pn.province, 'new_house': pn.house, 'new_street': pn.street,
                'gold_status': x['gold'].status, 'candidate_count': x['candidates'], 'cluster': x['cluster'],
                'overlap_new': x['new_overlap'], 'overlap_old': x['old_overlap'], 'filter_status': x['status'],
                'duplicate_site': x['duplicate'], 'main': x in main})
    print('Building street geometry', flush=True)
    runner = S24.S95.ExternalRun.__new__(S24.S95.ExternalRun)
    runner.queries = [x['q'] for x in parsed]
    runner.step = lambda name, status, **kw: print(json.dumps({'step': name, 'status': status, **kw}), flush=True)
    S24.S95.STREETS_INTERIM = STREETS.relative_to(REPO)
    geometry = runner.build_streets()
    report = {'rows': len(rows), 'filter_status': dict(sorted(Counter(x['status'] for x in parsed).items())),
              'main_before_dedupe': sum(x['status'] == 'MAIN' for x in parsed),
              'duplicate_main': sum(x['status'] == 'MAIN' and x['duplicate'] for x in parsed),
              'main': len(main), 'main_clusters': len({x['cluster'] for x in main}),
              'overlap_all_raw': {'new': sum(x['new_overlap'] for x in parsed), 'old': sum(x['old_overlap'] for x in parsed),
                                  'both': sum(x['new_overlap'] and x['old_overlap'] for x in parsed)},
              'overlap_removed': {'new': sum(x['status'] == 'OVERLAP_USED_SET' and x['new_overlap'] for x in parsed),
                                  'old': sum(x['status'] == 'OVERLAP_USED_SET' and x['old_overlap'] for x in parsed),
                                  'both': sum(x['status'] == 'OVERLAP_USED_SET' and x['new_overlap'] and x['old_overlap'] for x in parsed)},
              'source_all': dict(Counter(x['row']['source'] for x in parsed)),
              'source_main': dict(Counter(x['row']['source'] for x in main)),
              'old_unit_type_main': dict(Counter(x['kind'] for x in main)),
              'new_unit_type_main': dict(Counter(next((k for k in ('xã', 'phường', 'đặc khu', 'thị trấn')
                  if x['pn'].ward.lower().startswith(k + ' ')), 'unknown') for x in main)),
              'street_main': dict(Counter('with_street' if x['pn'].street else 'without_street' for x in main)),
              'sample_rule': 'TARGET_MET' if len(main) >= 450 else 'UNDERPOWERED' if len(main) < 300 else 'BELOW_TARGET',
              'candidate_sha256': EXPECTED, 'used_input_sha256': hashes, 'gazetteer_source_sha256': table.source_hashes,
              'parsed_sha256': C1.sha256(target), 'geometry': geometry,
              'geometry_report_sha256': C1.sha256(STREETS / 'build_report.json'),
              'note': 'Provisional filters based on unverified source transcription; no systems run or scored.'}
    C1.write_json_new(OUT / 'label_free_counts.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


def s1b(v6, v7):
    if not v6['answered'] and not v6['set_size'] and v7['set_size'] >= 2:
        return dict(answered=0, answer_cid='', set_cids=[], set_size=0,
                    source='S1b_ABSTAIN', key=None, set_keys=[], kind='ABSTAIN')
    return v7


def answers():
    import pandas as pd
    from collections import defaultdict
    from src.evaluation.t2_lookup import street_key
    legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
    s1 = importlib.import_module('scripts.120_s1_resolution_layer')
    target = BASE / 'answers_v1'
    C1.require_new([target])
    recorded = json.loads((OUT / 'sha256.json').read_text(encoding='utf-8'))
    # The preparation script was checked before implementing this stage; it is expected to change.
    for name, digest in recorded.items():
        if name == 'scripts/121_run_t2_s3.py':
            if digest != 'b3d44f4f0f384ecaa3aa325d937ab01d8e2deb6cf8e6df51cb7b6884cf5d4e1c':
                raise ValueError('unexpected preparation code hash')
        elif C1.sha256(REPO / name) != digest:
            raise ValueError('prepared SHA mismatch: ' + name)
    if C1.sha256(BASE / 'candidates.csv') != EXPECTED:
        raise ValueError('candidate SHA mismatch')
    flags = pd.read_csv(OUT / 'candidates_parsed.csv', usecols=['row_id', 'main'], dtype=str,
                        encoding='utf-8-sig', keep_default_na=False)
    main_ids = set(flags.loc[flags['main'] == 'True', 'row_id'])
    if len(flags) != 565 or flags.row_id.nunique() != 565 or len(main_ids) != 468:
        raise ValueError('prepared universe mismatch')
    frozen = json.loads(C1.A24_MANIFEST.read_text(encoding='utf-8'))['dev_frozen']
    cfg = frozen['systems']['PRIMARY']
    if cfg['tau'] != .15:
        raise ValueError('frozen tau mismatch')
    build = s1.load_json(s1.V7 / 'build_report.json')
    s1.verify({**s1.build_inputs(build), **build['output_sha256']})
    repro = s1.load_json(s1.RUN / 'reproduction.json')
    if repro['stage'] != 'MATCH_NO_GOLD' or any(v['mismatches'] for v in repro['results'].values()):
        raise ValueError('development v6 reproduction gate failed')
    street_lengths = S24.G.street_lengths
    geometry_calls = 0
    def progress_street_lengths(*args, **kwargs):
        nonlocal geometry_calls
        result = street_lengths(*args, **kwargs)
        geometry_calls += 1
        if geometry_calls % 25 == 0:
            print(f'PROGRESS street geometry calls={geometry_calls}', flush=True)
        return result
    S24.G.street_lengths = progress_street_lengths
    original_reader, original_streets = C1.read_inference_rows, C1.C1_STREETS
    def projected(path):
        return [dict(row_id=r['row_id'], new_text=normalize_address_province(r['new_text']))
                for r in original_reader(path)]
    try:
        C1.read_inference_rows = projected
        C1.C1_STREETS = STREETS.relative_to(REPO)
        print('STAGE C1 inference v6/v4', flush=True)
        runner, prior, streets, _ = C1.recompute_answers(BASE, frozen)
    finally:
        C1.read_inference_rows, C1.C1_STREETS = original_reader, original_streets
    rows = []
    for i, record in enumerate(runner.tb):
        q = runner.queries[i]
        rows.append(dict(dataset='s3', row_id=record['row_id'], cluster=runner.clusters[i],
            code=runner.codes[i], kind=q.kind, house=q.house, street=q.street, province=q.province,
            cands=runner.cands[i][0], lookup_reason=runner.cands[i][1], scored=record['row_id'] in main_ids,
            L=runner.poly_variants['v6']['layers'][S24.MAIN_LEAK][i], b1=runner.b1[i], head=runner.parsed_new[i].head))
    data = dict(rows=rows, lines=dict(runner.lines), buffers=tuple(S24.G.buffers()))
    coords = {r['element_id']: (float(r['lon']), float(r['lat']))
              for r in S24.GS.read_rows(REPO / S24.GS.P1_INTERIM / 'element_points.csv')
              if r['source'] == 'snapshot' and r['lon']}
    names = {street_key(q.street) for q in runner.queries if q.street} - {''}
    pts, _ = S24.C.filter_snapshot_points(runner.ax.base.snapshot, coords, names, set(),
                                         runner.leak_texts, runner.leak_pairs)
    points = defaultdict(list)
    for point in pts:
        points[point.street].append(point)
    places = legacy.load(REPO / S24.PLACES_PKL)
    outcomes = {}
    for version, folder in (('v6', s1.V6), ('v7', s1.V7)):
        print('STAGE rebuild geometry ' + version, flush=True)
        catalog = s1.geometry_catalog(legacy, folder, runner.ax.base.table)
        geometry = s1.rebuild_geometry(legacy, data, catalog, runner.ax.base.table)
        print('STAGE rebuild row layers ' + version, flush=True)
        rebuilt = s1.rebuild_row_layers(legacy, data, geometry, points)
        outcomes[version] = legacy.BUILDER.resolve_dump_without_gold(rebuilt, cfg, places)
        print('STAGE resolved ' + version, flush=True)
    def compact(o):
        out = {k: o[k] for k in ('answered', 'answer_cid', 'set_cids', 'set_size', 'source', 'key', 'set_keys')}
        out['kind'] = 'SINGLE' if out['answered'] else 'SET' if out['set_size'] else 'ABSTAIN'
        return out
    result = []
    differences = []
    for i, row in enumerate(rows):
        v6, v7 = compact(outcomes['v6'][i]), compact(outcomes['v7'][i])
        if legacy.A2.a4_outcome(v6) != legacy.A2.a4_outcome(prior[i]['systems']['PRIMARY']):
            differences.append(row['row_id'])
        result.append(dict(row_id=row['row_id'], main=row['scored'], systems={
            'PRIMARY+S1': v6, 'PRIMARY-v3': s1b(v6, v7),
            'DEFAULT-MAIN': prior[i]['systems']['DEFAULT-MAIN'], 'REF-A18': prior[i]['systems']['REF-A18']}))
    if differences:
        raise ValueError('S3 v6 reproduction differs: ' + str(len(differences)))
    def counts(group):
        out = {}
        for name in ('PRIMARY+S1', 'PRIMARY-v3', 'DEFAULT-MAIN', 'REF-A18'):
            vals = [r['systems'][name] for r in group]
            out[name] = dict(single=sum(x['answered'] for x in vals),
                single_by_source=dict(sorted(Counter(x['source'] for x in vals if x['answered']).items())),
                set_ge2=sum(x['set_size'] >= 2 for x in vals), set1=sum(x['set_size'] == 1 for x in vals),
                abstain=sum(not x['answered'] and not x['set_size'] for x in vals))
        return out
    count = {'all': counts(result), 'main': counts([r for r in result if r['main']])}
    dependencies = [BASE / 'candidates.csv', OUT / 'sha256.json', OUT / 'candidates_parsed.csv',
        STREETS / 'streets.csv', STREETS / 'build_report.json', C1.A24_MANIFEST,
        REPO / S24.PLACES_PKL, REPO / S24.GS.P1_INTERIM / 'element_points.csv',
        REPO / S24.RR.OSM_OLD_SNAPSHOT, s1.V6 / 'old_wards.csv', s1.V6 / 'build_report.json', s1.V7 / 'old_wards.csv',
        s1.V7 / 'build_report.json', s1.RUN / 'reproduction.json',
        REPO / S24.GS.P1_INTERIM / 'ward_relations.csv', REPO / S24.GS.P1_RUN / 'tables/polygon_quality_units.csv']
    dependencies += sorted(C1.GAZETTEER.glob('*.csv'))
    sources = {Path(m.__file__).resolve() for m in sys.modules.values() if getattr(m, '__file__', None)
               and Path(m.__file__).resolve().is_relative_to(REPO) and Path(m.__file__).suffix == '.py'}
    sources.add(Path(__file__).resolve())
    target.mkdir(parents=True, exist_ok=False)
    output = target / 'frozen_outcomes_without_gold.json'
    C1.write_json_new(output, dict(stage='ANSWERS_FROZEN_NO_GOLD', rows=result))
    C1.write_json_new(target / 'counts.json', count)
    manifest = dict(stage='ANSWERS_FROZEN_NO_GOLD', rows=len(result), main_rows=len(main_ids),
        dev_frozen=frozen, v6_reproduction_differences=0, development_reproduction=repro,
        input_sha256=s1.hash_paths(dependencies), code_sha256=s1.hash_paths(sorted(sources)),
        v7_build_input_sha256=s1.build_inputs(build), v7_build_output_sha256=build['output_sha256'],
        output_sha256={'frozen_outcomes_without_gold.json': C1.sha256(output), 'counts.json': C1.sha256(target / 'counts.json')})
    C1.write_json_new(target / 'manifest.json', manifest)
    C1.write_json_new(target / 'sha256.json', {p.name: C1.sha256(p) for p in (output, target / 'counts.json', target / 'manifest.json')})
    print(json.dumps(dict(counts=count, sha256=C1.sha256(output)), ensure_ascii=False), flush=True)


SCORE_OUT = REPO / 'data/processed/evaluation/sprint05/t2_s3_bank_external_20261121_v1'
CHECK = REPO / 'data/interim/annotation/sprint05/s3_s5_v1/gold_check_v1'
SCORE_HASHES = {
    'data/interim/sprint05/s3/candidates.csv': EXPECTED,
    'data/interim/sprint05/s3/prepared_v1/candidates_parsed.csv': '5682da4f3aa1bfc8d7fb73a0a44371b84837e76b19d80c8535345846b5497a24',
    'data/interim/sprint05/s3/prepared_v1/label_free_counts.json': '46ee166cabe5e5cfbb40385a6fffac44c151b3c66f9d11b6e64d33d597848ae2',
    'data/interim/sprint05/s3/prepared_v1/sha256.json': 'ae6b49cb874cf391fb32e5b6926fd176c33a08bd6ab13c6f37a6746ecfec4ced',
    'data/interim/sprint05/s3/answers_v1/frozen_outcomes_without_gold.json': '683fad623b0a26fac044f3f0dd15b67469730185e0d8de9356a5622be20bf47f',
    'data/interim/sprint05/s3/answers_v1/counts.json': '1ce70e9cd11a6d4726b40c52c06165b83d603ba65042d485bc38224e0888396a',
    'data/interim/sprint05/s3/answers_v1/manifest.json': 'bb8c5a34ebe8ea743bf8dc6fa00c40a05ccc1af1cbcd94a18b320ce3bfe73340',
    'data/interim/sprint05/s3/answers_v1/sha256.json': '54eb058c8ceae4ba13a09c96751b72bd018de46f102b7952005730c87c65f1a6',
    'data/interim/osm/s3_streets_s5_v1/streets.csv': 'd3ff3715abc5cac23530aeebaed25bab25b294a0f73af89e1f479d3ecd055752',
    'data/interim/osm/s3_streets_s5_v1/build_report.json': 'd2fb54c81720e43570087884697c51009484096a119baec8ba6be47e715ab276',
    'data/interim/annotation/sprint05/s3_s5_v1/gold_check_v1/check_rows.csv': 'a1caf8631e4117a662fd69ef4b5da79534fae6d5a8bffd24e7057ba8392e72f8',
    'data/interim/annotation/sprint05/s3_s5_v1/gold_check_v1/manifest.json': 'd0b248aef9a79cdd20ad13e53b198078716392e18a92a127d3c13b901ad50be5',
    'data/interim/annotation/sprint05/s3_s5_v1/gold_check_v1/s3_gold_check_result.csv': 'd5b29bcf3eb553e165cb53566fe535218e65d0c78b3f2e854d682ecca8bb6011',
}


def verify_score_hashes(root, hashes):
    for name, digest in hashes.items():
        if C1.sha256(root / name) != digest:
            raise ValueError('SHA-256 mismatch before gold: ' + name)
    return dict(hashes)


def score():
    """One-time evaluation of the frozen outputs; all integrity gates precede gold access."""
    import numpy as np
    from types import SimpleNamespace
    from src.evaluation import stats, t2_extra_metrics as extra
    from src.evaluation.t2_transfer_posthoc import accepted_accuracy
    C1.require_new([SCORE_OUT, BASE / 'scored_rows_v1.json'])
    hashes = verify_score_hashes(REPO, SCORE_HASHES)
    table = T2Table.load(C1.GAZETTEER)
    preparation = json.loads((OUT / 'label_free_counts.json').read_text(encoding='utf-8'))
    if table.source_hashes != preparation['gazetteer_source_sha256']:
        raise ValueError('gazetteer SHA mismatch')
    answers = json.loads((BASE / 'answers_v1/frozen_outcomes_without_gold.json').read_text(encoding='utf-8'))['rows']
    rows = read_rows(OUT / 'candidates_parsed.csv', ('row_id', 'main', 'old_text', 'cluster'))
    listed = read_rows(CHECK / 'check_rows.csv', ('row_id',))
    checks = read_rows(CHECK / 's3_gold_check_result.csv', ('row_id', 'verdict', 'corrected_text'))
    if len(checks) != 337 or len({r['row_id'] for r in checks}) != 337 or {r['row_id'] for r in checks} != {r['row_id'] for r in listed} or any(r['verdict'] != 'DUNG' or r['corrected_text'] for r in checks):
        raise ValueError('gold check does not match approved result')
    if len(rows) != 565 or len(answers) != 565 or [r['row_id'] for r in rows] != [r['row_id'] for r in answers]:
        raise ValueError('frozen universe mismatch')
    main = [(r, a) for r, a in zip(rows, answers) if r['main'] == 'True']
    if len(main) != 468 or any(not a['main'] for _, a in main):
        raise ValueError('main universe mismatch')
    required = {r['row_id'] for r, a in main if any(a['systems'][n]['answered'] or a['systems'][n]['set_size'] for n in ('PRIMARY+S1', 'PRIMARY-v3'))}
    if not required <= {r['row_id'] for r in checks}:
        raise ValueError('gold check omits an informative result')
    names = ('PRIMARY-v3', 'PRIMARY+S1', 'DEFAULT-MAIN', 'REF-A18')
    records, extras = {n: [] for n in names}, {n: [] for n in names}
    for r, answer in main:
        gold, _, _ = old_site(table, r['old_text'])
        _, _, candidates, reason, code, _ = new_site(table, r['new_text'])
        if gold.status != 'RESOLVED' or reason or code != r['cluster'] or not any(c.key == gold.key for c in candidates):
            raise ValueError('prepared gold/candidates mismatch')
        candidate_keys = {tuple(c.key) for c in candidates}
        gold_key = tuple(gold.key)
        def key(v): return tuple(v) if v is not None else None
        default = answer['systems']['DEFAULT-MAIN']
        default_correct = bool(default['answered'] and key(default['key']) == gold_key)
        for name in names:
            o = answer['systems'][name]
            ans = bool(o['answered'])
            keys = {key(o['key'])} if ans else {key(k) for k in o['set_keys']}
            size = 0 if ans else len(keys)
            if size != (0 if ans else o['set_size']): raise ValueError('set size mismatch')
            hit = bool(size and gold_key in keys)
            correct = bool(ans and gold_key in keys)
            if name == 'PRIMARY+S1' and size == 1:
                ans, correct, size, hit = True, hit, 0, False
            def unit(text):
                return next((k for k in ('xã', 'phường', 'đặc khu', 'thị trấn') if text.lower().startswith(k + ' ')), 'unknown')
            rec = dict(row_id=r['row_id'], cluster=r['cluster'], answered=int(ans), correct=int(correct),
                silent=int(ans and not correct), set_size=size, set_hit=int(hit), set_cids=o['set_cids'],
                source=o['source'], bank=r['source'], old_unit=unit(r['old_ward']), new_unit=unit(r['new_ward']),
                street='with_street' if r['new_street'] else 'without_street')
            records[name].append(rec)
            extras[name].append(dict(cands=candidate_keys, answer=keys, gold={gold_key}, answered=int(ans),
                correct=int(correct), set_size=size, default_correct=default_correct))
    def accepted_ci(recs):
        if not recs or not any(r['answered'] for r in recs): return {}
        units = np.array([[r['correct'], r['answered']] for r in recs], dtype=float)
        result = stats.cluster_bootstrap_ci(accepted_accuracy, units, [r['cluster'] for r in recs], 10000, seed=20261014)
        return {'accepted_accuracy_ci_low': result.get('ci_low'), 'accepted_accuracy_ci_high': result.get('ci_high'),
                'clusters_with_answers': len({r['cluster'] for r in recs if r['answered']})}
    runner = SimpleNamespace(ax=SimpleNamespace(base=SimpleNamespace(accepted_ci=accepted_ci)))
    subsets, ambiguity, added, b0_strata = [], [], [], []
    for name in names:
        recs = records[name]
        groups = {'main': recs}
        for field in ('bank', 'old_unit', 'new_unit', 'street'):
            for value in sorted({r[field] for r in recs}):
                groups[field + ':' + value] = [r for r in recs if r[field] == value]
        for label, group in groups.items():
            subsets.append(C1.summarize_score(S24, runner, group, name, label))
            indices = [i for i, r in enumerate(recs) if r in group]
            ex = [extras[name][i] for i in indices]
            b0_strata.append(dict(system=name, subset=label, **extra.summarize_ambiguity(ex),
                                  **extra.value_added_vs_default(ex)))
        ambiguity.append(dict(system=name, **extra.summarize_ambiguity(extras[name])))
        added.append(dict(system=name, **extra.value_added_vs_default(extras[name])))
    main_metrics = [r for r in subsets if r['subset'] == 'main']
    comparison = C1.compare_score(S24, records['PRIMARY-v3'], records['PRIMARY+S1'], 'PRIMARY+S1')
    criteria = C1.score_criteria(main_metrics[0], comparison)
    if all(a['systems']['PRIMARY-v3'] == a['systems']['PRIMARY+S1'] for _, a in main):
        next(c for c in criteria if c['criterion'] == 'C4')['verdict'] = 'NOT_APPLICABLE'
    metrics = dict(criteria=criteria, systems=main_metrics, comparison=comparison, ambiguity=ambiguity, value_added=added,
                   filters=preparation['filter_status'], main_before_dedupe=preparation['main_before_dedupe'],
                   duplicate_main=preparation['duplicate_main'])
    manifest = dict(stage='completed', package='S3 one-time external evaluation', input_sha256=hashes,
        source_sha256={'scripts/121_run_t2_s3.py': C1.sha256(Path(__file__)), 'tests/test_t2_s3.py': C1.sha256(REPO / 'tests/test_t2_s3.py')},
        parameters=dict(cluster='new_ward_code', bootstrap_resamples=10000, seed=20261014,
            sign_flip_resamples=100000, C2='sets >=2 in both numerator and denominator'),
        gold_check=dict(rows=337, DUNG=337, method='owner preliminary review; coordinator filled DUNG; no per-row ticking'),
        scored_rows=len(main), systems=list(names))
    C1.write_json_new(BASE / 'scored_rows_v1.json', records)
    SCORE_OUT.mkdir(parents=True, exist_ok=False)
    tables = dict(s3_systems=main_metrics, s3_criteria=criteria, s3_comparison=[comparison], s3_subsets=subsets,
                  s3_ambiguity=ambiguity, s3_value_added=added, s3_b0_strata=b0_strata)
    for name, values in tables.items():
        S24.RR.write_csv(SCORE_OUT / 'tables' / (name + '.csv'), values,
                         list(dict.fromkeys(k for row in values for k in row)))
    C1.write_json_new(SCORE_OUT / 'metrics.json', metrics)
    manifest['output_sha256'] = {p.relative_to(SCORE_OUT).as_posix(): C1.sha256(p) for p in sorted(SCORE_OUT.rglob('*')) if p.is_file()}
    C1.write_json_new(SCORE_OUT / 'run_manifest.json', manifest)
    print(json.dumps(metrics, ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare', action='store_true')
    group.add_argument('--answers', action='store_true')
    group.add_argument('--goldcheck', action='store_true')
    group.add_argument('--score', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
    elif args.answers:
        answers()
    elif args.score:
        score()
    else:
        import os, subprocess
        helper = BASE / 'goldcheck_s3.py'
        if os.name == 'nt':
            subprocess.run([sys.executable, '-I', str(helper)], check=True)
        else:
            win_helper = subprocess.check_output(['wslpath', '-w', str(helper)], text=True).strip()
            subprocess.run(['python.exe', '-I', win_helper], check=True)


if __name__ == '__main__':
    main()
