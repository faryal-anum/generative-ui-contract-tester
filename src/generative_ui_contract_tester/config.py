"""Validator configuration: allowlists, design tokens and thresholds."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .contrast import normalize_color

DEFAULT_COMPONENTS = frozenset({
    "Screen", "Page", "Column", "Row", "Stack", "Card", "Section", "List",
    "ListItem", "Text", "Heading", "Button", "IconButton", "Link", "Image",
    "Icon", "TextField", "SearchField", "Select", "Checkbox", "Switch",
    "RadioGroup", "Slider", "ProgressBar", "Badge", "Chip", "Divider",
    "Spacer", "Avatar", "Chart", "Table", "TabBar", "AppBar", "Dialog",
    "Banner", "Skeleton", "WebView", "Form",
})

INTERACTIVE = frozenset({
    "Button", "IconButton", "Link", "TextField", "SearchField", "Select",
    "Checkbox", "Switch", "RadioGroup", "Slider", "ListItem", "Chip",
})

DEFAULT_ACTIONS = frozenset({
    "navigate", "open_url", "submit", "dismiss", "toggle", "select",
    "refresh", "share", "copy", "delete", "pay", "confirm", "custom",
})


@dataclass
class Config:
    allowed_components: frozenset = DEFAULT_COMPONENTS
    allowed_actions: frozenset = DEFAULT_ACTIONS
    allowed_domains: tuple = ()
    # Design tokens; empty means that token rule is not enforced.
    token_colors: frozenset = frozenset()
    token_spacing: frozenset = frozenset()
    token_radius: frozenset = frozenset()
    token_font_sizes: frozenset = frozenset()
    token_font_families: frozenset = frozenset()
    # Thresholds
    max_depth: int = 12
    max_breadth: int = 40
    max_nodes: int = 400
    min_touch_target: float = 44.0
    min_font_size: float = 12.0
    min_contrast: float = 4.5
    min_contrast_large: float = 3.0
    large_text_size: float = 18.0
    long_string_chars: int = 48
    overflow_chars: int = 120
    require_i18n_keys: bool = False
    supported_spec_versions: tuple = ("1.0", "1.1")

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        cfg = cls()
        if not isinstance(data, dict):
            raise ValueError("config must be a JSON object")
        if "allowed_components" in data:
            cfg.allowed_components = frozenset(data["allowed_components"])
        if "allowed_actions" in data:
            cfg.allowed_actions = frozenset(data["allowed_actions"])
        if "allowed_domains" in data:
            cfg.allowed_domains = tuple(str(d).lower() for d in data["allowed_domains"])
        tokens = data.get("tokens") or {}
        cfg.apply_tokens(tokens)
        for key in ("max_depth", "max_breadth", "max_nodes", "min_touch_target",
                    "min_font_size", "min_contrast", "min_contrast_large",
                    "large_text_size", "long_string_chars", "overflow_chars",
                    "require_i18n_keys"):
            if key in data:
                setattr(cfg, key, data[key])
        if "supported_spec_versions" in data:
            cfg.supported_spec_versions = tuple(str(v) for v in data["supported_spec_versions"])
        return cfg

    def apply_tokens(self, tokens: dict) -> None:
        if not isinstance(tokens, dict):
            return
        colors = tokens.get("colors") or {}
        values = colors.values() if isinstance(colors, dict) else colors
        normalized = {normalize_color(v) for v in values}
        normalized.discard(None)
        if normalized:
            self.token_colors = frozenset(normalized)
        for attr, key in (("token_spacing", "spacing"), ("token_radius", "radius"),
                          ("token_font_sizes", "font_sizes")):
            raw = tokens.get(key)
            if raw:
                values = raw.values() if isinstance(raw, dict) else raw
                setattr(self, attr, frozenset(float(v) for v in values))
        families = tokens.get("font_families") or tokens.get("fonts")
        if families:
            values = families.values() if isinstance(families, dict) else families
            self.token_font_families = frozenset(str(v).lower() for v in values)

    @classmethod
    def from_file(cls, path: str | Path) -> "Config":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def load_tokens_file(self, path: str | Path) -> None:
        self.apply_tokens(json.loads(Path(path).read_text(encoding="utf-8")))
