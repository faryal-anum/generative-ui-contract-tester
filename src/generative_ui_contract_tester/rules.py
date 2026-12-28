"""Rule catalogue: every rule id, severity, category and intent."""
from __future__ import annotations

from .models import Severity

# rule_id -> (severity, category, summary)
RULES: dict[str, tuple[Severity, str, str]] = {
    # Structure
    "STRUCT001": (Severity.ERROR, "structure", "Spec has no root component tree"),
    "STRUCT002": (Severity.ERROR, "structure", "Component type is not on the allowlist"),
    "STRUCT003": (Severity.WARNING, "structure", "Node is missing a stable id"),
    "STRUCT004": (Severity.ERROR, "structure", "Duplicate node id in the tree"),
    "STRUCT005": (Severity.ERROR, "structure", "Node or children value has the wrong shape"),
    "STRUCT006": (Severity.WARNING, "structure", "Unsupported or missing spec_version"),
    "STRUCT007": (Severity.WARNING, "structure", "Root is not a Screen or Page"),
    "STRUCT008": (Severity.WARNING, "structure", "Container renders with no children"),
    # Accessibility
    "A11Y001": (Severity.ERROR, "accessibility", "Interactive element has no accessible label"),
    "A11Y002": (Severity.ERROR, "accessibility", "Image has no alt text"),
    "A11Y003": (Severity.ERROR, "accessibility", "Text contrast is below the WCAG threshold"),
    "A11Y004": (Severity.WARNING, "accessibility", "Touch target is smaller than the minimum"),
    "A11Y005": (Severity.WARNING, "accessibility", "Focus order values are duplicated or invalid"),
    "A11Y006": (Severity.WARNING, "accessibility", "Heading levels skip a level"),
    "A11Y007": (Severity.WARNING, "accessibility", "Font size is below the readable minimum"),
    "A11Y008": (Severity.WARNING, "accessibility", "Status is communicated by color alone"),
    "A11Y009": (Severity.INFO, "accessibility", "Interactive element declares no role"),
    # Layout safety
    "LAYOUT001": (Severity.ERROR, "layout", "Component tree is nested too deeply"),
    "LAYOUT002": (Severity.WARNING, "layout", "Container has too many direct children"),
    "LAYOUT003": (Severity.ERROR, "layout", "Component tree has too many nodes"),
    "LAYOUT004": (Severity.WARNING, "layout", "Long text in a fixed-width box risks overflow"),
    "LAYOUT005": (Severity.ERROR, "layout", "Dimension is zero, negative or not a number"),
    "LAYOUT006": (Severity.WARNING, "layout", "Absolute positioning can break on other screens"),
    # Action safety
    "ACTION001": (Severity.ERROR, "action-safety", "javascript: URL in an action or link"),
    "ACTION002": (Severity.ERROR, "action-safety", "data: or vbscript: URL in an action or link"),
    "ACTION003": (Severity.ERROR, "action-safety", "External domain is not on the allowlist"),
    "ACTION004": (Severity.ERROR, "action-safety", "Destructive action has no confirmation step"),
    "ACTION005": (Severity.ERROR, "action-safety", "Action is missing its type or target"),
    "ACTION006": (Severity.WARNING, "action-safety", "Action type is not on the allowlist"),
    "ACTION007": (Severity.WARNING, "action-safety", "Link uses plain http instead of https"),
    "ACTION008": (Severity.WARNING, "action-safety", "Payment action has no confirmation step"),
    # Design tokens
    "TOKEN001": (Severity.WARNING, "design-tokens", "Color does not come from the token set"),
    "TOKEN002": (Severity.WARNING, "design-tokens", "Spacing value is off the token scale"),
    "TOKEN003": (Severity.WARNING, "design-tokens", "Corner radius is off the token scale"),
    "TOKEN004": (Severity.WARNING, "design-tokens", "Font size is off the type scale"),
    "TOKEN005": (Severity.WARNING, "design-tokens", "Font family is not in the token set"),
    # Data binding safety
    "BIND001": (Severity.ERROR, "data-binding", "Binding references undeclared state"),
    "BIND002": (Severity.ERROR, "data-binding", "Raw HTML markup inside a text value"),
    "BIND003": (Severity.ERROR, "data-binding", "Script-like expression inside text or binding"),
    "BIND004": (Severity.WARNING, "data-binding", "Binding expression is not a plain state path"),
    "BIND005": (Severity.ERROR, "data-binding", "Sensitive state is displayed without masking"),
    # Internationalization
    "I18N001": (Severity.WARNING, "i18n", "Long hardcoded string has no translation key"),
    "I18N002": (Severity.INFO, "i18n", "Text has no translation key"),
    "I18N003": (Severity.INFO, "i18n", "Hardcoded currency or date format in text"),
    "I18N004": (Severity.WARNING, "i18n", "Physical left/right alignment breaks right-to-left locales"),
    # Content quality
    "CONTENT001": (Severity.WARNING, "content", "Placeholder text left in the generated UI"),
    "CONTENT002": (Severity.WARNING, "content", "Text node renders empty"),
    "CONTENT003": (Severity.INFO, "content", "Long all-caps text is hard to read"),
    # Security
    "SEC001": (Severity.ERROR, "security", "Inline event-handler string in props"),
    "SEC002": (Severity.ERROR, "security", "WebView loads a URL outside the domain allowlist"),
    "SEC003": (Severity.WARNING, "security", "Sensitive input is not masked"),
    "SEC004": (Severity.WARNING, "security", "External image loads from a non-allowlisted domain"),
}


def rule_ids() -> list[str]:
    return sorted(RULES)
