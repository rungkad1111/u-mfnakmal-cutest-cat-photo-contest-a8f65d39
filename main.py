"""Entry for make.fun u-mfnakmal-cutest-cat-photo-contest-a8f65d39.

"The Sleepy Blep": a tiny ginger kitten fast asleep with its chin resting on
its folded front paws, sleepy half-lidded amber eyes, the tiniest tip of a
pink tongue peeking out, wrapped snugly in a cream knitted blanket in warm
golden-hour window light.

The picture was generated in-session with the media tool and committed as
entry.png (JPEG bytes, 1024x1024, ~174 KB — under the 1 MiB gate). This file
is the only thing the grader runs: it copies the pre-rendered image into the
output directory. Stdlib only — Pillow is not available in the grading
sandbox, so this program uses no PIL, no network, and no image decoding at
all; it just copies bytes.
"""

import hashlib
import os
import shutil
import struct

MAX_BYTES = 1_048_576
MAX_DIM = 1024


def _jpeg_dimensions(data: bytes) -> tuple:
    """Return (width, height) of a JPEG from its SOF marker (stdlib only).

    Raises ValueError when the bytes are not a whole JPEG with a frame header.
    """
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 9 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if size < 2 or pos + 2 + size > len(data):
            raise ValueError("corrupt JPEG segment")
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + size
    raise ValueError("no JPEG frame header found")


def _validate_gate(data: bytes) -> tuple:
    """Validate the committed picture against the platform gate.

    Gate: a whole PNG or JPEG, at most 1 MiB and 1024 by 1024 pixels.
    This entry ships JPEG bytes, so the check reads the JPEG frame header.
    """
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    width, height = _jpeg_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"entry.png is {width}x{height}, over the 1024x1024 gate")
    return width, height


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()
    width, height = _validate_gate(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    # Self-check: the output must be byte-identical to the committed picture,
    # so a partial or failed copy can never pass the gate silently.
    if _sha256(dst) != _sha256(src):
        raise SystemExit("entry.png copy failed verification")
    print(f"entry.png OK: {width}x{height}, {len(data)} bytes (gate: <=1024x1024, <=1 MiB)")


if __name__ == "__main__":
    main()
