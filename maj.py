"""Reconstruit le dépôt : python maj.py (fdroidserver installé, ANDROID_HOME et FDROID_PASS définis).

fdroidserver suppose Linux : ce script lui donne apksigner.bat et des chemins avec « / ».
La vérification de signature des APK reste active.
"""
import glob
import os
import sys

from fdroidserver import __main__, common, update

tools = sorted(glob.glob(os.path.join(os.environ["ANDROID_HOME"], "build-tools", "*", "apksigner.bat")))
if not tools:
    sys.exit("apksigner introuvable dans ANDROID_HOME")


def find_apksigner(config):
    config["apksigner"] = tools[-1]


class Posix:
    """Module dont les chemins renvoyés utilisent « / »."""

    def __init__(self, module, **changes):
        self._module, self._changes = module, changes

    def __getattr__(self, name):
        return self._changes.get(name) or getattr(self._module, name)


def walk(top, **options):
    for root, dirs, files in os.walk(top, **options):
        yield root.replace("\\", "/"), dirs, files


common.find_apksigner = find_apksigner
update.os = Posix(os, walk=walk)
update.glob = Posix(glob, glob=lambda *a, **k: [p.replace("\\", "/") for p in glob.glob(*a, **k)])

if __name__ == "__main__":
    sys.argv = ["fdroid", "update", "--pretty"]
    __main__.main()
