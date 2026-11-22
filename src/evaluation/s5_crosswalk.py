"""Pure geometric and matching primitives for the Sprint 5 B1 crosswalk."""
from collections import defaultdict

import shapely


def valid_projected(geometry):
    """Repair projection-induced topology failures without changing source geometry."""
    if not geometry.is_valid:
        geometry = shapely.make_valid(geometry)
        if geometry.is_empty or not geometry.is_valid:
            raise ValueError('Projected geometry is empty or invalid after repair')
    return geometry


def match_unique(records, code_of, name_of):
    """Index both code and (province, name); ambiguity must never choose a row."""
    codes, names = defaultdict(list), defaultdict(list)
    for record in records:
        code = code_of(record)
        name = name_of(record)
        if code:
            codes[code].append(record)
        if name and all(name):
            names[name].append(record)
    return codes, names


def match_record(code, name, codes, names):
    """Prefer an unambiguous code; use an unambiguous same-province name otherwise."""
    candidates = codes.get(code, []) if code else []
    if len(candidates) == 1:
        return 'CODE', candidates[0]
    if len(candidates) > 1:
        return 'AMBIGUOUS_CODE', None
    candidates = names.get(name, []) if name and all(name) else []
    if len(candidates) == 1:
        return 'NAME', candidates[0]
    return ('AMBIGUOUS_NAME' if candidates else 'NOT_FOUND'), None


def clip_geometry(old, new_geometries):
    """Clip to the union of available corresponding new polygons."""
    if old is None or old.is_empty or not new_geometries:
        raise ValueError('A nonempty old polygon and new polygons are required')
    return old.intersection(shapely.union_all(new_geometries))


def area_fraction(part, whole):
    if whole is None or whole.is_empty or whole.area <= 0:
        raise ValueError('Reference geometry has no area')
    return part.area / whole.area


def clip_flags(fraction, basis):
    """Classify area loss and apply the layer-one mismatch rule."""
    if not 0 <= fraction <= 1.00000001:
        raise ValueError('Invalid area fraction')
    name_layer = basis.startswith(('GADM_', 'X6_CANON_', 'X6_TYPEFREE'))
    return fraction < 0.99, name_layer and fraction < 0.5


def remainder(new, others, min_fraction=0.05):
    """Return a residual only when it meets the fixed new-ward area threshold."""
    if new is None or new.is_empty or new.area <= 0:
        raise ValueError('New geometry has no area')
    missing = new.difference(shapely.union_all(others)) if others else new
    if missing.is_empty or area_fraction(missing, new) < min_fraction:
        return None
    return missing
