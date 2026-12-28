"""Validation engine: walks a generated UI spec and applies every rule."""
from __future__ import annotations

import re
from urllib.parse import urlparse

from .config import INTERACTIVE, Config
from .contrast import contrast_ratio, normalize_color
from .models import Finding, Report
from .rules import RULES

CONTAINERS = {"Screen", "Page", "Column", "Row", "Stack", "Card", "Section",
              "List", "Form", "Dialog", "TabBar", "AppBar", "Table"}
DESTRUCTIVE = {"delete", "remove", "destroy", "wipe", "cancel_subscription"}
SENSITIVE_WORDS = ("password", "token", "secret", "otp", "pin", "card_number", "cvv")
_HTML_RE = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>")
_SCRIPT_RE = re.compile(r"(?i)\b(eval|function\s*\(|=>|document\.|window\.|__proto__|constructor\s*\()")
_PLACEHOLDER_RE = re.compile(r"(?i)\b(lorem ipsum|todo|tbd|placeholder|xxx+|sample text)\b")
_CURRENCY_RE = re.compile(r"[$€£¥]\s?\d{1,3}(,\d{3})*(\.\d{2})?\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b")
_PATH_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*|\[\d+\])*$")
_HANDLER_KEYS = {"onclick", "onpress", "onchange", "onsubmit", "onload", "onerror"}


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class Validator:
    def __init__(self, config: Config | None = None):
        self.config = config or Config()

    # -- helpers ---------------------------------------------------------
    def _add(self, report: Report, rule_id: str, path: str, message: str,
             suggestion: str = "", component: str = "") -> None:
        severity, category, _ = RULES[rule_id]
        report.findings.append(Finding(rule_id, severity, category, path,
                                       message, suggestion, component))

    def _domain_allowed(self, url: str) -> bool:
        host = (urlparse(url).hostname or "").lower()
        return any(host == d or host.endswith("." + d) for d in self.config.allowed_domains)

    # -- main entry ------------------------------------------------------
    def validate(self, spec: object, source: str = "") -> Report:
        cfg = self.config
        if not isinstance(spec, dict):
            report = Report(spec_id="unknown", title="", source=source)
            self._add(report, "STRUCT005", "$", "Spec must be a JSON object.",
                      "Emit an object with spec_version, state and root.")
            return report
        report = Report(spec_id=str(spec.get("id", "unnamed")),
                        title=str(spec.get("title", "")), source=source)
        version = spec.get("spec_version")
        if version is None or str(version) not in cfg.supported_spec_versions:
            self._add(report, "STRUCT006", "$.spec_version",
                      f"spec_version {version!r} is missing or unsupported "
                      f"(supported: {', '.join(cfg.supported_spec_versions)}).",
                      "Pin the spec format version so renderers can migrate safely.")
        root = spec.get("root")
        if root is None:
            self._add(report, "STRUCT001", "$.root", "Spec has no root component tree.",
                      "Add a root Screen node.")
            return report
        state = spec.get("state") or {}
        declared = set(state.keys()) if isinstance(state, dict) else set(state)
        ctx = {"ids": {}, "focus": {}, "headings": [], "declared": declared}
        if isinstance(root, dict) and root.get("type") not in ("Screen", "Page"):
            self._add(report, "STRUCT007", "$.root",
                      f"Root type {root.get('type')!r} is not a Screen or Page.",
                      "Wrap the tree in a Screen so safe areas and titles apply.",
                      str(root.get("type", "")))
        self._walk(report, root, "$.root", 1, ctx)
        if report.node_count > cfg.max_nodes:
            self._add(report, "LAYOUT003", "$.root",
                      f"Tree has {report.node_count} nodes, over the {cfg.max_nodes} budget.",
                      "Paginate or virtualize long lists instead of emitting every row.")
        if report.max_depth > cfg.max_depth:
            self._add(report, "LAYOUT001", "$.root",
                      f"Tree nests {report.max_depth} levels deep, over the {cfg.max_depth} limit.",
                      "Flatten wrapper containers; deep trees slow layout and confuse focus order.")
        # Heading order (A11Y006)
        previous = 0
        for level, path in ctx["headings"]:
            if previous and level > previous + 1:
                self._add(report, "A11Y006", path,
                          f"Heading jumps from level {previous} to level {level}.",
                          "Use sequential heading levels for screen reader navigation.")
            previous = level
        report.findings.sort(key=lambda f: (-f.severity.rank, f.path, f.rule_id))
        return report

    # -- tree walk -------------------------------------------------------
    def _walk(self, report: Report, node: object, path: str, depth: int, ctx: dict) -> None:
        cfg = self.config
        if not isinstance(node, dict):
            self._add(report, "STRUCT005", path, "Node is not an object.",
                      "Every node needs type, id, props and children.")
            return
        report.node_count += 1
        report.max_depth = max(report.max_depth, depth)
        node_type = node.get("type")
        props = node.get("props") if isinstance(node.get("props"), dict) else {}
        style = props.get("style") if isinstance(props.get("style"), dict) else {}
        children = node.get("children", [])

        if not isinstance(node_type, str) or not node_type:
            self._add(report, "STRUCT005", path, "Node has no component type.")
            node_type = ""
        elif node_type not in cfg.allowed_components:
            self._add(report, "STRUCT002", path,
                      f"Component {node_type!r} is not on the allowlist.",
                      "Map it to an approved component or extend the allowlist deliberately.",
                      node_type)

        node_id = node.get("id")
        if not node_id:
            self._add(report, "STRUCT003", path, f"{node_type or 'Node'} has no stable id.",
                      "Stable ids make diffs, tests and analytics reliable.", node_type)
        elif node_id in ctx["ids"]:
            self._add(report, "STRUCT004", path,
                      f"Duplicate id {node_id!r} (first seen at {ctx['ids'][node_id]}).",
                      "Give every node a unique id.", node_type)
        else:
            ctx["ids"][node_id] = path

        if not isinstance(children, list):
            self._add(report, "STRUCT005", f"{path}.children", "children must be an array.", "", node_type)
            children = []
        if node_type in CONTAINERS and not children:
            self._add(report, "STRUCT008", path, f"{node_type} container has no children.",
                      "Remove the empty container or fill it.", node_type)
        if len(children) > cfg.max_breadth:
            self._add(report, "LAYOUT002", path,
                      f"Container has {len(children)} direct children, over the {cfg.max_breadth} limit.",
                      "Group items into sections or a virtualized list.", node_type)

        self._check_accessibility(report, node, node_type, props, style, path, ctx)
        self._check_layout(report, node_type, props, style, path)
        self._check_action(report, node, node_type, props, path)
        self._check_tokens(report, node_type, style, path)
        self._check_binding_and_text(report, node, node_type, props, path, ctx)
        self._check_security(report, node_type, props, path)

        for index, child in enumerate(children):
            self._walk(report, child, f"{path}.children[{index}]", depth + 1, ctx)

    # -- rule groups -----------------------------------------------------
    def _check_accessibility(self, report, node, node_type, props, style, path, ctx):
        cfg = self.config
        label = props.get("label") or props.get("accessibility_label") or props.get("text")
        if node_type in INTERACTIVE and not (isinstance(label, str) and label.strip()):
            self._add(report, "A11Y001", path, f"{node_type} has no accessible label.",
                      "Add a label a screen reader can announce.", node_type)
        if node_type in INTERACTIVE and not props.get("role"):
            self._add(report, "A11Y009", path, f"{node_type} declares no accessibility role.",
                      "Set role (button, link, switch...) so assistive tech announces it correctly.",
                      node_type)
        if node_type == "Image" and not (isinstance(props.get("alt"), str) and props["alt"].strip()):
            if not props.get("decorative"):
                self._add(report, "A11Y002", path, "Image has no alt text.",
                          "Describe the image, or mark it decorative.", node_type)
        if node_type == "Heading":
            level = props.get("level", 1)
            if _is_number(level):
                ctx["headings"].append((int(level), path))
        foreground = style.get("color") or props.get("color")
        background = style.get("background") or style.get("background_color") or props.get("background")
        font_size = style.get("font_size") or props.get("font_size")
        if foreground and background:
            ratio = contrast_ratio(foreground, background)
            if ratio is not None:
                large = _is_number(font_size) and font_size >= cfg.large_text_size
                minimum = cfg.min_contrast_large if large else cfg.min_contrast
                if ratio < minimum:
                    self._add(report, "A11Y003", path,
                              f"Contrast {ratio:.2f}:1 is below the {minimum}:1 WCAG minimum.",
                              "Darken the text or lighten the background using token colors.",
                              node_type)
        if _is_number(font_size) and font_size < cfg.min_font_size:
            self._add(report, "A11Y007", path,
                      f"Font size {font_size} is below the {cfg.min_font_size} minimum.",
                      "Use a readable type-scale step.", node_type)
        if node_type in INTERACTIVE:
            for dim in ("width", "height"):
                value = style.get(dim, props.get(dim))
                if _is_number(value) and value < cfg.min_touch_target:
                    self._add(report, "A11Y004", path,
                              f"Touch target {dim} {value} is below {cfg.min_touch_target}.",
                              "Give interactive elements at least a 44 unit target.", node_type)
                    break
        focus = props.get("focus_order")
        if focus is not None:
            if not _is_number(focus) or focus <= 0 or int(focus) in ctx["focus"]:
                self._add(report, "A11Y005", path,
                          f"focus_order {focus!r} is duplicated or invalid.",
                          "Focus order values must be unique positive numbers.", node_type)
            else:
                ctx["focus"][int(focus)] = path
        if props.get("status") and not (props.get("status_text") or props.get("label")):
            self._add(report, "A11Y008", path,
                      "Status is shown by color alone with no text equivalent.",
                      "Pair status color with a text label or icon.", node_type)

    def _check_layout(self, report, node_type, props, style, path):
        for dim in ("width", "height"):
            value = style.get(dim, props.get(dim))
            if value is not None and (not _is_number(value) or value <= 0):
                self._add(report, "LAYOUT005", path,
                          f"{dim} {value!r} is not a positive number.",
                          "Use positive numeric dimensions.", node_type)
        text = props.get("text")
        width = style.get("width", props.get("width"))
        if isinstance(text, str) and len(text) > self.config.overflow_chars:
            if _is_number(width) or props.get("max_lines") == 1:
                self._add(report, "LAYOUT004", path,
                          f"Text of {len(text)} characters in a constrained box risks overflow.",
                          "Allow wrapping or shorten the copy.", node_type)
        if style.get("position") == "absolute" or props.get("position") == "absolute":
            self._add(report, "LAYOUT006", path,
                      "Absolute positioning can overlap content on other screen sizes.",
                      "Prefer flow layout (Column/Row/Stack).", node_type)

    def _check_url(self, report, url, path, node_type, rule_external="ACTION003"):
        if not isinstance(url, str) or not url.strip():
            return
        lowered = url.strip().lower()
        if lowered.startswith("javascript:"):
            self._add(report, "ACTION001", path, "javascript: URL is never allowed.",
                      "Use a typed action instead of a script URL.", node_type)
        elif lowered.startswith(("data:", "vbscript:")):
            self._add(report, "ACTION002", path, f"{lowered.split(':')[0]}: URL is not allowed.",
                      "Link to an approved https destination.", node_type)
        elif lowered.startswith("http://"):
            self._add(report, "ACTION007", path, "Plain http link downgrades transport security.",
                      "Use https.", node_type)
            if not self._domain_allowed(url):
                self._add(report, rule_external, path,
                          f"Domain {urlparse(url).hostname} is not on the allowlist.",
                          "Add the domain to allowed_domains only after review.", node_type)
        elif lowered.startswith("https://") and not self._domain_allowed(url):
            self._add(report, rule_external, path,
                      f"Domain {urlparse(url).hostname} is not on the allowlist.",
                      "Add the domain to allowed_domains only after review.", node_type)

    def _check_action(self, report, node, node_type, props, path):
        action = node.get("action") or props.get("action")
        if isinstance(action, dict):
            action_type = action.get("type")
            if not action_type:
                self._add(report, "ACTION005", f"{path}.action", "Action has no type.",
                          "Give the action a typed intent.", node_type)
            else:
                if action_type not in self.config.allowed_actions and action_type not in DESTRUCTIVE:
                    self._add(report, "ACTION006", f"{path}.action",
                              f"Action type {action_type!r} is not on the allowlist.",
                              "Use an approved action type.", node_type)
                if action_type in ("navigate", "open_url") and not (
                        action.get("target") or action.get("url") or action.get("route")):
                    self._add(report, "ACTION005", f"{path}.action",
                              f"{action_type} action has no target.",
                              "Set the route or URL the action opens.", node_type)
                destructive = action_type in DESTRUCTIVE or action.get("destructive")
                if destructive and not action.get("requires_confirmation"):
                    self._add(report, "ACTION004", f"{path}.action",
                              "Destructive action runs without a confirmation step.",
                              "Set requires_confirmation so the user can back out.", node_type)
                if action_type == "pay" and not action.get("requires_confirmation"):
                    self._add(report, "ACTION008", f"{path}.action",
                              "Payment action runs without a confirmation step.",
                              "Confirm amount and recipient before charging.", node_type)
            self._check_url(report, action.get("url"), f"{path}.action.url", node_type)
        elif action is not None:
            self._add(report, "ACTION005", f"{path}.action", "Action must be an object with a type.",
                      "", node_type)
        if node_type != "WebView":  # WebView URLs get the dedicated SEC002 rule
            self._check_url(report, props.get("href") or props.get("url"), path, node_type)

    def _check_tokens(self, report, node_type, style, path):
        cfg = self.config
        if cfg.token_colors:
            for key in ("color", "background", "background_color", "border_color"):
                value = style.get(key)
                if value is not None:
                    normalized = normalize_color(value)
                    if normalized is None or normalized not in cfg.token_colors:
                        self._add(report, "TOKEN001", path,
                                  f"{key} {value!r} does not come from the design token set.",
                                  "Reference an approved token color.", node_type)
        if cfg.token_spacing:
            for key in ("padding", "margin", "gap", "spacing"):
                value = style.get(key)
                if _is_number(value) and float(value) not in cfg.token_spacing:
                    self._add(report, "TOKEN002", path,
                              f"{key} {value} is off the spacing token scale.",
                              "Use a spacing token value.", node_type)
        if cfg.token_radius:
            value = style.get("border_radius", style.get("radius"))
            if _is_number(value) and float(value) not in cfg.token_radius:
                self._add(report, "TOKEN003", path,
                          f"border_radius {value} is off the radius token scale.",
                          "Use a radius token value.", node_type)
        if cfg.token_font_sizes:
            value = style.get("font_size")
            if _is_number(value) and float(value) not in cfg.token_font_sizes:
                self._add(report, "TOKEN004", path,
                          f"font_size {value} is off the type scale.",
                          "Use a type-scale token size.", node_type)
        if cfg.token_font_families:
            value = style.get("font_family")
            if isinstance(value, str) and value.lower() not in cfg.token_font_families:
                self._add(report, "TOKEN005", path,
                          f"font_family {value!r} is not in the token set.",
                          "Use an approved font family token.", node_type)

    def _check_binding_and_text(self, report, node, node_type, props, path, ctx):
        cfg = self.config
        binding = node.get("binding") or props.get("binding")
        if binding is not None:
            if not isinstance(binding, str) or not _PATH_RE.match(binding):
                self._add(report, "BIND004", f"{path}.binding",
                          f"Binding {binding!r} is not a plain state path.",
                          "Bind to a declared state path like user.name, no expressions.",
                          node_type)
                if isinstance(binding, str) and _SCRIPT_RE.search(binding):
                    self._add(report, "BIND003", f"{path}.binding",
                              "Binding contains a script-like expression.",
                              "Never evaluate generated expressions.", node_type)
            else:
                head = binding.split(".")[0].split("[")[0]
                if ctx["declared"] and head not in ctx["declared"]:
                    self._add(report, "BIND001", f"{path}.binding",
                              f"Binding references undeclared state {head!r}.",
                              "Declare the state key or fix the binding.", node_type)
                if any(word in binding.lower() for word in SENSITIVE_WORDS) \
                        and not props.get("masked"):
                    self._add(report, "BIND005", f"{path}.binding",
                              f"Sensitive state {binding!r} is displayed without masking.",
                              "Mask sensitive values or do not render them.", node_type)
        text = props.get("text")
        if node_type in ("Text", "Heading"):
            if not isinstance(text, str) or not text.strip():
                if not binding:
                    self._add(report, "CONTENT002", path, f"{node_type} renders empty.",
                              "Provide text or a data binding.", node_type)
                text = ""
            if isinstance(text, str) and text:
                if _HTML_RE.search(text):
                    self._add(report, "BIND002", path, "Raw HTML markup inside a text value.",
                              "Render plain text; markup belongs to the component tree.",
                              node_type)
                if _SCRIPT_RE.search(text):
                    self._add(report, "BIND003", path, "Script-like content inside a text value.",
                              "Strip script content from generated copy.", node_type)
                if _PLACEHOLDER_RE.search(text):
                    self._add(report, "CONTENT001", path,
                              "Placeholder text was left in the generated UI.",
                              "Replace placeholder copy with real content.", node_type)
                if len(text) > 24 and text == text.upper() and any(c.isalpha() for c in text):
                    self._add(report, "CONTENT003", path,
                              "Long all-caps text is hard to read and screen readers may spell it out.",
                              "Use sentence case.", node_type)
                has_key = bool(props.get("text_key") or props.get("i18n_key"))
                if len(text) > cfg.long_string_chars and not has_key:
                    self._add(report, "I18N001", path,
                              f"Hardcoded string of {len(text)} characters has no translation key.",
                              "Move copy behind a text_key for localization.", node_type)
                elif cfg.require_i18n_keys and not has_key:
                    self._add(report, "I18N002", path, "Text has no translation key.",
                              "Add a text_key.", node_type)
                if _CURRENCY_RE.search(text):
                    self._add(report, "I18N003", path,
                              "Hardcoded currency or date format will not localize.",
                              "Bind a typed value and format it per locale.", node_type)
        align = props.get("align") or (props.get("style") or {}).get("text_align")
        if isinstance(align, str) and align.lower() in ("left", "right"):
            self._add(report, "I18N004", path,
                      f"Physical alignment {align!r} breaks right-to-left locales.",
                      "Use start/end alignment instead.", node_type)

    def _check_security(self, report, node_type, props, path):
        for key, value in props.items():
            if key.lower() in _HANDLER_KEYS and isinstance(value, str):
                self._add(report, "SEC001", path,
                          f"Inline event handler {key!r} carries executable code.",
                          "Use a typed action object instead.", node_type)
        if node_type == "WebView":
            self._check_url(report, props.get("url") or props.get("src"), path,
                            node_type, rule_external="SEC002")
        if node_type == "Image":
            src = props.get("src") or props.get("url")
            if isinstance(src, str) and src.lower().startswith(("http://", "https://")) \
                    and not self._domain_allowed(src):
                self._add(report, "SEC004", path,
                          f"Image loads from non-allowlisted domain {urlparse(src).hostname}.",
                          "Serve images from an approved domain.", node_type)
        input_type = str(props.get("input_type", "")).lower()
        label = str(props.get("label", "")).lower()
        if node_type == "TextField" and (input_type == "password"
                                         or any(w in label for w in SENSITIVE_WORDS)):
            if input_type != "password" and not props.get("masked"):
                self._add(report, "SEC003", path,
                          "Sensitive input field is not masked.",
                          "Use a password input type with masking.", node_type)


def validate_spec(spec: object, config: Config | None = None, source: str = "") -> Report:
    return Validator(config).validate(spec, source=source)
