#!/usr/bin/env python3
"""Astral Age Sprint: One Minute of Star Magic.

Hands in the sheet of stills of the entry video: copies keyframes.jpg
(the 8-still sheet made from video.mp4) to /output/entry.png and prints
that path. Standard library only.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    src = os.path.join(HERE, "keyframes.jpg")
    if not os.path.isfile(src):
        raise SystemExit(f"missing sheet: {src} (run build_video.py first)")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
