# The exponent of the second-cycle gap

[Paper](main.pdf) · [TeX](main.tex) · [Verification log](checks.log) · [Lean](Repetition.lean)

Mack Grenfell · 22 December 2026 · Preprint

Given a Hamilton cycle in a simple graph on n vertices with minimum degree at least three, how many vertices must be missed by a different cycle? The largest possible minimum loss has limiting exponent 1/2. The upper bound is √n times 2 raised to O(log n / log log n). A constant times √n is still open.

The [lower construction](https://github.com/macklpgr/second-cycle-gap/releases/tag/v2) supplies the other direction. The new proof orders intervals on the circle and uses repeated patterns of chords to get a connected switch.

## Verification

The Python checks test small uncontracted circles and matchings. The Lean file formalises the layer and permutation bookkeeping in the repetition lemma under the stated permutation assumptions. The graph, entropy and asymptotic arguments are written proofs. Gemini Neon reviewed earlier drafts.

Use Python 3.10 or later with assertions enabled and Lean 4.24.0 with the standard library. Run from this directory.

```sh
python3 -B path_switch.py
python3 -B replicas.py
lean -j1 Repetition.lean
shasum -a 256 -c SHA256SUMS
```

Compile main.tex twice with pdfLaTeX. The PDF and log are included.

## Provenance

Mack Grenfell directed this work. OpenAI Codex developed the arguments, wrote the paper and prepared the code. No human mathematical review, external peer review or priority is claimed.
