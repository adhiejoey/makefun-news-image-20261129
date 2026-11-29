#!/usr/bin/env python3
"""news-image-20261129: ship the pre-rendered front page to /output.

The make.fun server runs Python 3.13 with the standard library only, so
this entry point does no image rendering itself. The 1024x1024 PNG was
rendered at build time by render.py (agent-written, run locally during
the build with PIL installed) and is shipped in this repository as
entry.png; this script just copies it to the output directory.
"""
import os
import shutil

_HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(_HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst} {os.path.getsize(dst)} bytes")


if __name__ == "__main__":
    main()
