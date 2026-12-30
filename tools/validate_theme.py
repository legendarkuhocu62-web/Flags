#!/usr/bin/env python3
"""Validate a Happ iOS theme JSON against the documented cross-platform schema."""
import json
import re
import sys
from pathlib import Path

schema_path = Path(__file__).with_name("theme_schema.json")
schema = json.loads(schema_path.read_text(encoding="utf-8"))
theme_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if theme_path is None:
    raise SystemExit("usage: validate_theme.py THEME.json")
try:
    theme = json.loads(theme_path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    raise SystemExit(f"invalid theme JSON: {exc}")

errors = []
warnings = []
fields = schema["fields"]
for key, value in theme.items():
    spec = fields.get(key)
    if spec is None:
        warnings.append(f"unknown field (preserved/ignored by validator): {key}")
        continue
    kind = spec["type"]
    if kind == "color":
        if not isinstance(value, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value):
            errors.append(f"{key}: expected #RRGGBB or #RRGGBBAA")
    elif kind == "color[]":
        if not isinstance(value, list):
            errors.append(f"{key}: expected array of colors")
        else:
            if len(value) < spec.get("minItems", 0) or len(value) > spec.get("maxItems", 10**6):
                errors.append(f"{key}: expected {spec.get('minItems', 0)}..{spec.get('maxItems', 'many')} colors")
            for i, color in enumerate(value):
                if not isinstance(color, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", color):
                    errors.append(f"{key}[{i}]: expected #RRGGBB or #RRGGBBAA")
    elif kind == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{key}: expected number")
    elif kind == "enum":
        if value not in spec["values"]:
            errors.append(f"{key}: expected one of {spec['values']}")
for key in fields:
    if key not in theme:
        warnings.append(f"optional field absent; native Happ default should remain: {key}")

for warning in warnings:
    print("WARN:", warning)
if errors:
    for error in errors:
        print("ERROR:", error)
    raise SystemExit(1)
print(f"Theme JSON valid: {len(theme)} fields; {len(warnings)} compatibility/default notices.")
