#!/usr/bin/env python3
"""Release matrix: shared source for monitor chips and generator entries."""
import json

MATRIX_JSON = "cann_release_automation/config/release_matrix.json"


class MatrixError(ValueError):
    """The release matrix is missing or has an invalid shape."""


def read_matrix(path=MATRIX_JSON):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        raise MatrixError(f"cannot load {path}: {exc}") from exc


def validate_matrix(matrix, path=MATRIX_JSON):
    """Validate the declared families and return the sorted chip union."""
    if not isinstance(matrix, dict):
        raise MatrixError(f"{path}: expected an object")
    chips = set()
    for family in ("cann", "manylinux"):
        config = matrix.get(family)
        if not isinstance(config, dict):
            raise MatrixError(f"{path}: missing '{family}' section")
        for key in ("chips", "os", "py_versions"):
            value = config.get(key)
            if not isinstance(value, list) or not value:
                raise MatrixError(f"{path}: {family}.{key} must be a non-empty list")
        for chip in config["chips"]:
            if not isinstance(chip, str) or not chip:
                raise MatrixError(
                    f"{path}: {family}.chips entries must be non-empty strings")
            chips.add(chip)
        for os_spec in config["os"]:
            if (not isinstance(os_spec, dict) or "name" not in os_spec
                    or "version" not in os_spec):
                raise MatrixError(
                    f"{path}: {family}.os entries must be objects with "
                    "'name' and 'version'")
    return sorted(chips)


def matrix_chips(matrix, path=MATRIX_JSON):
    return validate_matrix(matrix, path)


def load_matrix_chips(path=MATRIX_JSON):
    return validate_matrix(read_matrix(path), path)
