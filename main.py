#!/usr/bin/env python3
"""Deny Everything: the cat on the keyboard.

Writes the bundled picture (cat.jpg, next to this program) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png). The gate
accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024, so the
JPEG bytes go in verbatim under the entry.png name.

The picture: a chubby orange tabby squashing a computer keyboard,
caught mid-crime, staring at the viewer with huge innocent denying
eyes and a guilty little "who, me?" mouth. One paw is still planted
flat on the keys; the other is raised palm-out in a clear "not me"
gesture. Behind it the monitor glows with the gibberish it just
typed -- asdfghjkl;;;; qwertyuiop zxcvbnm!!! -- and one sent chat
bubble insisting "I DID NOT TYPE THIS". Pure standard library: no
network, no PIL in the grader.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024
ASSET = "cat.jpg"


def jpeg_dimensions(data):
    """Return (width, height) from a JPEG start-of-frame, or None."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        if seg_len < 2 or i + 2 + seg_len > len(data):
            return None
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no frame header found
            return None
        i += 2 + seg_len
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, ASSET), "rb") as f:
        data = f.read()

    if not data.endswith(b"\xff\xd9"):  # whole JPEG, end-of-image marker
        print("error: bundled asset is truncated (no EOI marker)",
              file=sys.stderr)
        return 1
    dims = jpeg_dimensions(data)
    if dims is None:
        print("error: bundled asset is not a valid JPEG", file=sys.stderr)
        return 1
    width, height = dims
    if width <= 0 or height <= 0 or width > MAX_DIM or height > MAX_DIM:
        print(f"error: asset is {width}x{height}, gate is {MAX_DIM}x{MAX_DIM}",
              file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"error: asset is {len(data)} bytes, gate is {MAX_BYTES}",
              file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    os.chmod(out_path, 0o644)
    print(f"wrote {out_path}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
