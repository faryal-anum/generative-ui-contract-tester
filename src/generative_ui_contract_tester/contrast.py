"""WCAG 2.x relative luminance and contrast ratio helpers."""
from __future__ import annotations

import re

_RGB_RE = re.compile(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})")


def parse_color(value: object) -> tuple[int, int, int] | None:
    """Parse #rgb, #rrggbb, #rrggbbaa or rgb()/rgba() into an RGB tuple."""
    if not isinstance(value, str):
        return None
    text = value.strip().lower()
    if text.startswith("#"):
        digits = text[1:]
        if len(digits) == 3 and all(c in "0123456789abcdef" for c in digits):
            return tuple(int(c * 2, 16) for c in digits)  # type: ignore[return-value]
        if len(digits) in (6, 8) and all(c in "0123456789abcdef" for c in digits):
            return (int(digits[0:2], 16), int(digits[2:4], 16), int(digits[4:6], 16))
        return None
    match = _RGB_RE.match(text)
    if match:
        rgb = tuple(int(part) for part in match.groups())
        if all(0 <= channel <= 255 for channel in rgb):
            return rgb  # type: ignore[return-value]
    named = {"white": (255, 255, 255), "black": (0, 0, 0), "transparent": None}
    return named.get(text)


def _linearize(channel: int) -> float:
    value = channel / 255.0
    return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_linearize(channel) for channel in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(foreground: object, background: object) -> float | None:
    """Return the WCAG contrast ratio (1.0-21.0), or None if unparsable."""
    fg = parse_color(foreground)
    bg = parse_color(background)
    if fg is None or bg is None:
        return None
    light, dark = sorted((relative_luminance(fg), relative_luminance(bg)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def normalize_color(value: object) -> str | None:
    rgb = parse_color(value)
    if rgb is None:
        return None
    return "#%02x%02x%02x" % rgb
