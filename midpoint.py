"""Finite checks of Lemmas 3 and 4 on actual ordered chord ends.

The two sides are named from the first position of the collision.
Allow either inherited direction there. All later directions and all
incidence orders are derived, including at the common terminal blocks.
"""
from collections import Counter
from itertools import product
from math import comb, prod
from replicas import recipe


def matching(s, signs, start, bits, middle):
    d = [start]
    for i in range(1, s+1):
        d.append(-signs[i % 2] * d[-1])
    order = sorted(range(s+1), key=lambda i: (i % 2, -d[i], i*d[i]))
    rank = {i: j for j, i in enumerate(order)}
    # A row lists the incidences in a single interval, in physical
    # order. Each block contributes two consecutive incidences. Chord
    # 2i+b advances from i to i+1 on path b.
    rows = {}
    last = None
    for i in order:
        key = (i % 2, d[i], (i > middle) - (i < middle))
        assert key == last or key not in rows
        last = key
        row = rows.setdefault(key, [])
        sigma = signs[i % 2]
        if i in (0, s):
            j = 1 if i == 0 else s-1
            first = bits[j-1]
            row.extend(2*min(i, j)+b for b in (first, 1-first)[::sigma])
        else:
            neighbours = sorted((i-1, i+1), key=lambda j: sigma*rank[j])
            assert neighbours[::d[i]] == [i+1, i-1]
            for b in (bits[i-1], 1-bits[i-1]):
                row.extend(2*min(i, j)+b for j in neighbours)
    assert 1 <= len(rows) <= 9
    # Collapse individual chords. A component unseen from the exposed
    # ends would be a closed component. Recover the full labelled pairing.
    chunks = tuple(tuple(row) for row in rows.values())
    exposed = []
    joins = [[] for _ in range(2*s)]
    for row in chunks:
        exposed.extend((row[0], row[-1]))
        for x, y in zip(row[1:-1:2], row[2:-1:2]):
            joins[x].append(y)
            joins[y].append(x)
    other = [-1] * len(exposed)
    seen = set()
    for j, u in enumerate(exposed):
        if other[j] >= 0:
            continue
        while True:
            assert u not in seen
            seen.add(u)
            onward = [v for v in joins[u] if v not in seen]
            if not onward:
                break
            assert len(onward) == 1
            u = onward[0]
        l = exposed.index(u, j+1)
        assert other[l] == -1
        other[j], other[l] = l, j
    assert len(seen) == 2*s
    assert all(v != w and other[w] == v for v, w in enumerate(other))
    return chunks, tuple(other)


def expand(copies, signs):
    # On the original ends the retained arcs pair a right end with
    # the next left end, including the last-to-first arc.
    ends = [(j, chord) for i, sign in enumerate(signs)
            for j in range(len(copies))[::sign] for chord in copies[j][i]]
    n = len(ends)
    mate = [-1] * n
    first = {}
    for i, label in enumerate(ends):
        if label in first:
            j = first.pop(label)
            mate[i], mate[j] = j, i
        else:
            first[label] = i
    assert not first and min(mate) >= 0
    seen = set()
    u = 0
    while u not in seen:
        v = mate[u]
        assert v not in seen and v != u
        seen.update((u, v))
        u = (v+1 if v % 2 else v-1) % n
    assert u == 0 and len(seen) == n


def main():
    records = sum(comb(9, j)*prod(range(1, 2*j, 2)) for j in range(1, 10))
    assert records == 58574367 < 2**26 and 4*2**26*9*27 < 2**36
    print(f"Record bound: {records}. Rejected fraction at most 243/1024.")
    examples = {}
    mixed = varying = 0
    for s in range(2, 11):
        hist = Counter()
        for sig in product((1, -1), repeat=2):
            for start in (1, -1):
                for bits in product((0, 1), repeat=s-1):
                    for t in range(s+1):
                        chunks, other = matching(s, sig, start, bits, t)
                        m, signs = recipe(other)
                        expand([chunks]*m, signs)
                        hist[len(chunks)] += 1
                        # Repetition only needs identical exposed matchings.
                        # Replace one copy by an earlier realization.
                        old = examples.setdefault(other, chunks)
                        if m >= 2 and old != chunks:
                            expand([old] + [chunks]*(m-1), signs)
                            mixed += 1
                            varying += sum(map(len, old)) != 4*s
        assert sum(hist.values()) == 8 * 2**(s-1) * (s+1)
        print(f"Length {s}, {sum(hist.values())} cases, up to {max(hist)} groups")
    assert varying and max(hist) == 9
    print(f"Total: {sum(8 * 2**(s-1) * (s+1) for s in range(2,11))} collisions")
    print(f"Mixed repetitions: {mixed}, including {varying} with unequal lengths")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O. The tests use assertions.")
    main()
