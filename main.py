"""Deliver the finished front page to the grading harness.

This entry ships its artwork as a ready-made PNG sitting beside this
script.  The program's whole job is to check that picture over once --
right format, right size, right dimensions -- and then carry it,
untouched, into whichever output folder the runner points at.  If the
picture fails any of those checks the run stops loudly instead of
handing over something the judges cannot score.  Nothing here reaches
for the network or for anything outside the standard library.
"""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
BYTE_LIMIT = 1_048_576          # the competition's one-megabyte ceiling
SIDE_LIMIT = 1024               # neither edge of the canvas may exceed this
COPY_BLOCK = 64 * 1024          # bytes moved per pass while copying


def locate_source() -> Path:
    """The picture always travels with this script."""
    return Path(__file__).resolve().parent / "entry.png"


def inspect_picture(picture: Path) -> None:
    """Raise ValueError with a plain reason if the PNG is not legal."""
    if not picture.is_file():
        raise ValueError(f"missing picture file: {picture}")

    weight = picture.stat().st_size
    if weight > BYTE_LIMIT:
        raise ValueError(f"picture weighs {weight} bytes, over the {BYTE_LIMIT} limit")

    with picture.open("rb") as stream:
        head = stream.read(24)

    if len(head) < 24 or not head.startswith(PNG_MAGIC):
        raise ValueError("picture does not start with a PNG signature")

    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    for label, side in (("width", width), ("height", height)):
        if not 1 <= side <= SIDE_LIMIT:
            raise ValueError(f"picture {label} is {side}px, outside 1..{SIDE_LIMIT}")


def pick_destination() -> Path:
    """Honour MAKEFUN_OUTPUT_DIR, else use the conventional /output."""
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def carry_over(source: Path, target: Path) -> None:
    """Copy the picture block by block so the bytes arrive identical."""
    with source.open("rb") as incoming, target.open("wb") as outgoing:
        while True:
            block = incoming.read(COPY_BLOCK)
            if not block:
                break
            outgoing.write(block)


def main() -> int:
    source = locate_source()
    try:
        inspect_picture(source)
    except ValueError as problem:
        print(f"entry refused: {problem}", file=sys.stderr)
        return 1
    carry_over(source, pick_destination())
    return 0


if __name__ == "__main__":
    sys.exit(main())
