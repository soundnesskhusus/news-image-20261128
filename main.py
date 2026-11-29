#!/usr/bin/env python3
"""Entrypoint for the 28 Nov 2026 world-news image.

Validates entry.png chunk by chunk (signature, CRCs, IHDR size and
colour type), inflates the IDAT data, reverses the PNG scanline
filters, samples a few pixels as a sanity check, then copies the file
byte for byte into MAKEFUN_OUTPUT_DIR and re-reads the copy to prove
it landed intact. Exits non-zero on any failed check.
"""

import hashlib
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
WANT_W, WANT_H = 1024, 1024


def fail(msg):
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def read_chunks(path):
    """Yield (type, data) for every chunk, verifying each CRC."""
    raw = open(path, "rb").read()
    if len(raw) > MAX_BYTES:
        fail(f"entry.png is {len(raw)} bytes, over the 1 MiB cap")
    if raw[:8] != PNG_MAGIC:
        fail("bad PNG signature")
    pos, seen = 8, []
    while pos < len(raw):
        if pos + 8 > len(raw):
            fail("truncated chunk header")
        length, ctype = struct.unpack(">I4s", raw[pos:pos + 8])
        end = pos + 8 + length + 4
        if end > len(raw):
            fail(f"chunk {ctype!r} runs past end of file")
        data = raw[pos + 8:pos + 8 + length]
        stored_crc, = struct.unpack(">I", raw[pos + 8 + length:end])
        actual_crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail(f"chunk {ctype!r} CRC mismatch")
        seen.append((ctype.decode("latin-1"), data))
        pos = end
        if ctype == b"IEND":
            break
    if pos != len(raw):
        fail("trailing bytes after IEND")
    if not seen or seen[-1][0] != "IEND":
        fail("missing IEND chunk")
    if sum(1 for name, _ in seen if name == "IHDR") != 1:
        fail("expected exactly one IHDR chunk")
    if len(raw) < 10_000:
        fail(f"entry.png is only {len(raw)} bytes — suspiciously small")
    return raw, seen


def parse_header(chunks):
    """Check the IHDR: 1024x1024, 8-bit, RGB or RGBA, standard methods."""
    by_type = {}
    for name, data in chunks:
        by_type.setdefault(name, []).append(data)
    if "IHDR" not in by_type or chunks[0][0] != "IHDR":
        fail("IHDR must be the first chunk")
    ihdr = by_type["IHDR"][0]
    if len(ihdr) != 13:
        fail(f"IHDR is {len(ihdr)} bytes, expected 13")
    w, h, depth, ctype, comp, filt, interlace = struct.unpack(
        ">IIBBBBB", ihdr)
    if (w, h) != (WANT_W, WANT_H):
        fail(f"image is {w}x{h}, expected {WANT_W}x{WANT_H}")
    if depth != 8:
        fail(f"bit depth {depth}, expected 8")
    if ctype not in (2, 6):
        fail(f"colour type {ctype}, expected 2 (RGB) or 6 (RGBA)")
    if comp != 0 or filt != 0 or interlace != 0:
        fail("non-standard compression, filter or interlace method")
    if "IDAT" not in by_type:
        fail("no IDAT chunk")
    channels = 3 if ctype == 2 else 4
    return w, h, channels


def paeth(left, up, up_left):
    """The Paeth predictor used by PNG filter type 4."""
    est = left + up - up_left
    d_left = abs(est - left)
    d_up = abs(est - up)
    d_diag = abs(est - up_left)
    if d_left <= d_up and d_left <= d_diag:
        return left
    if d_up <= d_diag:
        return up
    return up_left


def rebuild_rows(blob, width, height, channels):
    """Inflate IDAT data and undo the per-row filters."""
    stride = width * channels
    try:
        flat = zlib.decompress(blob)
    except zlib.error as exc:
        fail(f"IDAT inflate failed: {exc}")
    if len(flat) != height * (stride + 1):
        fail(f"inflated {len(flat)} bytes, expected "
             f"{height * (stride + 1)}")
    rows, prev = [], bytearray(stride)
    for r in range(height):
        ftype = flat[r * (stride + 1)]
        cur = bytearray(flat[r * (stride + 1) + 1:(r + 1) * (stride + 1)])
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(channels, stride):
                cur[i] = (cur[i] + cur[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = cur[i - channels] if i >= channels else 0
                cur[i] = (cur[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = cur[i - channels] if i >= channels else 0
                up_left = prev[i - channels] if i >= channels else 0
                cur[i] = (cur[i] + paeth(left, prev[i], up_left)) & 0xFF
        else:
            fail(f"row {r}: unknown filter type {ftype}")
        rows.append(bytes(cur))
        prev = cur
    return rows


def sample_pixels(rows, width, height, channels):
    """Average brightness at five probe points (corners + centre)."""
    probes = [(0, 0), (width - 1, 0), (0, height - 1),
              (width - 1, height - 1), (width // 2, height // 2)]
    total = 0
    for x, y in probes:
        off = x * channels
        px = rows[y][off:off + 3]
        total += sum(px) // 3
        print(f"  pixel ({x},{y}): rgb={tuple(px)}")
    print(f"  mean probe brightness: {total // len(probes)}")


def main():
    raw, chunks = read_chunks(SOURCE)
    width, height, channels = parse_header(chunks)
    blob = b"".join(data for name, data in chunks if name == "IDAT")
    rows = rebuild_rows(blob, width, height, channels)
    print(f"OK: {width}x{height} PNG, {len(chunks)} chunks, "
          f"{len(raw)} bytes, {channels} channels")
    sample_pixels(rows, width, height, channels)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(raw)
    copy = open(dest, "rb").read()
    if hashlib.sha256(copy).hexdigest() != hashlib.sha256(raw).hexdigest():
        fail("copied file does not match the source")
    print(f"OK: copied to {dest} "
          f"(sha256 {hashlib.sha256(copy).hexdigest()[:16]}...)")
    print("VALIDATION PASSED")


if __name__ == "__main__":
    main()
