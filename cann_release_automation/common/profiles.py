#!/usr/bin/env python3
"""Shared helpers for release_profiles.json."""
import json
import re


def load_profiles(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def classify_version(version, kinds):
    """Return the first matching kind from release_profiles.json, else None."""
    for spec in kinds or []:
        if re.match(spec["pattern"], version):
            return spec["kind"]
    return None
