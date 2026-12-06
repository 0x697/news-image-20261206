#!/usr/bin/env python3
"""news-image-20261206 entrypoint (Python 3.13, standard library only).

The entry is a program that writes one image to /output/entry.png. The
image itself is drawn by draw_news.py (same repository) and held here as
entry.png; this program copies it to the output directory, so both runs
write the same bytes with no network. Outside the grader's container,
MAKEFUN_OUTPUT_DIR stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def picture_size(data):
    """Width and height from a PNG IHDR or a JPEG frame header, else None."""
    if data[:8] == PNG_MAGIC and len(data) >= 24 and data[12:16] == b"IHDR":
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
        return width, height
    if len(data) >= 3 and data[0] == 0xFF and data[1] == 0xD8 and data[2] == 0xFF:
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            marker = data[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height = int.from_bytes(data[at + 5:at + 7], "big")
                width = int.from_bytes(data[at + 7:at + 9], "big")
                return width, height
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + int.from_bytes(data[at + 2:at + 4], "big")
    return None


def gate_problems(path, data):
    """Each gate limit the picture is past, one line each; none when inside."""
    name = path.name
    size = picture_size(data)
    found = []
    if len(data) > MAX_BYTES:
        found.append(
            "picture cap: %s is %s bytes (max %s)"
            % (name, f"{len(data):,}", f"{MAX_BYTES:,}")
        )
    if size is None:
        found.append(
            "picture: %s is neither a PNG nor a JPEG whose size can be read"
            % name
        )
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        found.append(
            "picture cap: %s is %dx%d pixels (max %dx%d)"
            % (name, size[0], size[1], MAX_WIDTH, MAX_HEIGHT)
        )
    elif size[0] < 1 or size[1] < 1:
        found.append(
            "picture cap: %s is %dx%d pixels (min 1x1)" % (name, size[0], size[1])
        )
    if not found:
        return []
    facts = (
        "%s bytes" % f"{len(data):,}"
        if size is None
        else "%s bytes, %dx%d pixels" % (f"{len(data):,}", size[0], size[1])
    )
    head = "main.py: copied %s (%s), but the gate refuses it (%d reason%s):" % (
        name,
        facts,
        len(found),
        "" if len(found) == 1 else "s",
    )
    return [head] + ["  " + line for line in found]


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(src, dest)
    data = src.read_bytes()
    # Prove the copy is exact: the gate runs this program twice and both
    # runs must write the same bytes, so a short copy is a hard failure.
    copied = dest.read_bytes()
    if copied != data:
        print("main.py: copied entry.png does not match the source", file=sys.stderr)
        sys.exit(1)
    problems = gate_problems(src, data)
    for line in problems:
        print(line, file=sys.stderr)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
