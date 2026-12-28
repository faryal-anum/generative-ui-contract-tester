# UI Spec Format

The tester validates a JSON document describing one generated screen. The
shape deliberately mirrors agent-to-user-interface (A2UI) and OpenUI style
component trees, while staying renderer-agnostic.

```json
{
  "spec_version": "1.0",
  "id": "novapay-home",
  "title": "Home dashboard",
  "state": {
    "user": { "type": "object" },
    "account": { "type": "object" }
  },
  "root": {
    "type": "Screen",
    "id": "screen-home",
    "props": { "title": "Home" },
    "children": [
      {
        "type": "Button",
        "id": "btn-send",
        "props": {
          "label": "Send money",
          "role": "button",
          "focus_order": 1,
          "style": { "width": 160, "height": 52, "border_radius": 16,
                     "color": "#ffffff", "background": "#1d4ed8",
                     "font_size": 16, "font_family": "Inter" }
        },
        "action": { "type": "navigate", "target": "/send" }
      },
      {
        "type": "Text",
        "id": "balance",
        "binding": "account.balance",
        "props": { "text": "Balance", "text_key": "home.balance" }
      }
    ]
  }
}
```

## Fields

| Field | Meaning |
| --- | --- |
| `spec_version` | Format version. Supported: `1.0`, `1.1`. |
| `id`, `title` | Identity used in reports. |
| `state` | Declared state keys. Bindings may only reference these. |
| `root` | The component tree. Expected to be a `Screen` or `Page`. |

## Node fields

| Field | Meaning |
| --- | --- |
| `type` | Component type; must be on the allowlist (see config). |
| `id` | Stable, unique node id. Required for diffs, tests and analytics. |
| `props` | Component properties: `label`, `alt`, `text`, `text_key`, `role`, `focus_order`, `status`/`status_text`, `href`, `src`, `input_type`, `masked`, `align`, and a `style` object. |
| `props.style` | `color`, `background`, `font_size`, `font_family`, `padding`, `margin`, `gap`, `border_radius`, `width`, `height`, `position`. Token rules check these values. |
| `binding` | A plain state path such as `user.name` or `items[0]`. Expressions are rejected. |
| `action` | A typed action object: `type` plus `target`/`url`/`route`, and `requires_confirmation` for destructive or payment actions. |
| `children` | Array of child nodes. |

## Adapting other formats

If your agent emits a different dialect, map it into this shape at the
boundary — the mapping is usually a rename of `component` → `type`,
`properties` → `props` and `onPress` → `action`. Keeping one canonical
contract shape is what makes the rule set reusable across generators.
