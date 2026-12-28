# Rule Reference

52 rules in nine groups. Severities: **error** blocks the default gate,
**warning** should be fixed before release, **info** is advisory. Run
`generative-ui-contract-tester rules` for the same catalogue from the CLI.

## Structure

| Rule | Severity | Checks |
| --- | --- | --- |
| STRUCT001 | error | Spec has no root component tree |
| STRUCT002 | error | Component type is not on the allowlist |
| STRUCT003 | warning | Node is missing a stable id |
| STRUCT004 | error | Duplicate node id in the tree |
| STRUCT005 | error | Node or children value has the wrong shape |
| STRUCT006 | warning | Unsupported or missing spec_version |
| STRUCT007 | warning | Root is not a Screen or Page |
| STRUCT008 | warning | Container renders with no children |

## Accessibility

| Rule | Severity | Checks |
| --- | --- | --- |
| A11Y001 | error | Interactive element has no accessible label |
| A11Y002 | error | Image has no alt text |
| A11Y003 | error | Text contrast is below the WCAG threshold |
| A11Y004 | warning | Touch target is smaller than the minimum |
| A11Y005 | warning | Focus order values are duplicated or invalid |
| A11Y006 | warning | Heading levels skip a level |
| A11Y007 | warning | Font size is below the readable minimum |
| A11Y008 | warning | Status is communicated by color alone |
| A11Y009 | info | Interactive element declares no role |

## Layout safety

| Rule | Severity | Checks |
| --- | --- | --- |
| LAYOUT001 | error | Component tree is nested too deeply |
| LAYOUT002 | warning | Container has too many direct children |
| LAYOUT003 | error | Component tree has too many nodes |
| LAYOUT004 | warning | Long text in a fixed-width box risks overflow |
| LAYOUT005 | error | Dimension is zero, negative or not a number |
| LAYOUT006 | warning | Absolute positioning can break on other screens |

## Action safety

| Rule | Severity | Checks |
| --- | --- | --- |
| ACTION001 | error | javascript: URL in an action or link |
| ACTION002 | error | data: or vbscript: URL in an action or link |
| ACTION003 | error | External domain is not on the allowlist |
| ACTION004 | error | Destructive action has no confirmation step |
| ACTION005 | error | Action is missing its type or target |
| ACTION006 | warning | Action type is not on the allowlist |
| ACTION007 | warning | Link uses plain http instead of https |
| ACTION008 | warning | Payment action has no confirmation step |

## Design tokens

| Rule | Severity | Checks |
| --- | --- | --- |
| TOKEN001 | warning | Color does not come from the token set |
| TOKEN002 | warning | Spacing value is off the token scale |
| TOKEN003 | warning | Corner radius is off the token scale |
| TOKEN004 | warning | Font size is off the type scale |
| TOKEN005 | warning | Font family is not in the token set |

## Data binding

| Rule | Severity | Checks |
| --- | --- | --- |
| BIND001 | error | Binding references undeclared state |
| BIND002 | error | Raw HTML markup inside a text value |
| BIND003 | error | Script-like expression inside text or binding |
| BIND004 | warning | Binding expression is not a plain state path |
| BIND005 | error | Sensitive state is displayed without masking |

## Internationalization

| Rule | Severity | Checks |
| --- | --- | --- |
| I18N001 | warning | Long hardcoded string has no translation key |
| I18N002 | info | Text has no translation key |
| I18N003 | info | Hardcoded currency or date format in text |
| I18N004 | warning | Physical left/right alignment breaks right-to-left locales |

## Content quality

| Rule | Severity | Checks |
| --- | --- | --- |
| CONTENT001 | warning | Placeholder text left in the generated UI |
| CONTENT002 | warning | Text node renders empty |
| CONTENT003 | info | Long all-caps text is hard to read |

## Security

| Rule | Severity | Checks |
| --- | --- | --- |
| SEC001 | error | Inline event-handler string in props |
| SEC002 | error | WebView loads a URL outside the domain allowlist |
| SEC003 | warning | Sensitive input is not masked |
| SEC004 | warning | External image loads from a non-allowlisted domain |

## Tuning

Thresholds live in the JSON config: `max_depth`, `max_breadth`, `max_nodes`,
`min_touch_target`, `min_font_size`, `min_contrast`, `min_contrast_large`,
`large_text_size`, `long_string_chars`, `overflow_chars`, `require_i18n_keys`,
plus `allowed_components`, `allowed_actions`, `allowed_domains` and a `tokens`
object (or a separate `--tokens` file). Token rules only activate when a token
set is provided, so the tester is useful before a design system is formalized.
