# -*- coding: utf-8 -*-
"""Percorsi comuni per gli script che generano i PDF Explanation dei lab.

Ogni docs/labs/<lab>/build_explanation.py prende da qui la cartella del lab e la
funzione diagram(), che trasforma un .drawio del repo in PNG dentro build/diagrams/
(cartella ignorata da git) e restituisce il percorso del PNG. Cosi' il diagramma nel
PDF esce sempre dal .drawio versionato, mai da un'immagine vecchia.

Va eseguito con il Python di Windows: il renderer usa i font Arial di Windows e con
un altro sistema i diagrammi uscirebbero diversi.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_DIR = os.path.join(ROOT, "build", "diagrams")
RENDERER = os.path.join(ROOT, "tools", "render_drawio.py")


def lab_dir(lab):
    """Cartella docs/labs/<lab> del repo."""
    return os.path.join(ROOT, "docs", "labs", lab)


def diagram(lab, name):
    """Rende docs/labs/<lab>/<name>.drawio in build/diagrams/<name>.png e ne restituisce il percorso."""
    src = os.path.join(lab_dir(lab), name + ".drawio")
    out = os.path.join(BUILD_DIR, name + ".png")
    os.makedirs(BUILD_DIR, exist_ok=True)
    subprocess.run([sys.executable, RENDERER, src, out], check=True, stdout=subprocess.DEVNULL)
    return out
