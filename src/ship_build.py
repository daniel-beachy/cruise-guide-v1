"""Turns the drawn deck plans into the compact data the ship map uses, and checks them on the way."""
import json, math, os
import ship_plan as P
import content_ship as T

HERE = os.path.dirname(os.path.abspath(__file__))
CABINS = json.load(open(os.path.join(HERE, "..", "data", "ship-cabins.json")))
ORDER = ["A", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]

def t(p):
    x, y = p
    r = lambda v: int(v) if v == int(v) else round(v, 1)
    return [r(x - P.CX), r(y - P.Y0)]

def shape(s):
    if s[0] == "c":
        return {"c": t(s[1:3]) + [s[3], s[4] if len(s) > 4 else s[3]]}
    return [v for p in s for v in t(p)]

def corridors(n):
    """Port and starboard corridors: just inboard of the outer cabins at every point along the deck."""
    y0, y1 = P.SPAN[n]
    out = []
    for side in (-1, 1):
        rows = []
        for k, r in CABINS[n].items():
            mid = (r[0] + r[2]) / 2 - P.CX
            if (r[0] < 477.6 if side < 0 else r[2] > 530.4) and mid * side > 14 and k != "7053":
                rows.append((r[1], r[3], (r[2] + 2) if side < 0 else (r[0] - 2)))
        pts = []
        for y in range(int(y0), int(y1) + 1, 2):
            xs = [x for a, b, x in rows if a - 1 <= y <= b + 1]
            if xs:
                pts.append((max(xs) if side < 0 else min(xs), y))
        # keep only the corners
        keep = [(pts[0][0], y0)]
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) > 1.2:
                keep += [(keep[-1][0], a[1]), (b[0], b[1])]
        keep.append((keep[-1][0], y1))
        out.append(keep)
    return out

def deck_lines(n):
    lines = [list(l) for l in P.WALK.get(n, [])]
    if n in P.SPAN:
        port, stbd = corridors(n)
        lines += [port, stbd]
        def at(line, y):
            for a, b in zip(line, line[1:]):
                if min(a[1], b[1]) <= y <= max(a[1], b[1]):
                    f = 0 if a[1] == b[1] else (y - a[1]) / (b[1] - a[1])
                    return a[0] + (b[0] - a[0]) * f
            return line[0][0] if y <= line[0][1] else line[-1][0]
        for y in P.CROSS[n]:
            lines.append([(at(port, y), y), (504, y), (at(stbd, y), y)])
    return lines

def graph(n):
    """Split every line where lines meet, merge near-identical points, return nodes and edges."""
    segs = [(a, b) for l in deck_lines(n) for a, b in zip(l, l[1:]) if a != b]
    def near(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = dx * dx + dy * dy
        f = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
        q = (a[0] + f * dx, a[1] + f * dy)
        return f, math.dist(p, q)
    def cross(a, b, c, d):
        r, s = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
        den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-9:
            return None
        u = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / den
        v = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
        return u if 0 <= u <= 1 and 0 <= v <= 1 else None
    nodes, edges = [], set()
    def node(p):
        for i, q in enumerate(nodes):
            if math.dist(p, q) < 1.6:
                return i
        nodes.append(p)
        return len(nodes) - 1
    for i, (a, b) in enumerate(segs):
        cuts = {0.0, 1.0}
        for j, (c, d) in enumerate(segs):
            if i == j:
                continue
            for p in (c, d):
                f, dist = near(p, a, b)
                if dist < 1.6:
                    cuts.add(f)
            u = cross(a, b, c, d)
            if u is not None:
                cuts.add(u)
        ids = [node((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))) for f in sorted(cuts)]
        for u, v in zip(ids, ids[1:]):
            if u != v:
                edges.add((min(u, v), max(u, v)))
    # one connected piece?
    seen, stack = set(), [0]
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v); adj.setdefault(v, []).append(u)
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u); stack += adj.get(u, [])
    if len(seen) != len(nodes):
        print(f"  ! deck {n}: {len(nodes) - len(seen)} of {len(nodes)} walking points not joined up:", [tuple(round(v) for v in nodes[i]) for i in range(len(nodes)) if i not in seen][:8])
    return nodes, sorted(edges)

def data():
    cats = sorted({r[4] for v in CABINS.values() for r in v.values()})
    decks = []
    for n in ORDER:
        nodes, edges = graph(n)
        banks = {}
        for k, b in P.BANKS.items():
            if n in b["decks"]:
                i, d = min(((i, math.dist(q, (504, b["y"]))) for i, q in enumerate(nodes)), key=lambda z: z[1])
                assert d < 8, (n, k, d)
                banks[k] = i
        if n == "11":
            banks["A"] = min(range(len(nodes)), key=lambda i: math.dist(nodes[i], (511, 610)))
        cab = [[int(k)] + t((r[0], r[1])) + t((r[2], r[3])) + [cats.index(r[4])] for k, r in CABINS.get(n, {}).items()]
        decks.append({
            "n": n, "name": P.NAMES[n], "hull": shape(P.HULL[n]), "fill": 1 if n in P.FILLED else 0,
            "crew": [shape(s) for s in P.CREW.get(n, [])], "open": [shape(s) for s in P.OPEN.get(n, [])],
            "void": [[shape(s), l] for s, l in P.VOID.get(n, [])],
            "z": [[i, k, shape(s), t(l) if l else None, t(d) if d else None] for i, k, s, l, d in P.Z.get(n, [])],
            "walk": [[v for q in nodes for v in t(q)], [v for e in edges for v in e]],
            "banks": banks, "cab": cab,
            "halls": [[v for p in l for v in t(p)] for l in deck_lines(n)] if n in P.SPAN or n == "A" else [],
        })
    ids = {z[0] for d in decks for z in d["z"]} - {"wc"}
    assert ids == set(T.VENUES), ids ^ set(T.VENUES)
    for name, picks in T.WANTS:
        assert all(p[0] in ids for p in picks), name
    assert all(c in T.TYPES for c in cats), [c for c in cats if c not in T.TYPES]
    return {"decks": decks, "cats": cats, "odd": {k: shape(v) for k, v in P.CABIN_SHAPES.items()}, "m": P.M_PER_UNIT,
            "banks": {k: {"name": b["name"], "y": b["y"] - P.Y0, "l": [v - P.Y0 for v in b["lifts"]], "s": [v - P.Y0 for v in b["stairs"]]} for k, b in P.BANKS.items()},
            "venues": T.VENUES, "answers": T.ANSWERS, "wants": T.WANTS, "tips": T.TIPS, "types": T.TYPES,
            "stairs": [[a[0], *t(a[1:]), b[0], *t(b[1:]), name] for a, b, name in P.STAIRS]}

if __name__ == "__main__":
    d = data()
    s = json.dumps(d, separators=(",", ":"), ensure_ascii=False)
    print(len(s), "bytes;", sum(len(k["cab"]) for k in d["decks"]), "cabins;", sum(len(k["z"]) for k in d["decks"]), "places")
