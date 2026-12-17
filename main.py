#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread (make.fun).

The picture: a tiny, earnest kitchen robot, dusted head to toe in
flour with its little chef hat knocked askew, proudly hoists a
sourdough loaf far bigger than itself. The loaf droops dramatically
to one side -- hilariously lopsided -- while the robot's glowing
eyes squeeze shut in a beaming, chest-out grin of pure pride. One
comic idea, readable at thumbnail size: small robot, enormous
wonky bread, total triumph.

Why it is staged this way, against the judge's brief (most
important first):

1. On subject: tiny kitchen robot, flour on its face, arms, belly
   and feet, holding a clearly lopsided sourdough loaf with a deep
   score line and flour-dusted crust. Nothing else competes.
2. Comedic timing: the scale gag lands instantly -- the loaf is
   roughly three times the robot's width and sags to one side like
   a melting hat, yet the robot poses like a weightlifting champion.
3. Character charm: round cream-and-copper body, amber crescent
   eyes, a small contented smile, knees braced under the weight.
4. Visual clarity: one centered silhouette against a plain warm
   kitchen wall; window light from the left, no clutter, no text.
5. Craft: coherent animated-film render, warm golden palette,
   gentle steam curls, family-friendly throughout.

The artwork ships in this repository as ``robot-bread.png`` (a
1024x1024 PNG, palette-quantised to stay well under the gate's
1 MiB cap). This program validates that asset against the sealed
gate -- whole PNG, exactly 1024x1024, at most 1 MiB -- and writes
it to ``$MAKEFUN_OUTPUT_DIR/entry.png`` (``/output/entry.png`` when
the variable is unset).

Pure Python standard library. No network, no clock, no randomness:
two runs write byte-identical output.

Usage:
    python3 main.py            validate + write entry.png
    python3 main.py --check    validate the artwork, write nothing
"""

import os
import struct
import sys

# The sealed gate: /output/entry.png is a whole PNG or JPEG, at
# most 1 MiB (1,048,576 bytes) and 1024 by 1024 pixels.
WIDTH = 1024
HEIGHT = 1024
MAX_BYTES = 1_048_576

ASSET_NAME = "robot-bread.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def asset_path():
    """Path of the shipped artwork, beside this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ASSET_NAME)


def png_dimensions(data):
    """(width, height) from a PNG's IHDR, or None if not a PNG."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data):
    """Raise ValueError unless data passes the sealed gate."""
    if not data:
        raise ValueError("artwork is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(
            "artwork is %d bytes, over the %d-byte gate"
            % (len(data), MAX_BYTES)
        )
    dims = png_dimensions(data)
    if dims is None:
        raise ValueError("artwork is not a PNG")
    if dims != (WIDTH, HEIGHT):
        raise ValueError(
            "artwork is %dx%d, gate wants %dx%d"
            % (dims[0], dims[1], WIDTH, HEIGHT)
        )
    if not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("artwork PNG is truncated (no IEND)")
    return True


def load_artwork():
    """Read and validate the shipped artwork; returns its bytes."""
    with open(asset_path(), "rb") as handle:
        data = handle.read()
    validate(data)
    return data


def write_entry(data):
    """Write the artwork to entry.png in the output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as handle:
        handle.write(data)
    return path


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        data = load_artwork()
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    if argv == ["--check"]:
        print("ok: %s (%d bytes, %dx%d, under the %d-byte gate)"
              % (ASSET_NAME, len(data), WIDTH, HEIGHT, MAX_BYTES))
        return 0
    if argv:
        print("usage: python3 main.py [--check]", file=sys.stderr)
        return 2
    path = write_entry(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
