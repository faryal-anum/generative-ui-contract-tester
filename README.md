# Generative UI Contract Tester

**Contract testing for generative UI.** AI agents now emit user interfaces as JSON component trees — the idea behind A2UI (agent-to-user-interface), OpenUI and `DESIGN.md`-style agent instructions. This tool validates those agent-generated UI specs *before* they render, so an inaccessible, unsafe or off-brand screen is caught in CI instead of reaching a user.

It checks the component allowlist, accessibility (labels, WCAG contrast ratio, touch target size, focus order, heading order), layout safety (tree depth, breadth, node budget, overflow risk), unsafe actions (`javascript:` URLs, non-allowlisted domains, destructive or payment actions without confirmation), design-token compliance (colors, spacing, radius, type scale), data-binding safety (bindings must reference declared state, no raw HTML or script injection in text, sensitive state must be masked) and internationalization readiness. Deterministic, offline, zero dependencies, Python 3.10+.

![Generative UI Contract Tester dashboard](assets/dashboard.svg)

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)
[![Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](pyproject.toml)
[![Rules](https://img.shields.io/badge/rules-52-7c3aed)](docs/rules.md)
[![Tests](https://img.shields.io/badge/tests-181%20passing-brightgreen)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

## Why this exists

Generative UI moves the trust boundary: the model decides what the screen contains. A generated tree can quietly include a delete button with no confirmation, grey-on-white text nobody can read, a link to a domain nobody approved, a password bound straight into a label, or colors that ignore the design system. Screenshot testing catches some of this after rendering; a **contract test** catches it from the spec itself, in milliseconds, with a precise rule id and JSON path for every finding — exactly the feedback an agent (or a human reviewer) needs to fix the next generation.

## Quick start

```bash
git clone https://github.com/faryal-anum/generative-ui-contract-tester.git
cd generative-ui-contract-tester

# Validate the premium example spec (passes the gate, score 100)
PYTHONPATH=src python -m generative_ui_contract_tester validate \
  examples/good-finance-dashboard.json \
  --config examples/config.json --tokens examples/design-tokens.json

# Validate the deliberately unsafe spec (fails the gate, exit code 1)
PYTHONPATH=src python -m generative_ui_contract_tester validate \
  examples/bad-generated-screen.json \
  --config examples/config.json --tokens examples/design-tokens.json
echo "exit code: $?"
```

Or install it as a package:

```bash
pip install .
generative-ui-contract-tester validate spec.json --fail-on error --min-score 85
```

## CLI usage

```text
generative-ui-contract-tester validate <spec.json | directory> [options]
generative-ui-contract-tester rules          # print the full rule catalogue

  --format text|json|markdown|html|sarif    report format (SARIF for code scanning)
  --fail-on error|warning|info|never        lowest severity that fails the gate
  --min-score N                             minimum 0-100 score required to pass
  --config config.json                      allowlists, thresholds, tokens
  --tokens design-tokens.json               design token set
  -o, --output report.md                    write the report to a file
```

Exit codes: `0` gate passed, `1` gate failed, `2` usage or IO error — ready to drop into CI as a render gate.

## Python API

```python
import json
from generative_ui_contract_tester import Config, validate_spec
from generative_ui_contract_tester.report import render

config = Config.from_file("examples/config.json")
config.load_tokens_file("examples/design-tokens.json")

spec = json.load(open("examples/good-finance-dashboard.json"))
report = validate_spec(spec, config)

print(report.score, report.grade)          # 100 A
print(report.gate_passes("error", min_score=85))  # True
for finding in report.findings:
    print(finding.rule_id, finding.path, finding.message)

open("report.html", "w").write(render(report, "html"))
```

## What a finding looks like

```text
✗ [ACTION001] $.root.children[5] — javascript: URL is never allowed.
    Fix: Use a typed action instead of a script URL.
✗ [A11Y003] $.root.children[1] — Contrast 1.92:1 is below the 4.5:1 WCAG minimum.
    Fix: Darken the text or lighten the background using token colors.
✗ [ACTION004] $.root.children[3].action — Destructive action runs without a confirmation step.
    Fix: Set requires_confirmation so the user can back out.
```

Every finding carries a stable rule id, severity, category, JSON path into the spec, a plain-language message and a suggested fix — structured enough to feed straight back to the generating agent.

## Scoring and the gate

Each report gets a **0–100 score and an A–F grade**. Errors deduct 9 points, warnings 4, info 1, with deductions capped per rule so one repeated mistake cannot hide every other signal. The gate combines severity and score: `--fail-on error --min-score 85` means "no errors, and quality at least 85" — tune it per product surface.

## Architecture

```mermaid
flowchart LR
    A[AI agent emits<br/>UI spec JSON] --> B[Config<br/>allowlists · tokens · thresholds]
    B --> C[Validator engine<br/>single tree walk]
    C --> D[Structure and<br/>allowlist rules]
    C --> E[Accessibility rules<br/>WCAG contrast · targets]
    C --> F[Action safety<br/>URLs · confirmation]
    C --> G[Design token<br/>compliance]
    C --> H[Binding, i18n and<br/>content rules]
    D & E & F & G & H --> I[Report<br/>score · grade · findings]
    I --> J{Gate<br/>fail-on + min-score}
    J -->|pass| K[Render the UI]
    J -->|fail| L[Block render<br/>feed findings back]
    I --> M[Text · JSON · Markdown<br/>HTML · SARIF reports]
```

## Rule catalogue (52 rules)

| Rule | Severity | Category | Checks |
| --- | --- | --- | --- |
| A11Y001 | error | accessibility | Interactive element has no accessible label |
| A11Y002 | error | accessibility | Image has no alt text |
| A11Y003 | error | accessibility | Text contrast is below the WCAG threshold |
| A11Y004 | warning | accessibility | Touch target is smaller than the minimum |
| A11Y005 | warning | accessibility | Focus order values are duplicated or invalid |
| A11Y006 | warning | accessibility | Heading levels skip a level |
| A11Y007 | warning | accessibility | Font size is below the readable minimum |
| A11Y008 | warning | accessibility | Status is communicated by color alone |
| A11Y009 | info | accessibility | Interactive element declares no role |
| ACTION001 | error | action-safety | javascript: URL in an action or link |
| ACTION002 | error | action-safety | data: or vbscript: URL in an action or link |
| ACTION003 | error | action-safety | External domain is not on the allowlist |
| ACTION004 | error | action-safety | Destructive action has no confirmation step |
| ACTION005 | error | action-safety | Action is missing its type or target |
| ACTION006 | warning | action-safety | Action type is not on the allowlist |
| ACTION007 | warning | action-safety | Link uses plain http instead of https |
| ACTION008 | warning | action-safety | Payment action has no confirmation step |
| BIND001 | error | data-binding | Binding references undeclared state |
| BIND002 | error | data-binding | Raw HTML markup inside a text value |
| BIND003 | error | data-binding | Script-like expression inside text or binding |
| BIND004 | warning | data-binding | Binding expression is not a plain state path |
| BIND005 | error | data-binding | Sensitive state is displayed without masking |
| CONTENT001 | warning | content | Placeholder text left in the generated UI |
| CONTENT002 | warning | content | Text node renders empty |
| CONTENT003 | info | content | Long all-caps text is hard to read |
| I18N001 | warning | i18n | Long hardcoded string has no translation key |
| I18N002 | info | i18n | Text has no translation key |
| I18N003 | info | i18n | Hardcoded currency or date format in text |
| I18N004 | warning | i18n | Physical left/right alignment breaks right-to-left locales |
| LAYOUT001 | error | layout | Component tree is nested too deeply |
| LAYOUT002 | warning | layout | Container has too many direct children |
| LAYOUT003 | error | layout | Component tree has too many nodes |
| LAYOUT004 | warning | layout | Long text in a fixed-width box risks overflow |
| LAYOUT005 | error | layout | Dimension is zero, negative or not a number |
| LAYOUT006 | warning | layout | Absolute positioning can break on other screens |
| SEC001 | error | security | Inline event-handler string in props |
| SEC002 | error | security | WebView loads a URL outside the domain allowlist |
| SEC003 | warning | security | Sensitive input is not masked |
| SEC004 | warning | security | External image loads from a non-allowlisted domain |
| STRUCT001 | error | structure | Spec has no root component tree |
| STRUCT002 | error | structure | Component type is not on the allowlist |
| STRUCT003 | warning | structure | Node is missing a stable id |
| STRUCT004 | error | structure | Duplicate node id in the tree |
| STRUCT005 | error | structure | Node or children value has the wrong shape |
| STRUCT006 | warning | structure | Unsupported or missing spec_version |
| STRUCT007 | warning | structure | Root is not a Screen or Page |
| STRUCT008 | warning | structure | Container renders with no children |
| TOKEN001 | warning | design-tokens | Color does not come from the token set |
| TOKEN002 | warning | design-tokens | Spacing value is off the token scale |
| TOKEN003 | warning | design-tokens | Corner radius is off the token scale |
| TOKEN004 | warning | design-tokens | Font size is off the type scale |
| TOKEN005 | warning | design-tokens | Font family is not in the token set |

Full explanations, examples and tuning guidance: [docs/rules.md](docs/rules.md). Spec format: [docs/spec-format.md](docs/spec-format.md). Design notes: [docs/architecture.md](docs/architecture.md).

## Examples

| File | What it shows |
| --- | --- |
| `examples/good-finance-dashboard.json` | A premium finance dashboard spec that passes every rule (score 100) |
| `examples/bad-generated-screen.json` | A deliberately unsafe generated screen that fails the gate |
| `examples/design-tokens.json` | Color, spacing, radius and type-scale tokens |
| `examples/config.json` | Domain allowlist and thresholds |
| `examples/demo.py` | The Python API end to end |
| `examples/output/` | Generated Markdown, HTML and JSON reports from real runs |

Brand names in the examples are invented for illustration.

## Tests

181 tests, runnable with the standard library alone (also pytest-compatible):

```bash
PYTHONPATH=src:tests python -m unittest discover -s tests
```

## Honest limitations

- This is a **spec-level** contract test. It does not render pixels, so it cannot catch visual overlap that only appears at a specific viewport, animation problems, or copy that is grammatically wrong.
- Contrast is computed from the foreground/background pair declared on a node. If a renderer inherits backgrounds from ancestors, declare the effective pair on the text node (or extend the walker) for exact results.
- Token compliance is exact-value matching against the token set you provide; it does not resolve token aliases or theme variants yet.
- The binding checks are conservative by design: plain state paths only. If your renderer supports richer expressions, whitelist them deliberately rather than evaluating generated code.
- Accessibility rules cover the automatable subset of WCAG. They complement, and do not replace, testing with real assistive technology.

## Author

**Faryal Anum — Software Engineer and Graphic Designer**

## License

MIT — see [LICENSE](LICENSE).
