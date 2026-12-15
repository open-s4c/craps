#!/usr/bin/env python3
"""Verify that Craps' Dice Roll event declarations match C publications."""
from __future__ import annotations

import pathlib
import re
import sys

EXTENSION = pathlib.Path(__file__).resolve().parents[1]
SOURCE = EXTENSION / "src" / "mod"
CONFIG = EXTENSION / "roll"

PUBLISH = re.compile(
    r"\bPS_PUBLISH\s*\(\s*"
    r"(INTERCEPT_(?:EVENT|BEFORE|AFTER))\s*,\s*"
    r"(EVENT_[A-Z0-9_]+)\b",
    re.MULTILINE,
)
ROUTES = re.compile(
    r"\(\s*(CHAIN_INTERCEPT_(?:EVENT|BEFORE|AFTER))"
    r"\s+([^()]+)\)",
    re.MULTILINE,
)
IDS = re.compile(r"^\s*#\s*define\s+EVENT_[A-Z0-9_]+\b", re.MULTILINE)
EVENT = re.compile(r"\bEVENT_[A-Z0-9_]+\b")
COMMENTS = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)

def verify_module(
    source: pathlib.Path, errors: list[str], events: set[str]
) -> bool:
    """Accumulate diagnostics and events; return whether a manifest exists."""
    name = source.stem
    manifest = CONFIG / f"{name}.dice"
    if not manifest.exists():
        errors.append(f"{name}: missing Roll module description")
        return False

    actual = {
        (f"CHAIN_{match[1]}", match[2])
        for match in PUBLISH.finditer(COMMENTS.sub("", source.read_text()))
    }
    expected = {
        (route[1], event[0])
        for route in ROUTES.finditer(manifest.read_text())
        for event in EVENT.finditer(route[2])
    }
    errors.extend(
        f"{name}: {chain}/{event} published by C, not declared"
        for chain, event in sorted(route for route in actual if route not in expected)
    )
    errors.extend(
        f"{name}: {chain}/{event} declared but not published"
        for chain, event in sorted(route for route in expected if route not in actual)
    )
    events.update(event for _, event in expected)
    return True


sources = sorted(SOURCE.glob("*.c"))
errors = [
    f"{path.name}: numeric/alias EVENT_ macros must come from Roll"
    for path in sorted((EXTENSION / "include" / "dice" / "events").glob("*.h"))
    if IDS.search(path.read_text())
]
events: set[str] = set()
module_count = sum(verify_module(source, errors, events) for source in sources)

top = (CONFIG / "craps.dice").read_text()
if "ids.dice" in top or re.search(r"\(\s*EVENT_[A-Z0-9_]+\s+\d+\s*\)", top):
    errors.append("craps.dice: pinned numeric event IDs are forbidden")
errors.extend(
    f"{source.stem}: not imported by craps.dice"
    for source in sources
    if f"(import (dice {source.stem}))" not in top
)

if len(events) < 200:
    errors.append(f"Expected >=200 independently described events, got {len(events)}")

if errors:
    sys.stderr.writelines(f"{error}\n" for error in errors)
    sys.exit(1)
print(f"Verified {module_count} Roll modules, {len(events)} event names, "
      "all C publications, and zero event macros in extension headers")
