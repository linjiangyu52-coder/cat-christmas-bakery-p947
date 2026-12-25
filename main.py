#!/usr/bin/env python3
"""Shutter Down, Ovens Up — a cat secretly running a Christmas bakery.

The picture was generated for this entry: seen through the frosted shop
window past a CLOSED sign, an orange tabby in a flour-dusted apron stands
on a stool with a clipboard, directing a line of gingerbread bakers
between two glowing ovens while no human is anywhere to be seen. The
clock reads about a quarter to three, flour pawprints cross the floor,
and the cat has just glanced toward the viewer, caught in the act.

This program validates the picture against the contest gate (a whole
PNG or JPEG, at most 1 MiB, 1024 by 1024 pixels) and copies it to
/output/entry.png for the judge. It reads nothing from the network and
writes the same bytes on every run.
"""

import os
import pathlib
import shutil
import struct

MAX_BYTES = 1_048_576  # the gate's 1 MiB cap
EXPECTED_SIZE = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg does not start with a JPEG signature")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG marker at offset {pos}")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame, carries the size
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment found in picture.jpg")


def check_gate(picture: pathlib.Path) -> bytes:
    data = picture.read_bytes()
    if not data:
        raise ValueError("picture.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture.jpg is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"picture.jpg is {size[0]}x{size[1]}, gate wants 1024x1024")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("picture.jpg is truncated: no JPEG end marker")
    return data


def main() -> None:
    here = pathlib.Path(__file__).resolve().parent
    picture = here / "picture.jpg"
    data = check_gate(picture)
    out_dir = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(picture, target)
    written = target.read_bytes()
    assert written == data, "output differs from the checked picture"
    print(f"wrote {target} ({len(data)} bytes, 1024x1024 JPEG, gate-ok)")


if __name__ == "__main__":
    main()
