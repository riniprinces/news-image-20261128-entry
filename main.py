#!/usr/bin/env python3
"""Copy the pre-rendered newspaper image to the grader output folder.

The newspaper for Saturday 28 November 2026 is stored in this repo as
``entry.png`` (30 stories: Kunar school blast, Taiwan votes, drone war
over Moscow, and more).  This program copies that file, byte for byte,
to ``$MAKEFUN_OUTPUT_DIR/entry.png``.

Why a copier instead of a renderer?  The grading environment runs the
program in a minimal Python image with no third-party packages, so
rendering with Pillow cannot work there.  Shipping the finished image
and copying it with the standard library is the simplest entry the kit
rules describe, and it is fully deterministic.

Behaviour:
  * reads ``entry.png`` sitting next to this file;
  * writes a fresh ``entry.png`` into ``$MAKEFUN_OUTPUT_DIR``
    (default ``/output``) using mode ``"wb"``;
  * prints the destination path and byte count, then exits 0.
"""

import os
import sys


def copy_image(source_path, output_dir):
    """Copy ``source_path`` to a fresh ``entry.png`` in ``output_dir``.

    Returns the destination path and the number of bytes written.
    """
    with open(source_path, "rb") as source:
        payload = source.read()

    destination = os.path.join(output_dir, "entry.png")
    with open(destination, "wb") as target:
        target.write(payload)

    return destination, len(payload)


def resolve_paths():
    """Work out the shipped image path and the output directory."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(base_dir, "entry.png")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return shipped, output_dir


def main():
    shipped, output_dir = resolve_paths()
    destination, size = copy_image(shipped, output_dir)
    print("wrote {} ({} bytes)".format(destination, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
