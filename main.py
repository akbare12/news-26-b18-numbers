#!/usr/bin/env python3
"""Grader entry point for make.fun bounty news-image-20261126 (entry b18).

The grader runs in a stdlib-only image: no PIL, no numpy, nothing beyond
the Python standard library may be imported here. Importing anything else
fails the run (ModuleNotFoundError) before any image is produced, so this
module imports exactly three stdlib modules: os, shutil and sys.

The image itself is NOT rendered here. It is rendered at build time by
gen.py (which uses Pillow) and committed to this repo as entry.png; this
module only copies that pre-rendered file into the output directory the
grader provides through the MAKEFUN_OUTPUT_DIR environment variable.

Contract, verified by the stdlib-venv simulation before submit:
  * source entry.png sits next to this file in the repo (read-only is fine);
  * destination is os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', 'out'),
    'entry.png') -- never a path next to main.py, the grader cwd differs;
  * the copy is byte-identical to the committed file (checked below);
  * exit code is 0 on success and non-zero with a message on stderr if the
    source is missing, the output directory cannot be created, or the copy
    does not verify.

Usage (grader):  python3 main.py
Usage (local):   MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
"""
import os
import shutil
import sys

ENTRY = "entry.png"

# The bounty caps the entry at 1 MiB; refuse to hand the grader an oversize file.
MAX_BYTES = 1024 * 1024

# PNG files start with this 8-byte signature; checking it catches a
# truncated or accidentally replaced entry.png before the grader does.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Print an error to stderr and exit non-zero (grader-visible failure)."""
    print("main.py: error: %s" % message, file=sys.stderr)
    return 1


def locate_source():
    """Absolute path of entry.png sitting next to this file in the repo."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ENTRY)


def destination_path():
    """Output path from MAKEFUN_OUTPUT_DIR, defaulting to ./out/entry.png."""
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(outdir, ENTRY), outdir


def verify_copy(src, dst):
    """Byte-compare source and destination; also check the PNG signature."""
    with open(src, "rb") as fh:
        src_bytes = fh.read()
    with open(dst, "rb") as fh:
        dst_bytes = fh.read()
    if src_bytes != dst_bytes:
        return "copied file differs from %s" % src
    if not dst_bytes.startswith(PNG_MAGIC):
        return "copied file is not a PNG (bad magic bytes)"
    if len(dst_bytes) == 0:
        return "copied file is empty"
    return None


def main():
    src = locate_source()
    if not os.path.isfile(src):
        return fail("source image not found: %s" % src)
    dst, outdir = destination_path()
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output dir %s: %s" % (outdir, exc))
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        return fail("copy %s -> %s failed: %s" % (src, dst, exc))
    problem = verify_copy(src, dst)
    if problem is not None:
        return fail(problem)
    size = os.path.getsize(dst)
    if size > MAX_BYTES:
        return fail("output %d bytes exceeds the 1 MiB entry cap" % size)
    print("main.py: copied %s -> %s (%d bytes, verified byte-identical)" % (src, dst, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
