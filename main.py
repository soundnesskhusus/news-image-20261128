#!/usr/bin/env python3
"""Evening-edition entrypoint: validate entry.png, deliver it.

Reads the front page drawn by draw.py, checks it end to end — PNG
signature, every chunk's CRC, IHDR geometry, the inflated IDAT
stream, and a full scanline unfilter — then copies the exact bytes
to MAKEFUN_OUTPUT_DIR/entry.png and re-reads the copy to prove the
delivery is byte-identical. Exits non-zero on any failure.
"""
import hashlib
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
EXPECT_W, EXPECT_H = 1024, 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
# sha256 of the v1 (daytime) edition image: this evening edition must
# never be byte-identical to it, or the refresh would be a no-op.
V1_DIGEST = "11a3c4aa2602bfc8e240606ba703482b56b55fef4cac7fe4332e8c46b39e28da"


def distinct_from_v1(digest):
    """Refuse when the drawn page is still the v1 image."""
    if digest == V1_DIGEST:
        raise ValueError("entry.png is byte-identical to the v1 image")
    return True


def paeth(left, above, upper_left):
    """PNG Paeth predictor: nearest of left/above/upper-left."""
    guess = left + above - upper_left
    d_left = abs(guess - left)
    d_above = abs(guess - above)
    d_corner = abs(guess - upper_left)
    if d_left <= d_above and d_left <= d_corner:
        return left
    if d_above <= d_corner:
        return above
    return upper_left


def unfilter_scanlines(raw, width, height, bpp):
    """Reverse PNG filters (0-4) over the inflated IDAT bytes."""
    stride = width * bpp
    rows = []
    prev = bytearray(stride)
    pos = 0
    for _ in range(height):
        ftype = raw[pos]
        pos += 1
        cur = bytearray(raw[pos:pos + stride])
        pos += stride
        if ftype == 1:  # Sub
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 0xFF
        elif ftype == 2:  # Up
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 0xFF
        elif ftype == 3:  # Average
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + prev[i]) // 2)) & 0xFF
        elif ftype == 4:  # Paeth
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                corner = prev[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + paeth(left, prev[i], corner)) & 0xFF
        elif ftype != 0:
            raise ValueError(f"unknown scanline filter {ftype}")
        rows.append(bytes(cur))
        prev = cur
    return rows


def walk_chunks(data):
    """Walk PNG chunks; verify length, type, CRC; collect IDAT bytes."""
    if data[:8] != PNG_MAGIC:
        raise ValueError("bad PNG signature")
    pos = 8
    idat = bytearray()
    seen = {"IHDR": False, "IEND": False}
    ihdr = None
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header")
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if len(body) != length or pos + 12 + length > len(data):
            raise ValueError(f"truncated chunk {ctype!r}")
        stored_crc, = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        actual_crc = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError(f"CRC mismatch in {ctype!r}")
        name = ctype.decode("latin-1")
        if name == "IHDR":
            if seen["IHDR"]:
                raise ValueError("duplicate IHDR")
            seen["IHDR"] = True
            ihdr = struct.unpack(">IIBBBBB", body)
        elif name == "IDAT":
            idat.extend(body)
        elif name == "IEND":
            seen["IEND"] = True
            if pos + 12 + length != len(data):
                raise ValueError("trailing bytes after IEND")
            break
        pos += 12 + length
    if not seen["IHDR"] or not seen["IEND"]:
        raise ValueError("missing IHDR or IEND")
    return ihdr, bytes(idat)


def check_pixels(rows, width, height):
    """Prove the page is not blank: sample a grid, count distinct colours."""
    colours = set()
    for yy in range(0, height, 32):
        row = rows[yy]
        for xx in range(0, width, 32):
            off = xx * 3
            colours.add(row[off:off + 3])
    if len(colours) < 12:
        raise ValueError(f"image looks blank: only {len(colours)} colours sampled")
    return len(colours)


def validate(path):
    with open(path, "rb") as fh:
        data = fh.read()
    (width, height, depth, colour, comp, filt, interlace), idat = walk_chunks(data)
    if (width, height) != (EXPECT_W, EXPECT_H):
        raise ValueError(f"expected {EXPECT_W}x{EXPECT_H}, got {width}x{height}")
    if depth != 8 or colour != 2:
        raise ValueError(f"expected 8-bit RGB, got depth={depth} colour={colour}")
    if comp != 0 or filt != 0 or interlace != 0:
        raise ValueError("unexpected compression/filter/interlace flags")
    raw = zlib.decompress(idat)
    if len(raw) != height * (1 + width * 3):
        raise ValueError(f"inflated size {len(raw)} does not match IHDR")
    rows = unfilter_scanlines(raw, width, height, 3)
    n_colours = check_pixels(rows, width, height)
    digest = hashlib.sha256(data).hexdigest()
    distinct_from_v1(digest)
    return digest, n_colours, len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    digest, n_colours, n_bytes = validate(SOURCE)
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(SOURCE, "rb") as src, open(target, "wb") as dst:
        dst.write(src.read())
    with open(target, "rb") as fh:
        again = fh.read()
    if hashlib.sha256(again).hexdigest() != digest:
        raise ValueError("delivered copy digest differs from source")
    print(f"entry.png OK: {EXPECT_W}x{EXPECT_H} RGB, {n_bytes} bytes, "
          f"{n_colours} sampled colours, sha256 {digest}")
    print(f"delivered to {target} (byte-identical)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, zlib.error) as exc:
        print(f"entrypoint failed: {exc}", file=sys.stderr)
        sys.exit(1)


