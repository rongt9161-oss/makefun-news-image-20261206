"""Entry program for the make.fun bounty "Sum up 6 December's world news
in one image" (competition news-image-20261206).

The artwork ships in this repository as ``entry.png``: a 1024x1024
front-page poster of the six biggest verified world-news stories first
reported on Sunday 6 December 2026:

  1. Ukraine strikes the Redkino plant in Tver Oblast, a site making
     fuel for Russian cruise missiles (Kyiv Independent).
  2. A surfer is killed in a shark attack at Handkerchief Beach, south
     of Narooma on the NSW south coast (The Guardian).
  3. Sam Short (800m freestyle) and Jenna Forrester (400m medley) win
     world short course gold for Australia in Beijing (ABC News).
  4. Anthony Albanese vows to lead Labor into the 2028 federal
     election as prime minister (The Guardian).
  5. Isack Hadjar takes his first Formula 1 pole in Abu Dhabi, with
     Oscar Piastri fifth (ABC News).
  6. Victoria's new premier Jess Wilson orders a review of the
     Suburban Rail Loop's first stage (ABC News).

Contract with the grader:

  * The harness sets MAKEFUN_OUTPUT_DIR; the poster must land in that
    directory as ``output.png``.
  * Standard library only, no network, and two runs must produce byte
    identical output, so the program is a pure copy of the bundled
    poster after a strict structural inspection of its PNG bytes.

The inspection walks every chunk, verifies each CRC, requires a
1024x1024 non-interlaced 8-bit colour image, and insists on a healthy
IDAT payload, so a truncated or lookalike file can never be delivered.
"""

import hashlib
import os
import struct
import sys
import tempfile
import zlib
from pathlib import Path

POSTER_NAME = "entry.png"
DELIVERED_NAME = "output.png"
OUTPUT_ENV_VAR = "MAKEFUN_OUTPUT_DIR"

SIGNATURE = b"\x89PNG\r\n\x1a\n"
CANVAS = 1024
BIT_DEPTH = 8
COLOUR_TYPES_OK = frozenset((2, 6))
IDAT_FLOOR = 10_000


class PosterError(Exception):
    """The bundled poster failed its structural inspection."""


def iter_chunks(blob):
    """Yield (kind, payload) for each PNG chunk after the signature.

    Raises PosterError on a bad signature, a truncated chunk, or a CRC
    mismatch. Stops after IEND; the caller checks for trailing bytes.
    """
    if blob[: len(SIGNATURE)] != SIGNATURE:
        raise PosterError("missing PNG signature")
    pos = len(SIGNATURE)
    while pos < len(blob):
        if pos + 8 > len(blob):
            raise PosterError("chunk header runs past the end of the file")
        (size,) = struct.unpack_from(">I", blob, pos)
        kind = blob[pos + 4 : pos + 8]
        body = blob[pos + 8 : pos + 8 + size]
        if len(body) != size or pos + 12 + size > len(blob):
            raise PosterError(f"chunk {kind!r} is truncated")
        (stored_crc,) = struct.unpack_from(">I", blob, pos + 8 + size)
        if zlib.crc32(kind + body) & 0xFFFFFFFF != stored_crc:
            raise PosterError(f"CRC mismatch in chunk {kind!r}")
        yield kind, body, pos + 12 + size
        pos += 12 + size
        if kind == b"IEND":
            return
    raise PosterError("no IEND chunk found")


def inspect_poster(blob):
    """Validate the poster bytes; return the total IDAT payload size."""
    if len(blob) > 1_048_576:
        raise PosterError(
            f"poster is {len(blob)} bytes, over the 1 MiB contest cap"
        )
    idat_bytes = 0
    saw_iend = False
    for index, (kind, body, end) in enumerate(iter_chunks(blob)):
        if index == 0:
            if kind != b"IHDR" or len(body) != 13:
                raise PosterError("first chunk must be a 13-byte IHDR")
            width, height, depth, colour, comp, filt, lace = struct.unpack(
                ">IIBBBBB", body
            )
            if (width, height) != (CANVAS, CANVAS):
                raise PosterError(f"poster is {width}x{height}, not 1024x1024")
            if depth != BIT_DEPTH:
                raise PosterError(f"bit depth is {depth}, not 8")
            if colour not in COLOUR_TYPES_OK:
                raise PosterError(f"colour type {colour} is not 2 or 6")
            if comp != 0 or filt != 0:
                raise PosterError("unknown compression or filter method")
            if lace != 0:
                raise PosterError("interlaced posters are not accepted")
        elif kind == b"IDAT":
            idat_bytes += len(body)
        elif kind == b"IEND":
            saw_iend = True
            if end != len(blob):
                raise PosterError("bytes trail the IEND chunk")
    if not saw_iend:
        raise PosterError("poster has no IEND chunk")
    if idat_bytes < IDAT_FLOOR:
        raise PosterError(f"IDAT payload is only {idat_bytes} bytes")
    return idat_bytes


def deliver(blob, out_dir):
    """Copy the poster into out_dir as output.png, atomically.

    The bytes go to a scratch file in the same directory, are flushed to
    disk, widened to mode 0644 (the grader reads the output as another
    user, and a fresh scratch file starts at 0600), read back for a
    byte comparison, and only then renamed over the final name.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / DELIVERED_NAME
    fd, scratch = tempfile.mkstemp(dir=out_dir, prefix=".poster-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(blob)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(scratch, 0o644)
        if Path(scratch).read_bytes() != blob:
            raise PosterError("read-back of the copied poster differs")
        os.replace(scratch, target)
    except BaseException:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise
    return target


def main():
    out_value = os.environ.get(OUTPUT_ENV_VAR)
    if not out_value:
        print(f"error: {OUTPUT_ENV_VAR} is not set", file=sys.stderr)
        return 1

    poster_path = Path(__file__).resolve().parent / POSTER_NAME
    if not poster_path.is_file():
        print(f"error: bundled poster not found at {poster_path}",
              file=sys.stderr)
        return 1

    blob = poster_path.read_bytes()
    try:
        inspect_poster(blob)
        target = deliver(blob, Path(out_value))
    except PosterError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(blob).hexdigest()
    print(f"delivered {target} ({len(blob)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
