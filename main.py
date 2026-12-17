#!/usr/bin/env python3
"""Entry for make.fun's "One Image: A Friendly Robot Trying to Bake Bread".

The picture itself was generated ahead of time and ships in this
repository as ``assets/robot-bread.png``: a tiny, earnest kitchen
robot, dusted head to toe in flour, proudly hoisting a hilariously
lopsided sourdough loaf over its head.  One side of the loaf bulged
enormously in the oven while the other side collapsed into a flat
tail, and the little baker could not be prouder of it.

This program's job is small but strict.  The competition gate wants
exactly one image at ``/output/entry.png`` (or under
``$MAKEFUN_OUTPUT_DIR`` when that variable is set), a whole PNG of
1024 by 1024 pixels and at most 1 MiB.  Rather than trusting the
asset blindly, the program:

1. locates the bundled artwork relative to this file, so it works
   no matter which directory the grader launches it from;
2. parses the PNG signature and IHDR chunk with the standard
   library only (the grading sandbox promises Python, not Pillow);
3. verifies the dimensions and byte size against the gate; and
4. copies the verified bytes to the output path, creating the
   output directory when it does not exist yet.

No network, no secrets, no third-party packages: everything the
entry needs is in this repository.
"""

import binascii
import os
import struct
import sys
import tempfile

# The gate, spelled out once so every check below reads the same.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB, the gate's hard ceiling.

# Every PNG file opens with this fixed eight-byte signature.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The artwork, relative to the repository root (this file's folder).
ASSET_RELATIVE_PATH = os.path.join("assets", "robot-bread.png")


def repository_root():
    """Return the folder holding this file, wherever we were run from."""
    return os.path.dirname(os.path.abspath(__file__))


def asset_path():
    """Return the absolute path of the bundled robot picture."""
    return os.path.join(repository_root(), ASSET_RELATIVE_PATH)


def output_path():
    """Return where the entry image must land.

    ``$MAKEFUN_OUTPUT_DIR`` wins when set (local runs and some
    harnesses use it); otherwise the competition's fixed
    ``/output`` directory is the destination.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(output_dir, "entry.png")


def read_png_dimensions(data):
    """Extract (width, height) from a PNG byte string.

    The layout is simple enough to parse by hand: an eight-byte
    signature, then the IHDR chunk whose data begins with the width
    and height as big-endian 32-bit integers.  Anything that does
    not match that shape is rejected loudly instead of being
    copied to the output and failing the gate silently.
    """
    if len(data) < 24:
        raise ValueError("file is too short to be a PNG")
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("file does not start with the PNG signature")
    chunk_type = data[12:16]
    if chunk_type != b"IHDR":
        raise ValueError(f"first PNG chunk is {chunk_type!r}, not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def verify_whole_png(data):
    """Walk every PNG chunk, checking CRCs and the closing IEND.

    The gate asks for a *whole* PNG, so a truncated file with a
    perfectly good header must not slip through.  Each chunk is a
    four-byte length, a four-byte type, the data itself and a
    four-byte CRC over type plus data; the walk ends only when an
    IEND chunk is seen and nothing trails after it.
    """
    offset = len(PNG_SIGNATURE)
    seen_iend = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("PNG ends inside a chunk header")
        (length,) = struct.unpack(">I", data[offset : offset + 4])
        chunk_type = data[offset + 4 : offset + 8]
        chunk_end = offset + 8 + length
        if chunk_end + 4 > len(data):
            raise ValueError(f"PNG chunk {chunk_type!r} overruns the file")
        (stored_crc,) = struct.unpack(">I", data[chunk_end : chunk_end + 4])
        actual_crc = binascii.crc32(data[offset + 4 : chunk_end]) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            raise ValueError(f"PNG chunk {chunk_type!r} fails its CRC check")
        offset = chunk_end + 4
        if chunk_type == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        raise ValueError("PNG has no IEND chunk; the file is truncated")
    if offset != len(data):
        raise ValueError("trailing bytes after the PNG IEND chunk")


def verify_gate(data):
    """Check the image bytes against every rule the gate enforces."""
    verify_whole_png(data)
    width, height = read_png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"image is {width}x{height}, "
            f"gate wants {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"image is {len(data)} bytes, gate allows at most {MAX_BYTES}"
        )
    return width, height


def load_asset():
    """Read the bundled picture, with a helpful error if it is missing."""
    path = asset_path()
    if not os.path.isfile(path):
        raise FileNotFoundError(f"bundled artwork not found at {path}")
    with open(path, "rb") as handle:
        return handle.read()


def write_entry(data, destination):
    """Write the verified bytes to the output path, making folders.

    The write is atomic: the bytes land in a temporary file in the
    same directory first and are then renamed over the destination,
    so a reader can never observe a half-written entry.  Afterwards
    the file is read back and re-verified, proving that what is on
    disk -- not just what was in memory -- passes the gate.
    """
    directory = os.path.dirname(destination) or "."
    os.makedirs(directory, exist_ok=True)
    handle, temporary = tempfile.mkstemp(
        dir=directory, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.replace(temporary, destination)
    except BaseException:
        if os.path.exists(temporary):
            os.unlink(temporary)
        raise
    with open(destination, "rb") as stream:
        verify_gate(stream.read())


def main():
    """Verify the artwork and place it where the judge will look."""
    data = load_asset()
    width, height = verify_gate(data)
    destination = output_path()
    write_entry(data, destination)
    print(
        f"wrote {destination}: {width}x{height} PNG, "
        f"{len(data)} bytes (limit {MAX_BYTES})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
