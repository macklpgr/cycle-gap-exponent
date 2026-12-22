# The exponent of the second-cycle gap

Mack Grenfell · 22 December 2026 · Preprint v2 · AI-generated

[Paper](main.pdf) · [TeX](main.tex) · [Finite checks](checks.log) · [Lean](Repetition.lean) · [Citation](CITATION.cff)

Fix a Hamilton cycle $C$ in a simple $n$-vertex graph of minimum degree at least three. The gap is the number of vertices missed by a longest cycle different from $C$. Cycles are distinguished by undirected edge sets, so a second Hamilton cycle gives gap zero. Let $f(n)$ be the largest gap over all such graphs and choices of $C$.

$$
(1/\sqrt{3}-o(1))\sqrt n \le f(n) \le \sqrt n\,2^{O((\log n)^{47/48})}.
$$

The [lower construction, Theorem 1](https://github.com/macklpgr/second-cycle-gap/releases/tag/v2) applies at every sufficiently large order. Together the bounds give limiting exponent $1/2$. Whether $f(n)/\sqrt n$ stays bounded remains unresolved here.

## What changed in v2

[Version 1](https://github.com/macklpgr/cycle-gap-exponent/releases/tag/v1) had $O(\log n/\log\log n)$ in the exponent of the factor above $\sqrt n$. Version 2 reduces this to $O((\log n)^{47/48})$.

The new argument splits a pair of paths at one position. At most nine groups of blocks remain, so the number of exposed ends is bounded independently of path length. Signed copies of the same pairing give one cycle. A recursive choice of labels controls the probability of each consecutive pair. This lets the walk argument use an average error over label pairs. Section 3 adapts the entropy method of [Gishboliner and Li](https://arxiv.org/abs/2609.20726v3) and proves the parameter estimates used here.

## What the checks cover

| File | Coverage |
| --- | --- |
| [Repetition.lean](Repetition.lean) | Given a list of positive circuit lengths summing to at most nine and a return period from the list for each group, the product is at most 27 and returns every group. The file also proves layer coverage, the outer-end implication for either sign, a position-index implication for crossing the middle, and arithmetic in Lemma 5. See the [axiom report](axioms.txt). |
| [midpoint.py](midpoint.py) | 81,904 configurations of lengths 2 through 10, varying the two incidence signs, starting direction, interior block orders and split. Checks for closed components and expands the switches. Also tests 70,072 mixed repetitions, including 52,014 with unequal path lengths. |
| [replicas.py](replicas.py) | All 11,464 perfect matchings on one to six pairs of ends. Also one example for each of the 511 ordered compositions of 1 through 9. Uses the product of circuit lengths, as in Lemma 3. |
| [path_switch.py](path_switch.py) | The earlier one-interval-per-position case on 87,376 uncontracted circles of path lengths 2 through 8, with seeded group orders. |
| [transport.py](transport.py) | Exact rational tests of the two transport directions, mass errors and two-step propagation in Lemma 10. Covers 520 inputs and 8,434 three-label words, including empty labels and discarded rows. |

The graph interpretation of the Lean hypotheses, the full middle-position and random-word arguments, the entropy bounds, parity reduction and asymptotics are written proofs. The tests supply no assumption of the theorem. The separate lower construction is cited and is outside this replay.

## Replay

Use Python 3.10 or later with assertions enabled, Lean 4.24.0 with Std, and pdfLaTeX with Palatino and TikZ. Run from this directory. Check the supplied files before rebuilding the PDF.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B path_switch.py
python3 -B replicas.py
python3 -B midpoint.py
python3 -B transport.py
lean -j1 Repetition.lean
```

Compare standard output with [checks.log](checks.log) and [axioms.txt](axioms.txt). The paper is self-contained TeX. To build a separate reading copy, run

```sh
mkdir -p build
pdflatex -no-shell-escape -halt-on-error -output-directory=build main.tex
pdflatex -no-shell-escape -halt-on-error -output-directory=build main.tex
```

## Provenance

Mack Grenfell directed this work. OpenAI Codex developed the upper-bound argument, wrote the paper and prepared the code. Gemini Neon reviewed earlier arguments. No human mathematical verification, peer review or priority is claimed.
