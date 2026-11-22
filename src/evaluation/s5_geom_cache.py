"""Process-local cache for the unchanged S1 street-length calculation."""
from collections import OrderedDict

import shapely

from src.evaluation import t2_geo_reverse as geo


class GeometryCache:
    def __init__(self, limit=4096):
        self.limit = limit
        self.buffers = OrderedDict()
        self.hits = 0
        self.misses = 0

    def buffer(self, geometry, radius, frame=None):
        # WKB distinguishes different polygons even when administrative keys coincide.
        key = (geometry.wkb, radius, frame)
        if key in self.buffers:
            self.hits += 1
            self.buffers.move_to_end(key)
            return self.buffers[key]
        self.misses += 1
        projected = geo._metric(geometry, *frame) if frame is not None else geometry
        value = projected.buffer(radius) if radius else projected
        self.buffers[key] = value
        if len(self.buffers) > self.limit:
            self.buffers.popitem(last=False)
        return value

    def street_lengths(self, lines, new_poly, cand_polys, buffers):
        if not lines or new_poly is None:
            return {b: {k: 0.0 for k in cand_polys} for b in buffers}, {b: 0.0 for b in buffers}, 0
        margin = self.buffer(new_poly, 0.0005 + max(buffers) / 111_320)
        shapely.prepare(margin)
        mask = shapely.intersects(margin, lines)
        near = [ln for ln, intersects in zip(lines, mask) if intersects]
        if not near:
            return {b: {k: 0.0 for k in cand_polys} for b in buffers}, {b: 0.0 for b in buffers}, 0
        frame = geo.ward_frame(new_poly)
        street_m = geo._metric(shapely.union_all(near), *frame)
        lengths, totals = {}, {}
        for b in buffers:
            inside = street_m.intersection(self.buffer(new_poly, b if b > 0 else 0, frame))
            totals[b] = inside.length
            lengths[b] = {k: (inside.intersection(self.buffer(g, b if b > 0 else 0, frame)).length
                              if not inside.is_empty else 0.0)
                          for k, g in cand_polys.items() if g is not None}
        return lengths, totals, len(near)
