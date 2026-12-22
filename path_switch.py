"""Regression test of the v1 special case of repetition on full circles.

Here each path position forms a separate interval. This is a test of
the physical joins, independent of the v2 middle-position grouping.

No matching or permutation is computed. A forward strand starts on path
0 and changes path at every interior position. Its incoming path at i is
(i-1) mod 2. At an interior position the sign is + exactly when this
incoming path lies in the later block. This rule works whichever way
the two incidences inside each block are ordered. At the two terminals
the sign is + if the oriented arrival is the second incidence.
"""
from itertools import product
from random import Random
from collections import Counter
import sys

def configuration(s, bits):
    # Each chord (edge number, path number) has an end in two blocks.
    # Each block lists its two ends from left to right.
    first, last = bits[0], bits[-1]
    blocks = [[((0, first), (0, first ^ 1))]]
    plus = [first == 0]
    for i in range(1, s):
        earlier, out_first = bits[2*i-1 : 2*i+1]
        blocks.append([((i-1+out_first, t), (i-out_first, t))
                       for t in (earlier, earlier ^ 1)])
        plus.append(earlier != (i-1) % 2)
    blocks.append([((s-1, last), (s-1, last ^ 1))])
    plus.append(last != (s-1) % 2)
    return blocks, plus

def check(s, bits, rng):
    blocks, plus = configuration(s, bits)
    p = s + 1
    order = list(range(p))
    rng.shuffle(order)
    # Vary the lengths of the arcs inside and between blocks.
    # Record actual vertex numbers, deleted arcs and matching edges.
    n = 0
    first_end = {}
    chords = []
    deleted = []
    count = 0
    for i in order:
        for copy in range(p) if plus[i] else reversed(range(p)):
            for block in blocks[i]:
                left = n
                n += 1 + (i + copy + count) % 4
                deleted.append((left, n))
                for edge, u in zip(block, (left, n)):
                    label = (copy, *edge)
                    if label in first_end:
                        chords.append((first_end.pop(label), u))
                    else:
                        first_end[label] = u
                count += 1
                n += 1 + (2*i + copy + count) % 3
    assert not first_end and len(chords) == len(deleted) == 2*s*p
    # Expand the undirected graph from scratch, using every surviving
    # original edge. Check degrees, connectivity, and the exact loss.
    adj = [[] for _ in range(n)]
    def add(u, v):
        adj[u].append(v)
        adj[v].append(u)
    cursor = 0
    missing = 0
    for a, b in deleted:
        for u in range(cursor, a):
            add(u, u+1)
        cursor = b
        missing += b-a-1
    for u in range(cursor, n):
        add(u, (u+1) % n)
    for u, v in chords:
        assert 1 < v - u < n-1
        add(u, v)
    prev, u, used = -1, 0, 0
    while True:
        a, b = adj[u]
        assert a != b and (prev == -1 or prev in (a, b))
        prev, u = u, b if a == prev else a
        used += 1
        assert used <= n
        if u == 0:
            break
    assert used == n-missing, (s, bits, order, used, n-missing)
    return used

def main(max_s=8):
    rng = Random(261205627)
    total = Counter()
    for s in range(2, max_s+1):
        for bits in product(range(2), repeat=2*s):
            check(s, bits, rng)
            total[s] += 1
        print('length', s, ':', total[s], 'circles verified', flush=True)
    print('total:', sum(total.values()))

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run without -O. The tests use assertions.")
    main(*map(int, sys.argv[1:]))

