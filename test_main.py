#!/usr/bin/env python3
"""Tests for main.py: the shipped artwork must pass the sealed gate
(whole PNG, 1024x1024, at most 1 MiB) and two runs must write
byte-identical entry.png files."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main


def test_artwork_passes_gate():
    data = main.load_artwork()
    assert main.png_dimensions(data) == (1024, 1024)
    assert 0 < len(data) <= main.MAX_BYTES
    assert data.startswith(main.PNG_SIGNATURE)


def test_validate_rejects_bad_input():
    for bad in (b"", b"not a png at all", main.PNG_SIGNATURE + b"junk"):
        try:
            main.validate(bad)
        except ValueError:
            continue
        raise AssertionError("validate accepted %r" % bad[:20])


def test_two_runs_identical():
    outputs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["MAKEFUN_OUTPUT_DIR"] = tmp
            assert main.main([]) == 0
            with open(os.path.join(tmp, "entry.png"), "rb") as handle:
                outputs.append(handle.read())
    assert outputs[0] == outputs[1] == main.load_artwork()


if __name__ == "__main__":
    test_artwork_passes_gate()
    test_validate_rejects_bad_input()
    test_two_runs_identical()
    print("all tests passed")
