# -*- coding: utf-8 -*-
"""Rigenera i PDF Explanation dei lab dai sorgenti versionati.

Ogni lab ha il suo docs/labs/<lab>/build_explanation.py; i diagrammi vengono rifatti
dai .drawio del repo (vedi tools/labdoc.py).

Uso, con il Python di Windows (servono reportlab e pillow):
    python tools/build_pdfs.py                 tutti i lab
    python tools/build_pdfs.py by-proxy        solo i lab indicati
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABS_DIR = os.path.join(ROOT, "docs", "labs")


def all_labs():
    return sorted(d for d in os.listdir(LABS_DIR)
                  if os.path.isfile(os.path.join(LABS_DIR, d, "build_explanation.py")))


def main():
    labs = sys.argv[1:] or all_labs()
    for lab in labs:
        script = os.path.join(LABS_DIR, lab, "build_explanation.py")
        if not os.path.isfile(script):
            sys.exit("lab sconosciuto o senza build_explanation.py: " + lab)
        subprocess.run([sys.executable, script], check=True)
        print("ok", lab)


if __name__ == "__main__":
    main()
