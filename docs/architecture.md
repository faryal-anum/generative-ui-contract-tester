# Architecture

## Design goals

1. **Deterministic.** The same spec and config always produce the same
   findings, score and exit code. No model calls, no network, no clock.
2. **Zero dependencies.** Pure Python 3.10+ standard library, so the gate
   can run anywhere an agent pipeline runs.
3. **Feedback-shaped output.** Every finding has a stable rule id, a JSON
   path, a plain-language message and a suggested fix, so findings can be
   fed back to the generating agent for a repair pass.
4. **Configurable contracts.** Allowlists, design tokens and thresholds
   come from JSON config, because every product's contract differs.

## Pipeline

```mermaid
flowchart TD
    A[Spec JSON] --> B[Validator.validate]
    C[Config: allowlists, tokens, thresholds] --> B
    B --> D[Single recursive tree walk]
    D --> E[Rule groups per node]
    E --> F[Findings with rule id + JSON path]
    F --> G[Report: score, grade, counts]
    G --> H[Renderers: text, JSON, Markdown, HTML, SARIF]
    G --> I[Gate: fail-on severity + min score -> exit code]
```

The walker visits each node once and runs the rule groups that apply to it:
structure, accessibility, layout, action safety, design tokens, data
binding and text, and security. Cross-node checks (duplicate ids, focus
order, heading sequence, tree depth and node budget) accumulate small
amounts of context during the same walk, so validation is O(n) in the size
of the tree.

## Scoring

Errors deduct 9 points, warnings 4 and info findings 1, capped at 27 points
per rule. The cap matters: a spec with forty unlabeled buttons should still
surface its one `javascript:` URL in the score, not drown it. Grades map
from the score (A ≥ 95, B ≥ 85, C ≥ 70, D ≥ 50, otherwise F).

## Contrast

`contrast.py` implements the WCAG 2.x relative-luminance formula directly:
sRGB channels are linearized, combined with the 0.2126 / 0.7152 / 0.0722
weights, and the ratio is `(L1 + 0.05) / (L2 + 0.05)`. Large text
(≥ 18 units by default) is held to 3:1; normal text to 4.5:1. Both
thresholds are configurable.

## Extending

- **New component or action types:** add them to `allowed_components` /
  `allowed_actions` in config — no code change needed.
- **New rules:** add an entry to `RULES` in `rules.py`, implement the check
  in the matching `_check_*` method in `validator.py`, and add tests. The
  catalogue test fails if a rule has no summary, and the CLI `rules`
  command picks new rules up automatically.
- **New report formats:** add a renderer function in `report.py` and
  register it in `RENDERERS`.
