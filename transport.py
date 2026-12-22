"""Exact small tests of the substochastic estimates in Lemma 10.

Use the uniform edge law, normalized on the whole graph. The examples
test both directions, empty labels, discarded rows and propagation.
They do not test the asymptotic density threshold.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def norm(v, w):
    return sum(abs(x-y) for x, y in zip(v, w, strict=True))


def transition(edges, left, right, i, j, r, D, stats):
    """Return both target measures, retained row supports and the error."""
    size = len(edges)
    dx = Counter(x for x, y in edges)
    dy = Counter(y for x, y in edges)
    mu = [F(r*dx[x], size) if label == i else F(0) for x, label in enumerate(left)]
    nu = [F(r*dy[y], size) if label == j else F(0) for y, label in enumerate(right)]
    rows = [[] for _ in left]
    cols = Counter()
    low = 0
    for x, y in edges:
        if left[x] == i and right[y] == j:
            rows[x].append(y)
            cols[y] += 1
            low += dx[x] < D
    a = sum(abs(F(len(row), size) - mu[x]/(r*r)) for x, row in enumerate(rows))
    b = sum(abs(F(cols[y], size) - nu[y]/(r*r)) for y in range(len(right)))
    for x, row in enumerate(rows):
        if 2*r*len(row) < D:
            if row:
                stats["discarded high" if dx[x] >= D else "discarded low"] += 1
            row.clear()
    err = norm(apply(mu, rows, len(nu)), nu)
    assert err <= r*r*(a + b + F(low, size))
    stats["directions"] += 1
    return mu, nu, rows, err, a


def apply(mass, rows, length):
    out = [F(0)]*length
    for amount, targets in zip(mass, rows, strict=True):
        for y in targets:
            out[y] += amount/len(targets)
    return out


def check(edges, left, right, r, D, stats):
    steps = {}
    costs = {}
    reverse = [(y, x) for x, y in edges]
    pairs = list(product(range(r), repeat=2))
    for i, j in pairs:
        f = transition(edges, left, right, i, j, r, D, stats)
        g = transition(reverse, right, left, j, i, r, D, stats)
        assert f[0] == g[1] and f[1] == g[0]
        steps[0, i, j], steps[1, j, i] = f, g
        cost = f[3] + g[3] + abs(sum(f[0])-1) + abs(sum(f[1])-1)
        costs[0, i, j] = costs[1, j, i] = cost
    for side in (0, 1):
        mass_error = sum(abs(sum(steps[side, 0, j][1])-1) for j in range(r))
        assert mass_error <= r*sum(steps[side, i, j][4] for i, j in pairs)
        # Propagate every three-label word, including impossible words.
        for i, j, l in product(range(r), repeat=3):
            first, second = (side, i, j), (1-side, j, l)
            mu, nu, rows, e, _ = steps[first]
            mid, end, back, f, _ = steps[second]
            assert nu == mid
            result = apply(apply(mu, rows, len(nu)), back, len(end))
            assert norm(result, end) <= e+f
            cost = costs[first] + costs[second]
            assert abs(sum(result)-1) <= cost
            if cost < F(1, 4):
                assert sum(result) > F(3, 4)
                stats["low cost"] += 1
            stats["words"] += 1
    stats["inputs"] += 1


def main():
    stats = Counter()
    labels = (0, 0, 1)
    for mask in range(1, 1 << 9):
        edges = [divmod(i, 3) for i in range(9) if mask >> i & 1]
        check(edges, labels, labels[::-1], 2, 2, stats)
    print("All 511 nonempty 3 by 3 edge sets, fixed two-label partitions")
    square = list(product(range(6), repeat=2))
    for edges in (square, [(x, y) for x, y in square if x != y],
                  [(x, y) for x, y in square if x+y < 6]):
        for r, left, right in ((2, (0,)*3+(1,)*3, (0,)*3+(1,)*3),
                               (2, (0,)*5+(1,), (0,)+(1,)*5),
                               (3, (0,)*3+(2,)*3, (0, 1, 1, 1, 1, 2))):
            check(edges, left, right, r, 5, stats)
    for key in ("inputs", "directions", "discarded high", "discarded low",
                "words", "low cost"):
        assert stats[key] > 0
        print(f"{key}: {stats[key]}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O. The tests use assertions.")
    main()
