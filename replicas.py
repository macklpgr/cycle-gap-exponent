"""Check Lemma 3 on all matchings up to six places, including loops.

Also test one oriented example per ordered composition up to nine places.
The number of copies is the product in the paper, even when the least
common multiple would be smaller.
"""
from collections import Counter
from math import prod


def pairings(ends):
    if not ends:
        yield ()
        return
    for j in range(1, len(ends)):
        for tail in pairings(ends[1:j] + ends[j+1:]):
            yield ((ends[0], ends[j]),) + tail


def recipe(other):
    # Each new circuit first arrives on the left at its least index.
    p = len(other) // 2
    signs = [0] * p
    lengths = []
    for j in range(p):
        if signs[j]:
            continue
        u = 2*j
        size = 0
        while not signs[u//2]:
            signs[u//2] = 2*(u % 2) - 1
            size += 1
            u = other[u ^ 1]
        assert u == 2*j
        lengths.append(size)
    assert sum(lengths) == p and 1 <= prod(lengths) <= 27
    return prod(lengths), signs


def verify(pairs):
    p = len(pairs)
    other = dict(pairs) | {b: a for a, b in pairs}
    assert len(other) == 2*p
    m, signs = recipe(other)
    # In each copy the two ends of interval i have labels 2i and 2i+1.
    slots = [(i, j) for i in range(p) for j in range(m)[::signs[i]]]
    left = [(2*i, j) for i, j in slots]
    right = [(2*i+1, j) for i, j in slots]
    arcs = dict(zip(right, left[1:] + left[:1]))
    arcs.update({v: u for u, v in arcs.items()})
    # Stop at each outer end to check the path for one group. All
    # matching edges must be traversed exactly once across the groups.
    outer = set(left[::m] + right[m-1::m])
    seen = set()
    for i in range(p):
        u = left[i*m]
        for step in range(m):
            v = (other[u[0]], u[1])
            assert u not in seen and v not in seen and u != v
            seen.update((u, v))
            if step < m-1:
                assert v not in outer
            else:
                assert v == right[i*m+m-1]
            u = arcs[v]
        assert u == left[((i+1) % p)*m]
    assert len(seen) == 2*m*p
    return m


def compositions(n):
    if n == 0:
        yield ()
    for first in range(1, n+1):
        for tail in compositions(n-first):
            yield (first,) + tail


def main():
    total = 0
    for p in range(1, 7):
        hist = Counter(verify(m) for m in pairings(tuple(range(2*p))))
        count = sum(hist.values())
        assert count == prod(range(1, 2*p, 2))
        print(f"{p} intervals, {count} matchings, maximum copies {max(hist)}")
        total += count
    print(f"Matchings checked: {total}")
    count = largest = 0
    for p in range(1, 10):
        for lengths in compositions(p):
            pairs = []
            start = 0
            for t in lengths:
                pairs.extend((2*(start+i)+1, 2*(start+(i+1) % t)) for i in range(t))
                start += t
            m = verify(pairs)
            assert m == prod(lengths)
            largest = max(m, largest)
            count += 1
    assert (count, largest) == (511, 27)
    print(f"Ordered compositions: {count}, maximum copies {largest}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O. The tests use assertions.")
    main()
