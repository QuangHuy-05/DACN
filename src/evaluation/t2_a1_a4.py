"""Declaration 81: pure, label-free A2 street and A4 bracket helpers."""
from __future__ import annotations

from functools import lru_cache
import re
import unicodedata

from src.evaluation import t2_external_tb729 as X
from src.evaluation.t2_lookup import street_key

TIERS = ("K1", "K2", "K3")
TARGETS = {"NO_STREET_GEOMETRY", "STREET_NOT_IN_NEW_WARD"}
_NUMBERS = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "sáu": 6,
            "bảy": 7, "tám": 8, "chín": 9, "mười": 10, "mười một": 11, "mười hai": 12}


def written_number(text: str) -> int | None:
    if text.isdecimal():
        return int(text)
    if text in _NUMBERS:
        return _NUMBERS[text]
    if text.startswith("mười ") and text[5:] in _NUMBERS:
        return 10 + _NUMBERS[text[5:]]
    words = text.split(" mươi")
    if len(words) == 2 and words[0] in _NUMBERS:
        tail = words[1].strip()
        if not tail or tail in _NUMBERS:
            return 10 * _NUMBERS[words[0]] + (_NUMBERS[tail] if tail else 0)
    return None


def key1(text: str) -> str:
    text = street_key(unicodedata.normalize("NFC", text))
    text = X._swap(text, X._OLD_TO_NEW)
    text = re.sub(r"(?<!\d)0+(\d+)", lambda m: str(int(m.group())), text)
    # Holiday spellings are equivalent only when a matching catalog key exists.
    day_month = re.fullmatch(r"(\d{1,2})\s+(?:tháng\s+)?(\d{1,2})", text)
    if day_month:
        text = f"date {int(day_month[1])} {int(day_month[2])}"
    else:
        parts = text.split(" tháng ")
        if len(parts) == 2:
            day, month = map(written_number, parts)
            if day is not None and month is not None and 1 <= day <= 31 and 1 <= month <= 12:
                text = f"date {day} {month}"
    return text.translate(str.maketrans("yỳýỷỹỵ", "iìíỉĩị"))


def key2(text: str) -> str:
    text = key1(text)
    for pattern, replacement in (
        (r"^(?:quốc lộ|ql)\s*(?=\d)", "ql "),
        (r"^(?:tỉnh lộ|đường tỉnh|tỉnh|tl|đt|dt)\s*(?=\d)", "tl "),
        (r"^(?:hương lộ|hl)\s*(?=\d)", "hl "),
        (r"^(?:đ\.?|đại lộ|hẻm|kiệt)\s+", ""),
        (r"^(?:đường\s+)?số\s+(?=\d)", ""),
    ):
        text = re.sub(pattern, replacement, text)
    # Removing a type prefix can expose a holiday or a leading generic road type.
    return key1(" ".join(text.split()))


def key3(text: str) -> str:
    def plain(value):
        return "".join(c for c in unicodedata.normalize("NFD", value.replace("đ", "d"))
                       if unicodedata.category(c) != "Mn")
    text = plain(key2(text))
    text = re.sub(r"^(?:duong|pho)\s+", "", text)
    for pattern, replacement in (
        (r"^(?:quoc lo|ql)\s*(?=\d)", "ql "),
        (r"^(?:tinh lo|duong tinh|tinh|tl|dt)\s*(?=\d)", "tl "),
        (r"^(?:huong lo|hl)\s*(?=\d)", "hl "),
        (r"^(?:d|dai lo|hem|kiet)\s+", ""),
        (r"^(?:duong\s+)?so\s+(?=\d)", ""),
    ):
        text = re.sub(pattern, replacement, text)
    # Accent stripping must also commute with the written holiday forms.
    accented = {plain(word): word for word in _NUMBERS}
    words = text.split(" thang ")
    if len(words) == 2:
        restored = [" ".join("mươi" if w == "muoi" and i > 0 else accented.get(w, w)
                             for i, w in enumerate(part.split())) for part in words]
        numbers = [written_number(part) for part in restored]
        if all(n is not None for n in numbers) and 1 <= numbers[0] <= 31 and 1 <= numbers[1] <= 12:
            text = f"date {numbers[0]} {numbers[1]}"
    return text


@lru_cache(maxsize=None)
def street_keys(text: str) -> tuple[str, str, str]:
    return key1(text), key2(text), key3(text)


def unique_match(query: str, names, in_scope) -> dict:
    """Stop at an ambiguous earlier tier; never pick a later convenient spelling."""
    query_keys = street_keys(query)
    for tier, position in zip(TIERS, range(3)):
        hits = sorted({name for name in names if street_keys(name)[position] == query_keys[position]
                       and in_scope(name)})
        if hits:
            return {"tier": tier, "name": hits[0] if len(hits) == 1 else None,
                    "status": "UNIQUE" if len(hits) == 1 else "AMBIGUOUS", "matches": len(hits)}
    return {"tier": "", "name": None, "status": "NO_MATCH", "matches": 0}


def target_bucket(row, primary, geometry, line_count: int) -> str:
    if primary["answered"] or primary["set_size"] or not row["street"]:
        return "NOT_TARGET"
    ge = row["L"].ge
    if any(p is None for p in geometry.get("cands", {}).values()) or ge.unusable_reason.startswith("WARD_INCOMPLETE"):
        return "INCOMPLETE"
    if line_count == 0:
        return "NO_STREET_GEOMETRY"
    if ge.usable and geometry.get("new") is not None and ge.n_lines_near == 0:
        return "STREET_NOT_IN_NEW_WARD"
    return "OTHER"


def preserve_existing(primary: dict, recovered: dict) -> dict:
    return primary if primary["answered"] or primary["set_size"] else recovered


def single_key(outcome: dict):
    return outcome["key"] if outcome["answered"] else outcome["set_keys"][0] if outcome["set_size"] == 1 else None


def criteria(new_single: int, correct: int, new_sets: int, hits: int, delta: int,
             p_value: float, changed: int) -> dict:
    # No support is reported explicitly, never as perfect accuracy.
    return {"C1": new_single > 0 and correct / new_single >= .90,
            "C2": new_sets > 0 and hits / new_sets >= .95,
            "C3": delta >= 20 and p_value < .05, "C4": changed == 0}


def a4_pair(primary, query, has_street, anchors):
    """Use B3's nearest pair unchanged; S1 is already a single for this study."""
    from src.evaluation import t2_lane_bracket as B
    if single_key(primary) is not None:
        return None, None, "PRIMARY_SINGLE_OR_S1"
    if not has_street:
        return None, None, "NO_STREET"
    if query is None:
        return None, None, "NO_NUMBER"
    lo, hi = B.bracket_anchors(query, anchors)
    return lo, hi, "" if lo is not None and hi is not None else "STEP1_NO_BRACKET"


def a4_outcome(outcome):
    """Keep the answer key schema; legacy cids would be stale after B3 changes a set."""
    return {k: outcome[k] for k in ("answered", "key", "set_keys", "set_size", "source")}


def a4_has_house_anchor(lo, hi):
    return lo is not None and hi is not None and "b" in (lo["source"], hi["source"])


def a4_gates(narrow_count, strict_pooled, strict_c1):
    # C1 is a separate required gate: old post-hoc successes cannot rescue it.
    return {"narrow": "GATE_PASS" if narrow_count >= 15 else "GATE_FAIL",
            "strict": "GATE_PASS" if strict_pooled >= 15 and strict_c1 >= 15 else "GATE_FAIL"}


def a4_narrow(primary, lane_key, roads, polygons):
    """Shrink only to {k, unique along-road neighbour}; ambiguity keeps PRIMARY."""
    from shapely.ops import unary_union
    if primary["answered"] or primary["set_size"] < 3:
        return primary, "NOT_SET_GE3"
    keys = tuple(primary["set_keys"])
    if lane_key is None or lane_key not in keys:
        return primary, "NO_BRACKET_KEY_IN_SET"
    # Missing geometry must not make a multiple-neighbour case look unique.
    if not roads or any(polygons.get(k) is None for k in keys):
        return primary, "INCOMPLETE_NEIGHBOUR_GEOMETRY"
    network = unary_union(roads)
    boundary = polygons[lane_key].boundary
    neighbours = [k for k in keys if k != lane_key and
                  not boundary.intersection(polygons[k].boundary).intersection(network).is_empty]
    if len(neighbours) != 1:
        return primary, "NO_UNIQUE_ROAD_NEIGHBOUR"
    return {**primary, "answered": 0, "key": None, "set_size": 2,
            "set_keys": tuple(k for k in keys if k in (lane_key, neighbours[0])),
            "source": "A4-NARROW"}, ""


def a4_strict(primary, b3_outcome, lo, hi):
    """Filter the original B3 pair, never search again for a preferred house pair."""
    if single_key(primary) is not None:
        return primary, "PRIMARY_SINGLE_OR_S1"
    if not a4_has_house_anchor(lo, hi):
        return primary, "NO_TYPE_B_IN_NEAREST_PAIR"
    if b3_outcome.get("lane_answer") is None:
        return primary, b3_outcome["step_failed"]
    return {k: v for k, v in b3_outcome.items() if k not in ("lane_answer", "step_failed")}, ""


# A3: no labels, fuzzy scores, or area-majority shortcuts.
POI_TAGS = ("amenity", "shop", "office", "building", "tourism", "healthcare", "leisure")
_HIDDEN_ROAD = re.compile(r"(?<!\w)(?:đường|phố|quốc lộ|ql|đt|tl|đại lộ)\s*\.?\s*(?=\w)", re.I)
_GENERIC_POI = {"chợ", "trường", "ubnd", "ủy ban nhân dân", "trường học", "bệnh viện", "tòa nhà",
                "trung tâm thương mại", "nhà hàng", "khách sạn", "siêu thị", "ngân hàng", "nhà thuốc",
                "công viên", "văn phòng", "nhà văn hóa", "trạm y tế", "trường tiểu học",
                "trường trung học cơ sở", "trường trung học phổ thông", "trường mầm non"}


def hidden_streets(text):
    """Read explicit road phrases anywhere, including inside building parentheses."""
    text = unicodedata.normalize("NFC", str(text or ""))
    result = []
    for match in _HIDDEN_ROAD.finditer(text):
        if re.search(r"\b(?:khu|thành)\s*$", text[:match.start()], re.I) and match.group().lower().startswith("phố"):
            continue
        end = re.search(r"[,;()\n]|\s+(?:phường|xã|thị trấn|tỉnh|thành phố)\s+", text[match.end():], re.I)
        stop = match.end() + end.start() if end else len(text)
        phrase = text[match.start():stop].strip(" .:-")
        if phrase[match.end()-match.start():].strip(" ."):
            result.append(phrase)
    return tuple(dict.fromkeys(result))


@lru_cache(maxsize=None)
def poi_keys(text):
    text = unicodedata.normalize("NFC", str(text or "")).lower()
    text = X._swap(text, X._OLD_TO_NEW).translate(str.maketrans("yỳýỷỹỵ", "iìíỉĩị"))
    text = " ".join(re.sub(r"[^\w\s]", " ", text).split())
    expanded = text
    for short, long in (("ubnd", "ủy ban nhân dân"), ("tttm", "trung tâm thương mại"),
                        ("thpt", "trung học phổ thông"), ("thcs", "trung học cơ sở"),
                        ("bv", "bệnh viện")):
        expanded = re.sub(rf"\b{short}\b", long, expanded)
    return text, expanded.translate(str.maketrans("yỳýỷỹỵ", "iìíỉĩị"))


@lru_cache(maxsize=None)
def usable_poi_name(name):
    key = poi_keys(name)[1]
    generic = {poi_keys(n)[1] for n in _GENERIC_POI}
    return len(key.split()) >= 2 and key not in generic and not key.replace(" ", "").isdigit()


def match_poi(text, features, new_polygon):
    """Unique object in the exact new ward, at the first matching K1/K2 tier."""
    if new_polygon is None:
        return dict(status="NO_NEW_POLYGON", tier="", osm=None)
    keys = poi_keys(text)
    for pos, tier in enumerate(("K1", "K2")):
        hits = {f["osm"]: f for f in features if new_polygon.covers(f["geom"])
                and usable_poi_name(f["name"])
                and re.search(rf"(?<!\w){re.escape(poi_keys(f['name'])[pos])}(?!\w)", keys[pos])}
        if hits:
            return dict(status="UNIQUE" if len(hits) == 1 else "AMBIGUOUS", tier=tier,
                        osm=next(iter(hits)) if len(hits) == 1 else None, matches=len(hits))
    return dict(status="NO_MATCH", tier="", osm=None, matches=0)


def locate_poi(geometry, candidate_polygons):
    if not candidate_polygons or any(p is None for p in candidate_polygons.values()):
        return "INCOMPLETE_POLYGONS", ()
    touched = tuple(sorted(k for k, p in candidate_polygons.items() if p.intersects(geometry)))
    if len(touched) == 1 and candidate_polygons[touched[0]].covers(geometry):
        return "SINGLE", touched
    if 2 <= len(touched) <= 3:
        return "SET", touched
    return "NOT_FULLY_LOCATED", ()


def a3_target(row, primary):
    return bool(row["scored"] and not row["street"] and not primary["answered"] and not primary["set_size"])


def a3_criteria(singles, correct, sets, hits, delta, clusters, changed):
    return dict(single_accuracy_ge90=singles > 0 and correct / singles >= .9,
                set_hit_ge95=sets > 0 and hits / sets >= .95,
                delta_info_ge15=delta >= 15, new_clusters_ge5=clusters >= 5,
                preserve_existing=changed == 0)


# A1 uses only the eight preregistered N1 features. No optional extensions.
A1_STRATA = ("street_geometry", "street_no_geometry", "no_street")
A1_TEMPERATURES = tuple(round(.5 + .1 * i, 1) for i in range(26))
A1_THRESHOLDS = (0.,) + tuple(round(.50 + .02 * i, 2) for i in range(25))
A1_LAMBDAS = tuple(round(.02 * i, 2) for i in range(1, 16))


def a1_cluster(row):
    """TB729's document new-ward metadata survives three failed text lookups."""
    if row["code"]:
        return row["code"]
    stored = str(row["cluster"])
    if not row["cands"] and len(stored) == 5 and stored.isdigit():
        return stored
    raise ValueError("A1 missing verified new-ward cluster")


def a1_default_key(row):
    """Recover omitted C1 x5 from the same DEFAULT-MAIN rule, never from answers."""
    from src.evaluation.t2_lookup import choose_default
    if "default_key" in row:
        return row["default_key"]
    return choose_default(row["cands"], "main").key if row["cands"] and not row["lookup_reason"] else None


def a1_features(row):
    """Convert 117's label-free features; index split is fixed by ROW, not candidate."""
    import numpy as np
    vectors, keys, measurable = row["vectors"], row["keys"], row["measurable"]
    return np.asarray([[vectors["share"].get(k, 0), vectors["touched"].get(k, 0),
        np.log1p(row["support"].get(k, 0)) if measurable else 0.,
        np.log1p(row["support"].get(k, 0)) if not measurable else 0.,
        float(k == row["default_key"]), vectors["b1"].get(k, 0),
        vectors["b1_project"].get(k, 0), vectors["place"].get(k, 0)] for k in keys], dtype=float)


def a1_softmax(logits, temperature=1.):
    import numpy as np
    if temperature <= 0:
        raise ValueError("Temperature must be positive")
    values = np.asarray(logits, dtype=float) / temperature
    values = np.exp(values - np.max(values, axis=-1, keepdims=True))
    return values / values.sum(axis=-1, keepdims=True)


def a1_fit(features, targets):
    """Projected Newton, rho=1. Reparameterise beta_project <= beta_plain."""
    import numpy as np
    if not features or len(features) != len(targets):
        raise ValueError("Training needs nonempty matched features/targets")
    n, width = len(features), max(len(x) for x in features)
    x = np.zeros((n, width, 8))
    mask = np.zeros((n, width), dtype=bool)
    for i, matrix in enumerate(features):
        if not 0 <= targets[i] < len(matrix) or len(matrix) < 2:
            raise ValueError("Training target outside candidate set")
        x[i, :len(matrix)] = matrix
        mask[i, :len(matrix)] = True
    # beta_plain=gamma_plain+gamma_project, beta_project=gamma_project; gamma>=0.
    transform = np.eye(8)
    transform[5, 6] = 1.
    penalty = transform.T @ transform
    z = x @ transform
    y = np.asarray(targets, dtype=int)
    true = z[np.arange(n), y].sum(axis=0)
    def evaluate(gamma, derivatives=False):
        utility = np.einsum("nkd,d->nk", z, gamma)
        utility[~mask] = -np.inf
        maximum = utility.max(axis=1)
        exp = np.exp(utility - maximum[:, None])
        partition = exp.sum(axis=1)
        loss = float(np.sum(maximum + np.log(partition) - utility[np.arange(n), y]) + .5 * gamma @ penalty @ gamma)
        if not derivatives:
            return loss
        p = exp / partition[:, None]
        mean = np.einsum("nk,nkd->nd", p, z)
        gradient = mean.sum(axis=0) - true + penalty @ gamma
        hessian = (np.einsum("nk,nkd,nke->de", p, z, z) - mean.T @ mean + penalty)
        return loss, gradient, hessian
    gamma = np.zeros(8)
    for iteration in range(100):
        loss, gradient, hessian = evaluate(gamma, True)
        projected = gamma - np.maximum(0., gamma - gradient)
        residual = float(np.max(np.abs(projected)))
        if residual < 1e-6:
            break
        free = (gamma > 0) | (gradient < 0)
        direction = np.zeros(8)
        direction[free] = -np.linalg.solve(hessian[np.ix_(free, free)], gradient[free])
        for attempt in range(2):
            step = 1.
            for _ in range(45):
                proposal = np.maximum(0., gamma + step * direction)
                change = proposal - gamma
                if gradient @ change < 0 and evaluate(proposal) <= loss + 1e-4 * gradient @ change:
                    break
                step *= .5
            else:
                direction = -gradient
                continue
            gamma = proposal
            break
        else:
            raise RuntimeError("A1 optimiser line search failed")
    loss, gradient, _ = evaluate(gamma, True)
    residual = float(np.max(np.abs(gamma - np.maximum(0., gamma - gradient))))
    if residual > 1e-4:
        raise RuntimeError("A1 optimiser did not converge")
    return dict(beta=(transform @ gamma).tolist(), iterations=iteration + 1,
                projected_gradient=residual, loss=loss, rho=1.)


def a1_temperature(logits, targets):
    import numpy as np
    if not logits:
        return 1.
    def nll(temperature):
        return sum(-np.log(max(a1_softmax(u, temperature)[y], 1e-300)) for u, y in zip(logits, targets))
    return min(A1_TEMPERATURES, key=lambda t: (nll(t), t))


def a1_lac(probabilities, lam):
    """Stable candidate order breaks only probability ties; never uses labels."""
    import numpy as np
    p = np.asarray(probabilities)
    order = np.argsort(-p, kind="stable")
    selected = [int(i) for i in order if p[i] >= lam - 1e-12]
    if len(selected) < 2:
        selected = [int(i) for i in order[:2]]
    return selected if 2 <= len(selected) <= min(3, len(p) - 1) else []


def a1_choose_policy(rows, probabilities, targets):
    """Inner-fold only: maximise retained rule-single U, set coverage >=.96 by stratum."""
    best = dict(threshold=0., lambdas={s: None for s in A1_STRATA}, downgraded=0)
    best_utility = None
    for threshold in A1_THRESHOLDS:
        lambdas = {}
        for stratum in A1_STRATA:
            selected_lambda = None
            for lam in A1_LAMBDAS:
                selected = [(i, a1_lac(p, lam)) for i, (r, p) in enumerate(zip(rows, probabilities))
                    if r["stratum"] == stratum and r["primary_index"] is not None and max(p) < threshold]
                selected = [(i, subset) for i, subset in selected if subset]
                if selected and sum(targets[i] in subset for i, subset in selected) / len(selected) >= .96:
                    selected_lambda = lam
            lambdas[stratum] = selected_lambda
        removed = {i for i, (r, p) in enumerate(zip(rows, probabilities))
            if r["primary_index"] is not None and max(p) < threshold and lambdas[r["stratum"]] is not None
            and a1_lac(p, lambdas[r["stratum"]])}
        retained = [i for i, r in enumerate(rows) if r["primary_index"] is not None and i not in removed]
        utility = sum(1 if rows[i]["primary_index"] == targets[i] else -9 for i in retained)
        # Iteration order resolves ties towards the lowest t: fewer interventions.
        if best_utility is None or utility > best_utility:
            best_utility = utility
            best = dict(threshold=threshold, lambdas=lambdas, downgraded=len(removed), utility=utility)
    return best


def a1_apply(row, probabilities, policy):
    """A1 never creates a single, changes its key, or removes existing information."""
    old = row["primary"]
    if row["primary_index"] is None or probabilities is None:
        return old, "NOT_ELIGIBLE_SINGLE"
    if max(probabilities) >= policy["threshold"]:
        return old, "KEEP_CONFIDENT"
    lam = policy["lambdas"][row["stratum"]]
    subset = a1_lac(probabilities, lam) if lam is not None else []
    if not subset:
        return old, "KEEP_NO_VALID_LAC"
    keys = [row["keys"][i] for i in subset]
    return dict(answered=0, key=None, set_keys=keys, set_size=len(keys), source="A1_LAC"), "DOWNGRADED"


def a1_rule_index(row):
    """M0's fixed prediction: rule single, else share leader, else main, else first."""
    import numpy as np
    if row["primary_index"] is not None:
        return row["primary_index"]
    share = row["X"][:, 0]
    if share.max() > 0:
        return int(np.argmax(share))
    main = row["X"][:, 4]
    return int(np.argmax(main))


def a1_m0_group(row):
    p = row["primary"]
    return ("SINGLE:" + p["source"] + ":" + row["stratum"] if row["primary_index"] is not None
            else "SET" if p["set_size"] >= 2 else "ABSTAIN")


def a1_nested_predict(rows, labels, train_indices, test_indices, fold_count=4):
    """Fit, calibrate, and choose policy without accessing ANY held-out label."""
    import numpy as np
    from src.evaluation.t2_a21_dev import cluster_folds
    train_indices, test_indices = list(train_indices), list(test_indices)
    train_clusters = {rows[i]["cluster"] for i in train_indices}
    if train_clusters & {rows[i]["cluster"] for i in test_indices}:
        raise ValueError("A1 cluster crosses training/test boundary")
    # labels may be an audited mapping that refuses reads of held-out identifiers.
    training_labels = {i: labels[rows[i]["id"]] for i in train_indices}
    excluded = [i for i in train_indices if training_labels[i] not in rows[i]["keys"]]
    train_indices = [i for i in train_indices if i not in excluded]
    targets = {i: rows[i]["keys"].index(training_labels[i]) for i in train_indices}
    assignment = cluster_folds(train_clusters, k=fold_count, seed=20261110)
    oof, test_logits, test_m0, models = {}, [], [], []
    for fold in range(fold_count):
        fit = [i for i in train_indices if assignment[rows[i]["cluster"]] != fold]
        val = [i for i in train_indices if assignment[rows[i]["cluster"]] == fold]
        if not fit or not val:
            raise ValueError("A1 requires nonempty inner folds")
        model = a1_fit([rows[i]["X"] for i in fit], [targets[i] for i in fit])
        beta = np.asarray(model["beta"])
        for i in val:
            oof[i] = rows[i]["X"] @ beta
        test_logits.append([rows[i]["X"] @ beta for i in test_indices])
        groups = {}
        correct = [int(a1_rule_index(rows[i]) == targets[i]) for i in fit]
        fallback = float(np.mean(correct))
        for i, hit in zip(fit, correct):
            groups.setdefault(a1_m0_group(rows[i]), []).append(hit)
        test_m0.append([float(np.mean(groups[a1_m0_group(rows[i])]))
                        if a1_m0_group(rows[i]) in groups else fallback for i in test_indices])
        models.append({**model, "inner_fold": fold, "train_rows": len(fit), "validation_rows": len(val),
                       "train_clusters": sorted({rows[i]["cluster"] for i in fit}),
                       "validation_clusters": sorted({rows[i]["cluster"] for i in val})})
    temperature = a1_temperature([oof[i] for i in train_indices], [targets[i] for i in train_indices])
    policy = a1_choose_policy([rows[i] for i in train_indices],
        [a1_softmax(oof[i], temperature) for i in train_indices], [targets[i] for i in train_indices])
    predictions = {}
    for j, i in enumerate(test_indices):
        logit = np.mean([values[j] for values in test_logits], axis=0)
        p = a1_softmax(logit, temperature).tolist()
        outcome, reason = a1_apply(rows[i], p, policy)
        predictions[i] = dict(probabilities=p, p_top=max(p), top_index=int(np.argmax(p)), a1=outcome,
            stop=reason, m0_probability=float(np.mean([values[j] for values in test_m0])),
            m0_index=a1_rule_index(rows[i]))
    receipt = dict(temperature=temperature, policy=policy, models=models,
        excluded_training_targets_outside_candidates=len(excluded),
        training_clusters=sorted(train_clusters), test_clusters=sorted({rows[i]["cluster"] for i in test_indices}),
        inner_cluster_folds=assignment)
    return predictions, receipt


def a1_ece(probabilities, correct, clusters, n_resamples=10000, seed=20261014):
    """L1 ECE, five equal-count bins, cluster-bootstrap plug-in bias correction."""
    import numpy as np
    p, y = np.asarray(probabilities), np.asarray(correct)
    if len(p) == 0:
        return dict(estimate=None, raw=None, ci_low=None, ci_high=None, status="NO_SUPPORT", bins=[])
    def statistic(indices, details=False):
        order = indices[np.argsort(p[indices], kind="stable")]
        bins = [part for part in np.array_split(order, 5) if len(part)]
        values = [dict(rows=len(b), confidence=float(p[b].mean()), accuracy=float(y[b].mean())) for b in bins]
        value = sum(v["rows"] * abs(v["accuracy"] - v["confidence"]) for v in values) / len(order)
        return (value, values) if details else value
    raw, bins = statistic(np.arange(len(p)), True)
    members = [np.flatnonzero(np.asarray(clusters) == c) for c in sorted(set(clusters))]
    rng = np.random.default_rng(seed)
    draws = np.asarray([statistic(np.concatenate([members[j] for j in rng.integers(0, len(members), len(members))]))
                        for _ in range(n_resamples)])
    bias = float(draws.mean() - raw)
    corrected = max(0., raw - bias)
    lo, hi = np.quantile(np.maximum(0., draws - bias), [.025, .975])
    return dict(estimate=corrected, raw=raw, estimated_bias=bias, ci_low=float(lo), ci_high=float(hi),
        status="OK" if len(members) > 1 else "SINGLE_CLUSTER", bins=bins, n_units=len(p),
        n_clusters=len(members), n_resamples=n_resamples, seed=seed,
        method="cluster_bootstrap_plugin_bias_corrected_L1_ECE_equal_count_5_rebin_each_draw")


def a1_criteria(delta_errors, error_clusters, delta_utility, downgraded, hits, delta_info,
                ece, overconfidence, m0_ece):
    return dict(C1=delta_errors <= -6 and error_clusters >= 5, C2=delta_utility > 0,
        C3=downgraded > 0 and hits / downgraded >= .95, C4=delta_info >= 0,
        C5=ece is not None and ece <= .05 and overconfidence is not None and overconfidence <= .03
           and m0_ece is not None and ece <= m0_ece)
