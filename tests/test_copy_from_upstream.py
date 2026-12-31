# SPDX-License-Identifier: MIT
"""Tests for the upstream implementation importer."""

import os
import sys

import pytest

LIBOQS_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COPY_SCRIPT_DIR = os.path.join(LIBOQS_ROOT, "scripts", "copy_from_upstream")
sys.path.insert(0, COPY_SCRIPT_DIR)

from upstream_platforms import normalize_platform  # noqa: E402


def test_normalize_arm_platform_flags():
    platform = {
        "architecture": "arm_8",
        "required_flags": ["asimd", "aes", "sha3"],
    }

    assert normalize_platform(platform) == {
        "architecture": "ARM64_V8",
        "required_flags": ["arm_neon", "arm_aes", "arm_sha3"],
    }


# Algorithm families removed from liboqs, each with a lowercase string that
# identifies it in file names, options, identifiers, KATs and docs alike.
REMOVED_FAMILIES = {"classic_mceliece": "mceliece"}


@pytest.mark.parametrize("family", REMOVED_FAMILIES)
def test_removed_family_leaves_nothing_behind(family):
    """copy_from_upstream.py adds and updates algorithms but never deletes one.

    Sources, patches, KATs, datasheets and hand-written options of a removed
    family have to be deleted by hand, so name any that were missed. Only the
    contents of the implementations in src/<type>/<family>/ are not searched:
    those are third-party code, whose comments may cite papers on it.
    """
    name = REMOVED_FAMILIES[family]
    leftovers = []
    for path, dirs, files in os.walk(LIBOQS_ROOT):
        if path == LIBOQS_ROOT:
            # skips build directories and .git
            dirs[:] = [".CMake", ".github", "cpp", "docs", "scripts", "src", "tests", "zephyr"]
        dirs[:] = [d for d in dirs if d not in ("repos", "__pycache__")]
        parts = os.path.relpath(path, LIBOQS_ROOT).split(os.sep)
        vendored = parts[0] == "src" and len(parts) > 2
        for file in files:
            rel_path = os.path.relpath(os.path.join(path, file), LIBOQS_ROOT)
            if name in rel_path.lower():
                leftovers.append(rel_path)
            elif not vendored and file != os.path.basename(__file__):
                with open(os.path.join(path, file), encoding="utf-8", errors="ignore") as f:
                    if name in f.read().lower():
                        leftovers.append(rel_path)
    assert not leftovers, f"{family} was removed, but these still mention it: {sorted(leftovers)}"
