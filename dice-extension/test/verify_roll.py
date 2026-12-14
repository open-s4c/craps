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

def verify_module(source: pathlib.Path) -> tuple[list[str], set[str] | None]:
    """Return publication diagnostics and the module's declared event names."""
    name = source.stem
    manifest = CONFIG / f"{name}.dice"
    if not manifest.exists():
        return [f"{name}: missing Roll module description"], None

    actual = {
        (f"CHAIN_{chain}", event)
        for chain, event in PUBLISH.findall(COMMENTS.sub("", source.read_text()))
    }
    expected = {
        (chain, event)
        for chain, symbols in ROUTES.findall(manifest.read_text())
        for event in EVENT.findall(symbols)
    }
    diagnostics = [
        f"{name}: {chain}/{event} published by C, not declared"
        for chain, event in sorted(actual - expected)
    ] + [
        f"{name}: {chain}/{event} declared but not published"
        for chain, event in sorted(expected - actual)
    ]
    return diagnostics, {event for _, event in expected}


sources = sorted(SOURCE.glob("*.c"))
errors = [
    f"{path.name}: numeric/alias EVENT_ macros must come from Roll"
    for path in sorted((EXTENSION / "include" / "dice" / "events").glob("*.h"))
    if IDS.search(path.read_text())
]

checks = [verify_module(source) for source in sources]
errors.extend(error for diagnostics, _ in checks for error in diagnostics)
module_events = [events for _, events in checks if events is not None]
events = set().union(*module_events)
module_count = len(module_events)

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
    print(*errors, sep="\n", file=sys.stderr)
    sys.exit(1)
print(f"Verified {module_count} Roll modules, {len(events)} event names, "
      "all C publications, and zero event macros in extension headers")
