"""Contract testing for generative UI.

Validate agent-generated UI specs (JSON component trees in the spirit of
A2UI and OpenUI) before they render: component allowlists, accessibility,
layout safety, unsafe actions, design-token compliance, data-binding
safety and internationalization readiness. Deterministic, offline and
dependency-free.
"""
from .config import Config
from .contrast import contrast_ratio, parse_color, relative_luminance
from .models import Finding, Report, Severity
from .rules import RULES, rule_ids
from .validator import Validator, validate_spec

__version__ = "1.0.0"

__all__ = [
    "Config", "Finding", "Report", "Severity", "Validator", "validate_spec",
    "contrast_ratio", "parse_color", "relative_luminance", "RULES", "rule_ids",
    "__version__",
]
