"""Validate the pre-rendered entry.png and copy it to the output directory.

Stdlib only (hashlib/os/shutil/struct/sys). The grader runs this in a stock
python:3.13 image with no Pillow and a read-only /bot, so this program never
imports third-party packages and never regenerates the image: it validates the
PNG structure with a hand-rolled chunk walk (magic bytes, IHDR size and
colour type, per-chunk CRC, required chunks, clean IEND) and copies the file
byte-identically to $MAKEFUN_OUTPUT_DIR/entry.png.
"""
import hashlib
import os
import shutil
import struct
import sys

# Table-driven CRC-32 (same result as zlib.crc32), pure stdlib.
_CRC_TABLE = []
for _n in range(256):
    _c = _n
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _CRC_TABLE.append(_c)


def crc32(data):
    crc = 0xFFFFFFFF
    for b in data:
        crc = _CRC_TABLE[(crc ^ b) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def fail(msg):
    print("main.py: " + msg, file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        return fail("entry.png missing")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return fail("not a PNG")
    pos = 8
    seen_ihdr = False
    seen_idat = False
    seen_iend = False
    width = height = 0
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return fail("truncated chunk")
        body = data[pos + 4:end - 4]
        stored = struct.unpack(">I", data[end - 4:end])[0]
        if crc32(body) != stored:
            return fail("bad CRC in chunk " + ctype.decode("latin1"))
        if ctype == b"IHDR":
            if seen_ihdr:
                return fail("duplicate IHDR")
            seen_ihdr = True
            width, height, depth, ctype_no = struct.unpack(
                ">IIBB", data[pos + 8:pos + 18])
            if (width, height) != (1024, 1024):
                return fail("wrong size %dx%d" % (width, height))
            if depth != 8 or ctype_no != 2:
                return fail("expected 8-bit RGB")
        elif ctype == b"IDAT":
            seen_idat = True
        elif ctype == b"IEND":
            seen_iend = True
            if end != len(data):
                return fail("trailing data after IEND")
            break
        pos = end
    if not (seen_ihdr and seen_idat and seen_iend):
        return fail("missing required chunks")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    with open(dst, "rb") as f:
        copied = f.read()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        return fail("copy mismatch")
    print("main.py: entry.png OK (%dx%d), copied to %s" % (width, height, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
