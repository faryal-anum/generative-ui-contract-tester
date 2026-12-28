"""Shared builders for tests. Works under pytest and unittest."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from generative_ui_contract_tester import Config, validate_spec  # noqa: E402

_counter = [0]


def node(node_type="Text", props=None, children=None, **extra):
    _counter[0] += 1
    data = {"type": node_type, "id": f"n{_counter[0]}", "props": props or {}}
    if children is not None:
        data["children"] = children
    data.update(extra)
    return data


def text(value="Hello", **props):
    merged = {"text": value, "text_key": "k"}
    merged.update(props)
    return node("Text", merged)


def button(label="Continue", **props):
    merged = {"label": label, "role": "button",
              "style": {"width": 160, "height": 52}}
    merged.update(props)
    return node("Button", merged, action={"type": "navigate", "target": "/next"})


def spec(children, state=None, **extra):
    data = {"spec_version": "1.0", "id": "test-spec", "title": "Test",
            "state": state if state is not None else {"user": {}},
            "root": {"type": "Screen", "id": "root", "props": {}, "children": children}}
    data.update(extra)
    return data


def rule_ids(children, config=None, state=None, **extra):
    report = validate_spec(spec(children, state=state, **extra), config)
    return [f.rule_id for f in report.findings]


def validate(children, config=None, state=None, **extra):
    return validate_spec(spec(children, state=state, **extra), config)


def token_config():
    cfg = Config()
    cfg.apply_tokens({
        "colors": {"ink": "#0f172a", "paper": "#ffffff", "primary": "#1d4ed8"},
        "spacing": [0, 4, 8, 16, 24], "radius": [0, 12, 16],
        "font_sizes": [12, 14, 16, 24], "font_families": ["Inter"],
    })
    cfg.allowed_domains = ("example.com",)
    return cfg
