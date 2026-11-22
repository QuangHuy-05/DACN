"""B1: build the internal v8 polygon catalog and run the label-free gate."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import importlib
import json
from pathlib import Path
import pickle
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import shapely
from shapely.geometry import shape
from src.data.osm_boundaries import area_km2
from src.evaluation.s5_crosswalk import area_fraction, clip_flags, clip_geometry, remainder, valid_projected
from src.evaluation.t2_lookup import T2Table

BASE = ROOT / 'data/interim/sprint05/b1'
V6 = ROOT / 'data/interim/osm/geo_reverse_s4_v6_x6b/old_wards.csv'
V8 = BASE / 'v8'
GEO = ROOT / 'data/raw/sprint05_b1_new_wards/repo_sparse/json/geojson'
GAZ = ROOT / 'data/processed/gazetteer/s3_v2'


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def read_rows(path, required):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not set(required) <= set(reader.fieldnames or []):
            raise ValueError('Missing columns: ' + str(path))
        return list(reader)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def graph(table):
    targets, members = defaultdict(set), defaultdict(set)
    for e in table.edges:
        if not e.new_ward_code or len(e.new_ward_code) != 5:
            raise ValueError('Invalid official code')
        targets[e.old_key].add(e.new_ward_code)
        members[e.new_ward_code].add(e.old_key)
    return targets, members


def build():
    if V8.exists():
        raise FileExistsError(V8)
    table = T2Table.load(GAZ)
    targets, members = graph(table)
    import pandas as pd
    reference = ROOT / 'data/reference/administrative_units/vietnam-sap-nhap-phuong-xa.csv'
    frame = pd.read_csv(reference, dtype=str, encoding='utf-8-sig', keep_default_na=False,
                        usecols=['Mã phường/xã mới'])
    official_codes = set(frame['Mã phường/xã mới'].str.strip()) - {''}
    files = sorted(GEO.glob('*/wards/*.geojson'))
    if not files:
        raise ValueError('No ward GeoJSON files')
    geometries, hashes = {}, {}
    for p in files:
        doc = json.loads(p.read_text(encoding='utf-8'))
        features = doc.get('features', [])
        if len(features) != 1:
            raise ValueError('Expected exactly one feature: ' + str(p))
        feature = features[0]
        code = feature.get('id')
        if not isinstance(code, str) or len(code) != 5 or not code.isdigit() or code in geometries:
            raise ValueError('Invalid or duplicate feature code: ' + str(p))
        geom = shape(feature['geometry'])
        if geom.is_empty or not geom.is_valid or geom.geom_type not in ('Polygon', 'MultiPolygon'):
            raise ValueError('Invalid new polygon: ' + str(p))
        geometries[code] = geom
        hashes[p.relative_to(ROOT).as_posix()] = sha(p)
    rows = read_rows(V6, ('key', 'resolution', 'status', 'basis', 'wkb_hex'))
    current = {tuple(r['key'].split('|')): r for r in rows if r['resolution'] == 'RESOLVED'
               and r['status'] == 'BUILT_VALID' and r['wkb_hex']}
    if len(current) != sum(r['resolution'] == 'RESOLVED' and r['status'] == 'BUILT_VALID' and bool(r['wkb_hex']) for r in rows):
        raise ValueError('Duplicate v6 keys')
    updated, audit = {}, {}
    missing_codes = set(members) - set(geometries)
    for key, r in current.items():
        codes = targets.get(key, set())
        # Partial coverage cannot safely define the union for a split ward.
        if not codes or codes & missing_codes:
            continue
        old = shapely.from_wkb(bytes.fromhex(r['wkb_hex']))
        clipped = clip_geometry(old, [geometries[c] for c in sorted(codes)])
        fraction = area_fraction(clipped, old)
        changed, removed = clip_flags(fraction, r['basis'])
        if removed:
            updated[key] = None
        else:
            updated[key] = None if clipped.is_empty else clipped
        audit[key] = dict(key='|'.join(key), clipped_gt_1pct=changed, removed=removed, filled=False,
                          fraction=fraction, fill_status='')
    # Evaluate all deficits against the same post-clip state, not sequentially filled outputs.
    post = {k: (updated[k] if k in updated else shapely.from_wkb(bytes.fromhex(r['wkb_hex'])))
            for k, r in current.items()}
    additions, unfilled = {}, set()
    fill_counts = Counter()
    for code, keys in sorted(members.items()):
        if code not in geometries:
            fill_counts['new_polygon_missing'] += 1
            unfilled.update(k for k in keys if post.get(k) is None)
            continue
        absent = [k for k in keys if post.get(k) is None]
        if len(absent) != 1:
            fill_counts['zero_missing' if not absent else 'multiple_missing'] += 1
            unfilled.update(absent)
            continue
        key = absent[0]
        if len(targets[key]) != 1:
            fill_counts['split_excluded'] += 1
            unfilled.add(key)
            continue
        value = remainder(geometries[code], [post[k] for k in keys if k != key])
        if value is None or not value.is_valid or value.geom_type not in ('Polygon', 'MultiPolygon'):
            fill_counts['residual_too_small_or_invalid'] += 1
            unfilled.add(key)
            continue
        additions[key] = value
        item = audit.setdefault(key, dict(key='|'.join(key), clipped_gt_1pct=False, removed=False, filled=False, fraction='', fill_status=''))
        item['filled'] = True
        item['fill_status'] = 'FILLED'
        fill_counts['filled'] += 1
    out = []
    for row in rows:
        key = tuple(row['key'].split('|'))
        if key in updated and row['resolution'] == 'RESOLVED':
            row = dict(row, resolution='SUPERSEDED_S5_B1')
        out.append(row)
    for key in sorted(set(updated) | set(additions)):
        geom = additions.get(key, updated.get(key))
        if geom is None or geom.is_empty:
            continue
        prior = current.get(key, {})
        out.append(dict(relation_id='S5B1:' + str(len(out)), name=prior.get('name', key[2]),
                        timestamp='GADM 4.1 + S5 B1 crosswalk', status='BUILT_VALID', detail='',
                        resolution='RESOLVED', basis='S5_B1_FILL' if key in additions else prior['basis'],
                        cause=prior.get('cause', ''), key='|'.join(key), area_km2=area_km2(geom), wkb_hex=geom.wkb_hex))
    V8.mkdir(parents=True)
    for path, records, fields in ((V8 / 'old_wards.csv', out, list(rows[0])),
                                   (V8 / 'build_audit.csv', list(audit.values()), ['key', 'clipped_gt_1pct', 'removed', 'filled', 'fraction', 'fill_status'])):
        with path.open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(records)
    codes = set(members)
    report = dict(stage='V8_BUILT_NO_LABELS', new_feature_codes=len(geometries), official_codes=len(official_codes), graph_codes=len(codes),
                  matched_codes=len(official_codes & set(geometries)), official_codes_unmatched=len(official_codes - set(geometries)),
                  graph_codes_unmatched=len(missing_codes), feature_codes_unmatched=len(set(geometries) - official_codes), clipped_gt_1pct=sum(a['clipped_gt_1pct'] for a in audit.values()),
                  removed_lt_half=sum(a['removed'] for a in audit.values()), filled=len(additions), unfilled_old_keys=len(unfilled - set(additions)), fill_outcomes=dict(fill_counts),
                  resolved_v6=len(current), resolved_v8=sum(r['resolution'] == 'RESOLVED' and r['status'] == 'BUILT_VALID' and bool(r['wkb_hex']) for r in out),
                  missing_code_policy='retain old geometry when any mapped target is missing',
                  source_commit='8b78ba5118715e1fa81769286724db79346abf52', geojson_sha256=hashes,
                  input_sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in [V6, reference, ROOT / 'docs/sprints/sprint_05/16_b1_declaration.md', ROOT / 'data/raw/sprint05_b1_new_wards/download_log.csv', *sorted(GAZ.glob('*.csv')), GAZ / 'manifest.json']},
                  output_sha256={p.name: sha(p) for p in [V8 / 'old_wards.csv', V8 / 'build_audit.csv']})
    write_json(V8 / 'build_report.json', report)
    write_json(V8 / 'sha256.json', {p.name: sha(p) for p in [V8 / 'old_wards.csv', V8 / 'build_audit.csv', V8 / 'build_report.json']})
    print(json.dumps({k: v for k, v in report.items() if k not in ('geojson_sha256', 'input_sha256')}, ensure_ascii=False), flush=True)


def gate():
    target = BASE / 'gate.json'
    if target.exists():
        raise FileExistsError(target)
    receipt = json.loads((V8 / 'sha256.json').read_text(encoding='utf-8'))
    for name, digest in receipt.items():
        if sha(V8 / name) != digest:
            raise ValueError('V8 hash mismatch: ' + name)
    audit = read_rows(V8 / 'build_audit.csv', ('key', 'clipped_gt_1pct', 'removed', 'filled'))
    changed = {tuple(r['key'].split('|')) for r in audit if any(r[x] == 'True' for x in ('clipped_gt_1pct', 'removed', 'filled'))}
    table = T2Table.load(GAZ)
    _, members = graph(table)
    legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
    counts, input_hashes = {}, {}
    for ds in legacy.DATASETS:
        path = legacy.dump_path(ds)
        input_hashes[path.relative_to(ROOT).as_posix()] = sha(path)
        with path.open('rb') as f:
            data = legacy.project(pickle.load(f))
        selected = [r for r in data['rows'] if r['scored']]
        for r in selected:
            if {c.key for c in r['cands']} != members.get(r['code'], set()):
                raise ValueError('Candidate graph mismatch: ' + ds)
        counts[ds] = dict(rows=len(selected), affected=sum(bool(members.get(r['code'], set()) & changed) for r in selected))
    import pandas as pd
    path = ROOT / 'data/interim/sprint05/s3/prepared_v1/candidates_parsed.csv'
    input_hashes[path.relative_to(ROOT).as_posix()] = sha(path)
    frame = pd.read_csv(path, usecols=['row_id', 'main', 'cluster'], dtype=str, encoding='utf-8-sig', keep_default_na=False)
    selected = frame[frame['main'] == 'True']
    if len(frame) != 565 or len(selected) != 468 or frame['row_id'].nunique() != 565:
        raise ValueError('S3 universe mismatch')
    counts['s3'] = dict(rows=len(selected), affected=sum(bool(members.get(c, set()) & changed) for c in selected['cluster']))
    total = sum(x['affected'] for x in counts.values())
    result = dict(stage='GATE_NO_LABELS', status='PASS' if total >= 30 else 'FAIL', threshold=30,
                  affected=total, rows=sum(x['rows'] for x in counts.values()), by_source=counts,
                  changed_keys=len(changed), input_sha256=input_hashes, v8_sha256=receipt,
                  labels_used=False, answers_run=False, scoring_run=False)
    write_json(target, result)
    print(json.dumps(result, ensure_ascii=False), flush=True)


FROZEN_S1_SHA = '8ff7a85903bc6fe9b416a99b27f5927ca74e071a6830a4f4b93de0c2a1088893'
FROZEN_S3_SHA = '683fad623b0a26fac044f3f0dd15b67469730185e0d8de9356a5622be20bf47f'
ANSWER_DIR = BASE / 'answers_v1'


def verify_inputs():
    s1 = importlib.import_module('scripts.120_s1_resolution_layer')
    s3_runner = importlib.import_module('scripts.121_run_t2_s3')
    if sha(s1.RUN / 'answers_without_gold.json') != FROZEN_S1_SHA:
        raise ValueError('S1 frozen answers SHA mismatch')
    s3 = ROOT / 'data/interim/sprint05/s3/answers_v1'
    if sha(s3 / 'frozen_outcomes_without_gold.json') != FROZEN_S3_SHA:
        raise ValueError('S3 frozen answers SHA mismatch')
    for name, digest in json.loads((s3 / 'sha256.json').read_text(encoding='utf-8')).items():
        if sha(s3 / name) != digest:
            raise ValueError('S3 frozen receipt mismatch: ' + name)
    for name, digest in json.loads((V8 / 'sha256.json').read_text(encoding='utf-8')).items():
        if sha(V8 / name) != digest:
            raise ValueError('V8 SHA mismatch: ' + name)
    if sha(V8 / 'old_wards.csv') != '09f11f1327926f9bcda629b69d677534ff2459a17e3fa1020d9c4e54dac43d9f':
        raise ValueError('Unexpected v8')
    if json.loads((BASE / 'gate.json').read_text(encoding='utf-8'))['status'] != 'PASS':
        raise ValueError('Gate failed')
    manifest = s1.load_json(s1.RUN / 'answers_manifest.json')
    s1.verify({**manifest['input_sha256'], **manifest['code_sha256'], **manifest['build_input_sha256']})
    if sha(s1.RUN / 'reproduction.json') != manifest['reproduction_sha256']:
        raise ValueError('S1 reproduction SHA mismatch')
    s3_runner.verify_score_hashes(ROOT, s3_runner.SCORE_HASHES)
    gate = json.loads((BASE / 'gate.json').read_text(encoding='utf-8'))
    s1.verify(gate['input_sha256'])


def answers(dataset, version):
    from src.evaluation.s5_geom_cache import GeometryCache
    from src.evaluation.t2_lookup import street_key
    s1 = importlib.import_module('scripts.120_s1_resolution_layer')
    legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
    s3 = importlib.import_module('scripts.121_run_t2_s3')
    verify_inputs()
    datasets = (*legacy.DATASETS, 's3')
    if version == 'v8':
        for ds in datasets:
            receipt = ANSWER_DIR / (ds + '_v6.json')
            if not receipt.is_file():
                raise ValueError('All six v6 reproductions must pass before v8')
            x = s1.load_json(receipt)
            if x['mismatches'] != 0 or sha(receipt) != (receipt.with_suffix('.sha256')).read_text(encoding='ascii').strip():
                raise ValueError('Reproduction receipt mismatch: ' + ds)
    target = ANSWER_DIR / (dataset + '_' + version + '.json')
    if target.exists():
        raise FileExistsError(target)
    frozen = s1.load_json(s1.RUN / 'answers_without_gold.json')
    cfg = s1.load_json(legacy.C1.A24_MANIFEST)['dev_frozen']['systems']['PRIMARY']
    if cfg != frozen['config'] or cfg['tau'] != .15:
        raise ValueError('Config mismatch')
    table = T2Table.load(GAZ)
    places = legacy.load(ROOT / legacy.S24.PLACES_PKL)
    cache = GeometryCache()
    old = legacy.S24.G.street_lengths
    from src.data import osm_boundaries
    old_projection = osm_boundaries.project_geometry
    if version == 'v8':
        osm_boundaries.project_geometry = lambda geometry: valid_projected(old_projection(geometry))
    calls = 0
    def progress_lengths(*args, **kwargs):
        nonlocal calls
        result = cache.street_lengths(*args, **kwargs)
        calls += 1
        if calls % 25 == 0:
            print(json.dumps(dict(stage='street_geometry', dataset=dataset, version=version, calls=calls)), flush=True)
        return result
    legacy.S24.G.street_lengths = progress_lengths
    try:
        if dataset != 's3':
            data = legacy.project(legacy.load(legacy.dump_path(dataset)))
            names = {street_key(r['street']) for r in data['rows'] if r['street']} - {''}
            _, _, points = legacy.inference_context(dataset, data, [], names)
            expected = {r['row_id']: r['v6'] for r in frozen['rows'] if r['dataset'] == dataset}
        else:
            import pandas as pd
            from src.evaluation.s5_province_alias import normalize_address_province
            flags = pd.read_csv(s3.OUT / 'candidates_parsed.csv', usecols=['row_id', 'main'], dtype=str, encoding='utf-8-sig', keep_default_na=False)
            ids = set(flags.loc[flags['main'] == 'True', 'row_id'])
            if len(flags) != 565 or len(ids) != 468:
                raise ValueError('S3 universe mismatch')
            reader, streets = s3.C1.read_inference_rows, s3.C1.C1_STREETS
            def projected(path):
                return [dict(row_id=r['row_id'], new_text=normalize_address_province(r['new_text'])) for r in reader(path)]
            try:
                s3.C1.read_inference_rows, s3.C1.C1_STREETS = projected, s3.STREETS.relative_to(ROOT)
                runner, _, _, _ = s3.C1.recompute_answers(s3.BASE, s1.load_json(legacy.C1.A24_MANIFEST)['dev_frozen'])
            finally:
                s3.C1.read_inference_rows, s3.C1.C1_STREETS = reader, streets
            rows = []
            for i, record in enumerate(runner.tb):
                q = runner.queries[i]
                rows.append(dict(dataset='s3', row_id=record['row_id'], cluster=runner.clusters[i], code=runner.codes[i], kind=q.kind, house=q.house, street=q.street, province=q.province, cands=runner.cands[i][0], lookup_reason=runner.cands[i][1], scored=record['row_id'] in ids, L=runner.poly_variants['v6']['layers'][s3.S24.MAIN_LEAK][i], b1=runner.b1[i], head=runner.parsed_new[i].head))
            data = dict(rows=rows, lines=dict(runner.lines), buffers=tuple(s3.S24.G.buffers()))
            coords = {r['element_id']: (float(r['lon']), float(r['lat'])) for r in s3.S24.GS.read_rows(ROOT / s3.S24.GS.P1_INTERIM / 'element_points.csv') if r['source'] == 'snapshot' and r['lon']}
            names = {street_key(q.street) for q in runner.queries if q.street} - {''}
            pts, _ = s3.S24.C.filter_snapshot_points(runner.ax.base.snapshot, coords, names, set(), runner.leak_texts, runner.leak_pairs)
            points = defaultdict(list)
            for point in pts:
                points[point.street].append(point)
            expected = {r['row_id']: legacy.A2.a4_outcome(r['systems']['PRIMARY+S1']) for r in s1.load_json(s3.BASE / 'answers_v1/frozen_outcomes_without_gold.json')['rows'] if r['main']}
        print(json.dumps(dict(stage='prepared', dataset=dataset, version=version)), flush=True)
        folder = s1.V6 if version == 'v6' else V8
        catalog = s1.geometry_catalog(legacy, folder, table)
        geometry = s1.rebuild_geometry(legacy, data, catalog, table)
        rebuilt = s1.rebuild_row_layers(legacy, data, geometry, points)
        outcomes = legacy.BUILDER.resolve_dump_without_gold(rebuilt, cfg, places)
        rows = [dict(dataset=dataset, row_id=r['row_id'], cluster=r['code'], answer=legacy.A2.a4_outcome(o)) for r, o in zip(data['rows'], outcomes) if r['scored']]
        rows = json.loads(json.dumps(rows, ensure_ascii=False))
        if len(rows) != len(expected) or {r['row_id'] for r in rows} != set(expected):
            raise ValueError('Answer universe mismatch')
        mismatches = [r['row_id'] for r in rows if r['answer'] != expected[r['row_id']]] if version == 'v6' else []
        if mismatches:
            raise ValueError('v6 reproduction mismatches: ' + str(len(mismatches)))
        verify_inputs()
        ANSWER_DIR.mkdir(parents=True, exist_ok=True)
        provenance = {p.relative_to(ROOT).as_posix(): sha(p) for p in [Path(__file__).resolve(), ROOT / 'src/evaluation/s5_geom_cache.py', ROOT / 'src/evaluation/s5_crosswalk.py', ROOT / 'docs/sprints/sprint_05/16_b1_declaration.md', BASE / 'gate.json', V8 / 'sha256.json']}
        write_json(target, dict(stage='ANSWERS_NO_GOLD', dataset=dataset, version=version, mismatches=len(mismatches), rows=rows, cache_hits=cache.hits, cache_misses=cache.misses, provenance=provenance))
        target.with_suffix('.sha256').write_text(sha(target), encoding='ascii')
        print(json.dumps(dict(stage='complete', dataset=dataset, version=version, rows=len(rows), sha256=sha(target))), flush=True)
    finally:
        legacy.S24.G.street_lengths = old
        osm_boundaries.project_geometry = old_projection


def score():
    s1 = importlib.import_module('scripts.120_s1_resolution_layer')
    legacy = importlib.import_module('scripts.119_run_t2_a1_a4')
    s3 = importlib.import_module('scripts.121_run_t2_s3')
    from src.evaluation import s5_resolution_layer as scoring
    output = ROOT / 'data/processed/evaluation/sprint05/b1_crosswalk_20261122_v1'
    if output.exists() or (BASE / 'metrics.json').exists():
        raise FileExistsError('B1 score already exists')
    verify_inputs()
    s3.verify_score_hashes(ROOT, s3.SCORE_HASHES)
    pairs, hashes = [], {}
    for ds in (*legacy.DATASETS, 's3'):
        versions = {}
        for version in ('v6', 'v8'):
            path = ANSWER_DIR / (ds + '_' + version + '.json')
            digest = sha(path)
            if digest != path.with_suffix('.sha256').read_text(encoding='ascii').strip():
                raise ValueError('Frozen answer SHA mismatch: ' + str(path))
            item = s1.load_json(path)
            if item['stage'] != 'ANSWERS_NO_GOLD' or item['dataset'] != ds or item['version'] != version or item['mismatches']:
                raise ValueError('Invalid answer receipt')
            if version == 'v8':
                s1.verify(item['provenance'])
            versions[version] = {r['row_id']: r for r in item['rows']}
            if len(versions[version]) != len(item['rows']):
                raise ValueError('Duplicate answer ID')
            hashes[path.relative_to(ROOT).as_posix()] = digest
        if set(versions['v6']) != set(versions['v8']):
            raise ValueError('Different answer universes')
        for row_id, old_row in versions['v6'].items():
            new_row = versions['v8'][row_id]
            if old_row['cluster'] != new_row['cluster']:
                raise ValueError('Cluster changed')
            pairs.append(dict(dataset=ds, row_id=row_id, cluster=old_row['cluster'], v6=old_row['answer'], v7=new_row['answer']))
    # Gold access starts only after all frozen answers and evidence have passed SHA checks.
    labels = {(ds, r['row_id']): json.loads(json.dumps(r['gold'])) for ds in legacy.DATASETS
              for r in legacy.load(legacy.dump_path(ds))['rows'] if r['scored']}
    table = T2Table.load(GAZ)
    parsed = s3.read_rows(s3.OUT / 'candidates_parsed.csv', ('row_id', 'main', 'old_text', 'cluster'))
    checks = s3.read_rows(s3.CHECK / 's3_gold_check_result.csv', ('row_id', 'verdict', 'corrected_text'))
    listed = s3.read_rows(s3.CHECK / 'check_rows.csv', ('row_id',))
    if len(checks) != 337 or {r['row_id'] for r in checks} != {r['row_id'] for r in listed} or any(r['verdict'] != 'DUNG' or r['corrected_text'] for r in checks):
        raise ValueError('S3 gold review changed')
    checked = {r['row_id'] for r in checks}
    informative = {r['row_id'] for r in pairs if r['dataset'] == 's3' and (scoring.informative(r['v6']) or scoring.informative(r['v7']))}
    if informative - checked:
        raise ValueError('S3 informative answers lack reviewed gold: ' + str(len(informative - checked)))
    for r in parsed:
        if r['main'] != 'True':
            continue
        gold, _, _ = s3.old_site(table, r['old_text'])
        if gold.status != 'RESOLVED':
            raise ValueError('Unresolved S3 gold')
        labels['s3', r['row_id']] = list(gold.key)
    if len(pairs) != 2944 or {(r['dataset'], r['row_id']) for r in pairs} != set(labels):
        raise ValueError('Gold universe differs')
    rows = [dict(r, gold=labels[r['dataset'], r['row_id']]) for r in pairs]
    results = {ds: scoring.development_summary([r for r in rows if ds == 'pooled' or r['dataset'] == ds])
               for ds in (*legacy.DATASETS, 's3', 'pooled')}
    report = dict(stage='SCORED', results=results, conclusion=results['pooled']['conclusion'],
                  answer_sha256=hashes, ci=dict(resamples=10000, seed=20261014, cluster='new ward code across sources'),
                  step_effects='not separated: intermediate systems were not run', development_only=True)
    verify_inputs()
    s3.verify_score_hashes(ROOT, s3.SCORE_HASHES)
    for name, digest in hashes.items():
        if sha(ROOT / name) != digest:
            raise ValueError('Answer changed during score')
    write_json(BASE / 'metrics.json', report)
    output.mkdir(parents=True)
    write_json(output / 'metrics.json', report)
    print(json.dumps(dict(stage='scored', conclusion=report['conclusion'], results=results), ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--build-v8', action='store_true')
    modes.add_argument('--gate', action='store_true')
    modes.add_argument('--answers', action='store_true')
    modes.add_argument('--score', action='store_true')
    parser.add_argument('--dataset', choices=['tb729', 'a15', 'a19', 'a24', 'c1', 's3'])
    parser.add_argument('--version', choices=['v6', 'v8'])
    args = parser.parse_args()
    if args.build_v8:
        build()
    elif args.gate:
        gate()
    elif args.score:
        score()
    elif args.dataset and args.version:
        answers(args.dataset, args.version)
    else:
        parser.error('--answers requires --dataset and --version')


if __name__ == '__main__':
    main()
