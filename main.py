#!/usr/bin/env python3
"""FRIDAY — the world's news of 4 December 2026 on one page.

The finished poster artwork travels inside this repository as a
compressed payload file (payload.b85). This program is its delivery
mechanism: it streams the payload back into bytes, inflates it,
checks the result, and publishes it as entry.png in the directory
the harness points at ($MAKEFUN_OUTPUT_DIR, default /output).

Standard library only. No network. Deterministic output.
Revision note: this payload carries the v2-proven layout with the
grid source lines lifted clear of the card edges.
"""

import base64
import hashlib
import os
import sys
import zlib

PAYLOAD_NAME = "payload.b85"
OUTPUT_NAME = "entry.png"
EXPECTED_SHA256 = "abce0193670dcfd4cbf8b935e7429045baa1954708efdf4ed63c4fa0d5346080"


class PageVault:
    """Rebuilds the poster page from its bundled payload slices."""

    def __init__(self, folder):
        self.folder = folder
        self.buffer = bytearray()

    def feed_line(self, line):
        self.buffer.extend(line.encode("ascii"))

    def load(self):
        path = os.path.join(self.folder, PAYLOAD_NAME)
        with open(path, "r", encoding="ascii") as handle:
            for raw in handle:
                piece = raw.strip()
                if piece:
                    self.feed_line(piece)
        packed = base64.b85decode(bytes(self.buffer))
        return zlib.decompress(packed)


def output_dir():
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(chosen, exist_ok=True)
    return chosen


def publish(page_bytes):
    if EXPECTED_SHA256:
        digest = hashlib.sha256(page_bytes).hexdigest()
        if digest != EXPECTED_SHA256:
            raise SystemExit("payload digest mismatch: " + digest)
    target = os.path.join(output_dir(), OUTPUT_NAME)
    with open(target, "wb") as handle:
        handle.write(page_bytes)
    os.chmod(target, 0o644)
    return target


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    page = PageVault(here).load()
    target = publish(page)
    print("wrote %s (%d bytes)" % (target, len(page)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
