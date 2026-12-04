#!/usr/bin/env python3
"""Copy entry.png to the output directory with verification.

Deterministic, stdlib-only, no network. The only dependency is the
entry.png file shipped alongside this script.
"""

import hashlib
import os
import shutil
import struct
import sys

EXPECTED_SHA256 = "afa79dbf754d484aacbb6dddb89f104ab37ef2ad88225862369897c0cc4f0f62"
MAX_SIZE = 1048576  # 1 MiB
MAX_DIMENSION = 1024


def read_jpeg_dimensions(data, filename="entry.png"):
    """Parse width and height from the first JPEG SOF marker."""
    if len(data) < 2 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError(f"{filename}: not a JPEG: missing SOI marker (FF D8)")
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"{filename}: invalid JPEG structure at offset {pos}")
        marker = data[pos + 1]
        # Skip padding / standalone markers
        if marker in (0xFF, 0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        if pos + 4 > len(data):
            raise ValueError(f"{filename}: truncated JPEG segment at offset {pos}")
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if length < 2:
            raise ValueError(
                f"{filename}: invalid JPEG segment length {length} "
                f"at offset {pos}"
            )
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            # SOF marker: length(2) precision(1) height(2) width(2)
            if pos + 9 > len(data):
                raise ValueError(
                    f"{filename}: truncated JPEG SOF segment at offset {pos}"
                )
            height = struct.unpack(">H", data[pos + 5:pos + 7])[0]
            width = struct.unpack(">H", data[pos + 7:pos + 9])[0]
            return width, height
        pos += 2 + length
    raise ValueError(f"{filename}: no JPEG SOF marker found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")

    with open(src, "rb") as f:
        data = f.read()

    # Verify JPEG magic bytes.
    if len(data) < 2 or data[0] != 0xFF or data[1] != 0xD8:
        sys.exit(
            f"error: {src} is not a JPEG (missing FF D8 magic bytes; "
            f"file size is {len(data)} bytes)"
        )

    # Verify JPEG end marker: a truncated JPEG must be rejected
    # before it is copied anywhere.
    if len(data) < 2 or data[-2] != 0xFF or data[-1] != 0xD9:
        sys.exit(
            f"error: {src} is truncated: missing JPEG EOI marker (FF D9) "
            f"at end of file; file size is {len(data)} bytes and the last "
            f"two bytes are {data[-2:].hex() if len(data) >= 2 else 'n/a'}"
        )

    # Verify dimensions from the SOF marker.
    width, height = read_jpeg_dimensions(data, src)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        sys.exit(
            f"error: {src} dimensions {width}x{height} exceed the "
            f"{MAX_DIMENSION}x{MAX_DIMENSION} limit "
            f"(width={width}, height={height})"
        )

    # Verify size.
    if len(data) > MAX_SIZE:
        sys.exit(
            f"error: {src} size {len(data)} bytes exceeds the "
            f"{MAX_SIZE} bytes limit"
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    # Read back the output and verify it two independent ways:
    # a full byte-for-byte comparison against the source, and the
    # expected sha256 hash.
    with open(dst, "rb") as f:
        out_data = f.read()
    if len(out_data) != len(data):
        sys.exit(
            f"error: {dst} size {len(out_data)} bytes differs from "
            f"{src} size {len(data)} bytes after copy"
        )
    if out_data != data:
        first_diff = next(
            i for i, (a, b) in enumerate(zip(out_data, data)) if a != b
        )
        sys.exit(
            f"error: {dst} differs from {src} byte-for-byte: first "
            f"mismatch at byte offset {first_diff} "
            f"(output byte 0x{out_data[first_diff]:02x}, "
            f"source byte 0x{data[first_diff]:02x})"
        )
    sha = hashlib.sha256(out_data).hexdigest()
    if sha != EXPECTED_SHA256:
        sys.exit(
            f"error: {dst} sha256 mismatch: got {sha}, "
            f"expected {EXPECTED_SHA256}"
        )

    print(f"sha256: {sha}")
    print(f"size: {len(out_data)} bytes")
    print(f"dimensions: {width}x{height}")
    print(f"wrote: {dst}")


if __name__ == "__main__":
    main()
