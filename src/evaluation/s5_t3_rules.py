"""Conservative old-to-new T3 projection; no source labels enter inference."""
from collections import Counter

from src.demo.pipeline import heur_spans
from src.evaluation.leak_guard import normalize_for_overlap
from src.evaluation.t2_lookup import fields_from_spans, street_key

MATCH, DIFFERENT, UNKNOWN = 'KHỚP', 'KHÔNG KHỚP', 'KHÔNG XÁC ĐỊNH'


def parse(heur, text):
    spans = heur_spans(heur, text)
    result = fields_from_spans(spans)
    for span in sorted(spans, key=lambda s: (s['start'], s['end'])):
        if span['label'] == 'SoNha': result['house'] = span['text']
        if span['label'] == 'TenDuong': result['street'] = span['text']
    result.setdefault('house', '')
    result.setdefault('street', '')
    return result, spans


def decide(table, old, new):
    if any(not old.get(k, '').strip() for k in ('province', 'district', 'ward', 'house', 'street')) or any(
        not new.get(k, '').strip() for k in ('province', 'ward', 'house', 'street')):
        return UNKNOWN, 'MISSING_COMPONENT'
    candidates, reason, _ = table.old_to_new_candidates('N2', old['province'], old['district'], old['ward'])
    if reason: return UNKNOWN, reason
    if len(candidates) != 1: return UNKNOWN, 'AMBIGUOUS_OLD_TO_NEW'
    edges, _ = table.match_new('N2', new['province'], new['ward'])
    keys = {edge.new_key for edge in edges}
    if len(keys) != 1: return UNKNOWN, 'NEW_UNIT_UNRESOLVED'
    checks = (candidates[0].key == next(iter(keys)), street_key(old['street']) == street_key(new['street']),
              normalize_for_overlap(old['house']) == normalize_for_overlap(new['house']))
    return (MATCH, 'ALL_EQUAL') if all(checks) else (DIFFERENT, 'FIELD_DIFFERENCE')


def counts(rows):
    c = Counter((r['gold'], r['prediction']) for r in rows)
    tp = c[MATCH, MATCH]
    fp = c[DIFFERENT, MATCH]
    fn = sum(c[MATCH, p] for p in (DIFFERENT, UNKNOWN))
    return dict(n=len(rows), positive=sum(r['gold'] == MATCH for r in rows),
                negative=sum(r['gold'] == DIFFERENT for r in rows), tp=tp, fp=fp, fn=fn,
                separated_positive=c[MATCH, DIFFERENT], unknown_positive=c[MATCH, UNKNOWN],
                unknown_negative=c[DIFFERENT, UNKNOWN], unknown=sum(r['prediction'] == UNKNOWN for r in rows),
                correct_negative=c[DIFFERENT, DIFFERENT])


def negative_type(a, b):
    """Source-derived metadata; distinct old wards alone cannot imply different sites."""
    if not all((a['code'], b['code'], a['street'], b['street'])): return None
    different_street = a['street'] != b['street']
    different_house = a['street'] == b['street'] and a['house'] and b['house'] and a['house'] != b['house']
    if not (different_street or different_house): return None
    if a['code'] != b['code']: return 'a'
    if a['old_key'] and b['old_key'] and a['old_key'] != b['old_key']: return 'd'
    return 'b' if different_street else 'c'


TYPES = ('a', 'b', 'c', 'd')


def rates(c):
    """Precision, recall, F1 of KHỚP and the unknown rate; None when a denominator is zero."""
    def div(x, y): return x / y if y else None
    return dict(precision=div(c['tp'], c['tp'] + c['fp']), recall=div(c['tp'], c['tp'] + c['fn']),
                f1=div(2 * c['tp'], 2 * c['tp'] + c['fp'] + c['fn']), unknown_rate=div(c['unknown'], c['n']))


def eligible_pairs(items):
    """Ordered pairs (old text of i, new text of j) inside one source, grouped by negative type.

    A pair is dropped when its normalized string pair is a positive pair or both new strings are equal.
    """
    positives = {(x['old_norm'], x['new_norm']) for x in items}
    by_source = {}
    for index, item in enumerate(items):
        by_source.setdefault(item['source'], []).append(index)
    result = {t: {} for t in TYPES}
    for indexes in by_source.values():
        for i in indexes:
            for j in indexes:
                if i == j: continue
                a, b = items[i], items[j]
                if (a['old_norm'], b['new_norm']) in positives or a['new_norm'] == b['new_norm']: continue
                kind = negative_type(a, b)
                if kind: result[kind].setdefault(i, []).append(j)
    return result


def allocate(target, capacity):
    """Equal share per type; the remainder goes one by one to a, b, c, d while capacity remains."""
    quota = {t: min(target // len(TYPES), capacity[t]) for t in TYPES}
    remaining = target - sum(quota.values())
    while remaining > 0 and any(quota[t] < capacity[t] for t in TYPES):
        for t in TYPES:
            if remaining > 0 and quota[t] < capacity[t]:
                quota[t] += 1
                remaining -= 1
    return quota, max(remaining, 0)


def select(eligible, quota, rng):
    """At most one new partner per anchor in each round; no ordered pair is repeated."""
    chosen = {}
    for t in TYPES:
        lists = {i: rng.sample(js, len(js)) for i, js in sorted(eligible[t].items())}
        cursor = dict.fromkeys(lists, 0)
        out = []
        while len(out) < quota[t] and lists:
            anchors = sorted(lists)
            rng.shuffle(anchors)
            for i in anchors:
                if len(out) >= quota[t]: break
                out.append((i, lists[i][cursor[i]]))
                cursor[i] += 1
                if cursor[i] == len(lists[i]): del lists[i]
        chosen[t] = out
    return chosen
