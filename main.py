#!/usr/bin/env python3
"""Entry point for the news-image-20261206 grader.

The front page is pre-rendered by draw.py and shipped as entry.png.
This script only copies that file to the grader's output directory, so
two runs produce byte-identical output.  Standard library only, no
network, no reading from anywhere else.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv):
    target_dir = argv[1] if len(argv) > 1 else "output"
    os.makedirs(target_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(target_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst)


if __name__ == "__main__":
    main(sys.argv)
