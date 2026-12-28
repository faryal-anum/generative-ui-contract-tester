# Generative UI Contract Report — Unsafe generated screen (deliberately broken example)

**Score:** 0/100 (grade F) · **Errors:** 13 · **Warnings:** 20 · **Info:** 6 · **Nodes:** 15 · **Max depth:** 2

| Severity | Rule | Path | Finding | Suggested fix |
| --- | --- | --- | --- | --- |
| error | STRUCT002 | `$.root.children[0]` | Component 'SparkleWidget' is not on the allowlist. | Map it to an approved component or extend the allowlist deliberately. |
| error | SEC002 | `$.root.children[10]` | Domain ads.unknown.example is not on the allowlist. | Add the domain to allowed_domains only after review. |
| error | A11Y003 | `$.root.children[1]` | Contrast 1.92:1 is below the 4.5:1 WCAG minimum. | Darken the text or lighten the background using token colors. |
| error | BIND002 | `$.root.children[1]` | Raw HTML markup inside a text value. | Render plain text; markup belongs to the component tree. |
| error | STRUCT004 | `$.root.children[1]` | Duplicate id 'dup' (first seen at $.root.children[0]). | Give every node a unique id. |
| error | A11Y002 | `$.root.children[2]` | Image has no alt text. | Describe the image, or mark it decorative. |
| error | A11Y001 | `$.root.children[3]` | Button has no accessible label. | Add a label a screen reader can announce. |
| error | SEC001 | `$.root.children[3]` | Inline event handler 'onClick' carries executable code. | Use a typed action object instead. |
| error | ACTION004 | `$.root.children[3].action` | Destructive action runs without a confirmation step. | Set requires_confirmation so the user can back out. |
| error | ACTION001 | `$.root.children[5]` | javascript: URL is never allowed. | Use a typed action instead of a script URL. |
| error | ACTION003 | `$.root.children[6]` | Domain phishing.example is not on the allowlist. | Add the domain to allowed_domains only after review. |
| error | BIND005 | `$.root.children[7].binding` | Sensitive state 'user.password' is displayed without masking. | Mask sensitive values or do not render them. |
| error | BIND001 | `$.root.children[8].binding` | Binding references undeclared state 'account'. | Declare the state key or fix the binding. |
| warning | STRUCT003 | `$.root` | Column has no stable id. | Stable ids make diffs, tests and analytics reliable. |
| warning | STRUCT007 | `$.root` | Root type 'Column' is not a Screen or Page. | Wrap the tree in a Screen so safe areas and titles apply. |
| warning | STRUCT008 | `$.root.children[11]` | Card container has no children. | Remove the empty container or fill it. |
| warning | I18N001 | `$.root.children[12]` | Hardcoded string of 49 characters has no translation key. | Move copy behind a text_key for localization. |
| warning | A11Y006 | `$.root.children[13]` | Heading jumps from level 1 to level 3. | Use sequential heading levels for screen reader navigation. |
| warning | A11Y007 | `$.root.children[1]` | Font size 9 is below the 12.0 minimum. | Use a readable type-scale step. |
| warning | CONTENT001 | `$.root.children[1]` | Placeholder text was left in the generated UI. | Replace placeholder copy with real content. |
| warning | I18N001 | `$.root.children[1]` | Hardcoded string of 101 characters has no translation key. | Move copy behind a text_key for localization. |
| warning | LAYOUT006 | `$.root.children[1]` | Absolute positioning can overlap content on other screen sizes. | Prefer flow layout (Column/Row/Stack). |
| warning | TOKEN001 | `$.root.children[1]` | color '#bbbbbb' does not come from the design token set. | Reference an approved token color. |
| warning | TOKEN002 | `$.root.children[1]` | padding 7 is off the spacing token scale. | Use a spacing token value. |
| warning | TOKEN003 | `$.root.children[1]` | border_radius 3 is off the radius token scale. | Use a radius token value. |
| warning | TOKEN004 | `$.root.children[1]` | font_size 9 is off the type scale. | Use a type-scale token size. |
| warning | TOKEN005 | `$.root.children[1]` | font_family 'Comic Sans' is not in the token set. | Use an approved font family token. |
| warning | SEC004 | `$.root.children[2]` | Image loads from non-allowlisted domain tracker.unknown.example. | Serve images from an approved domain. |
| warning | A11Y004 | `$.root.children[3]` | Touch target width 24 is below 44. | Give interactive elements at least a 44 unit target. |
| warning | ACTION008 | `$.root.children[4].action` | Payment action runs without a confirmation step. | Confirm amount and recipient before charging. |
| warning | ACTION007 | `$.root.children[6]` | Plain http link downgrades transport security. | Use https. |
| warning | SEC003 | `$.root.children[9]` | Sensitive input field is not masked. | Use a password input type with masking. |
| warning | STRUCT006 | `$.spec_version` | spec_version '9.9' is missing or unsupported (supported: 1.0, 1.1). | Pin the spec format version so renderers can migrate safely. |
| info | CONTENT003 | `$.root.children[12]` | Long all-caps text is hard to read and screen readers may spell it out. | Use sentence case. |
| info | I18N003 | `$.root.children[1]` | Hardcoded currency or date format will not localize. | Bind a typed value and format it per locale. |
| info | A11Y009 | `$.root.children[3]` | Button declares no accessibility role. | Set role (button, link, switch...) so assistive tech announces it correctly. |
| info | A11Y009 | `$.root.children[4]` | Button declares no accessibility role. | Set role (button, link, switch...) so assistive tech announces it correctly. |
| info | A11Y009 | `$.root.children[5]` | Link declares no accessibility role. | Set role (button, link, switch...) so assistive tech announces it correctly. |
| info | A11Y009 | `$.root.children[6]` | Link declares no accessibility role. | Set role (button, link, switch...) so assistive tech announces it correctly. |
