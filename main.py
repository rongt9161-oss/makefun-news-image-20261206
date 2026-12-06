#!/usr/bin/env python3
"""Deliver the finished poster for the make.fun bounty
"Sum up 6 December's world news in one image" (news-image-20261206).

The artwork itself ships in this repository as entry.png: a 1024x1024
front page carrying the six biggest world-news stories first reported
on Sunday 6 December 2026, each checked against a named source:

  1. Ukraine hits a cruise-missile fuel plant in Tver (Kyiv Independent)
  2. A shark attack kills a surfer off the NSW south coast (The Guardian)
  3. Sam Short and Jenna Forrester strike world gold in Beijing (ABC News)
  4. Anthony Albanese vows to fight the 2028 election as PM (The Guardian)
  5. Isack Hadjar takes his maiden F1 pole in Abu Dhabi (ABC News)
  6. Jess Wilson orders a review of the Suburban Rail Loop (ABC News)

How this script behaves (the bounty contract):

  * Run it as `python main.py` or `python3 main.py`.
  * It reads MAKEFUN_OUTPUT_DIR from the environment and writes the
    poster there as entry.png, the name the bounty requires
    (/output/entry.png).
  * Standard library only; no network access; the same input always
    produces the same output bytes.

Before anything is written, entry.png is checked end to end: the PNG
signature, IHDR as the first chunk, 1024x1024 dimensions, 8-bit depth,
colour type 2 (RGB) or 6 (RGBA), no interlacing, a chunk-by-chunk walk
verifying every CRC, a present and empty IEND with nothing after it, and
an IDAT payload of at least 10,000 bytes so a blank or truncated file
cannot slip through.

The validated bytes are written to a temporary file inside the output
directory, flushed and fsynced, widened to mode 0644 (the grader reads
the result as a different user, and mkstemp defaults to 0600), read back
and byte-compared with the source, and only then atomically renamed to
entry.png, the file the bounty judges at /output/entry.png.
"""

import hashlib
import os
import struct
import sys
import tempfile
import zlib

IMAGE_WIDTH = 1024
IMAGE_HEIGHT = 1024
IMAGE_DEPTH = 8
IMAGE_COLOURS = (2, 6)
IDAT_FLOOR = 10_000
SOURCE_FILE = "entry.png"
TARGET_FILE = "entry.png"

SIGNATURE = b"\x89PNG\r\n\x1a\n"


class PosterError(Exception):
    """Raised when the bundled poster fails validation."""


def abort(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_png(blob):
    """Walk the PNG and raise PosterError on the first problem found."""
    if blob[: len(SIGNATURE)] != SIGNATURE:
        raise PosterError("bad PNG signature")

    pos = len(SIGNATURE)
    idat_bytes = 0
    saw_header = False
    saw_end = False

    while pos < len(blob):
        if pos + 8 > len(blob):
            raise PosterError("chunk header cut off mid-file")
        (size,) = struct.unpack(">I", blob[pos : pos + 4])
        kind = blob[pos + 4 : pos + 8]
        body_start = pos + 8
        body_end = body_start + size
        if body_end + 4 > len(blob):
            raise PosterError(
                "chunk %r runs past the end of the file"
                % kind.decode("latin1", "replace")
            )
        body = blob[body_start:body_end]
        (stored_crc,) = struct.unpack(">I", blob[body_end : body_end + 4])
        actual_crc = zlib.crc32(kind + body) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            raise PosterError(
                "CRC mismatch in chunk %r" % kind.decode("latin1", "replace")
            )

        if not saw_header:
            if kind != b"IHDR":
                raise PosterError("first chunk is not IHDR")
            if size != 13:
                raise PosterError("IHDR is %d bytes, expected 13" % size)
            (w, h, depth, colour, comp, filt, lace) = struct.unpack(
                ">IIBBBBB", body
            )
            if (w, h) != (IMAGE_WIDTH, IMAGE_HEIGHT):
                raise PosterError(
                    "poster is %dx%d, expected %dx%d"
                    % (w, h, IMAGE_WIDTH, IMAGE_HEIGHT)
                )
            if depth != IMAGE_DEPTH:
                raise PosterError("bit depth %d, expected %d" % (depth, IMAGE_DEPTH))
            if colour not in IMAGE_COLOURS:
                raise PosterError(
                    "colour type %d, expected one of %r" % (colour, IMAGE_COLOURS)
                )
            if comp != 0:
                raise PosterError("compression method %d, expected 0" % comp)
            if filt != 0:
                raise PosterError("filter method %d, expected 0" % filt)
            if lace != 0:
                raise PosterError("interlaced PNGs are not accepted")
            saw_header = True

        if kind == b"IDAT":
            idat_bytes += size
        elif kind == b"IEND":
            if size != 0:
                raise PosterError("IEND must be empty")
            if body_end + 4 != len(blob):
                raise PosterError("bytes found after IEND")
            saw_end = True
            break

        pos = body_end + 4

    if not saw_header:
        raise PosterError("no IHDR chunk found")
    if not saw_end:
        raise PosterError("no IEND chunk found")
    if idat_bytes < IDAT_FLOOR:
        raise PosterError(
            "IDAT payload only %d bytes, below the %d-byte floor"
            % (idat_bytes, IDAT_FLOOR)
        )


def deliver(blob, out_dir):
    """Write `blob` to out_dir/entry.png via a temp file + atomic rename."""
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, TARGET_FILE)
    handle, tmp_name = tempfile.mkstemp(
        dir=out_dir, prefix=".output-", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(blob)
            stream.flush()
            os.fsync(stream.fileno())
        # The grader reads as another user; mkstemp leaves 0600, so the
        # permissions must be widened before the rename happens.
        os.chmod(tmp_name, 0o644)
        with open(tmp_name, "rb") as stream:
            if stream.read() != blob:
                abort("temporary copy differs from the source poster")
        os.replace(tmp_name, target)
        # Confirm the renamed file on disk is exactly what was validated.
        with open(target, "rb") as stream:
            if stream.read() != blob:
                abort("final output differs from the source poster")
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return target


def run():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        abort("MAKEFUN_OUTPUT_DIR is not set")

    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_FILE)
    if not os.path.isfile(source_path):
        abort("poster not found: %s" % source_path)

    with open(source_path, "rb") as stream:
        blob = stream.read()

    try:
        check_png(blob)
    except PosterError as exc:
        abort("poster failed validation: %s" % exc)

    target = deliver(blob, out_dir)
    digest = hashlib.sha256(blob).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (target, len(blob), digest))
    return 0


if __name__ == "__main__":
    sys.exit(run())
