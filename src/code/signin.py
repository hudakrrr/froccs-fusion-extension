"""
Clear what Autodesk's sign-in helper left behind the last time.

Fusion and the helper find each other through small shared files. On Windows
their folder is named after the last system start, so old ones are never read
again. In Wine that name is always the same. When the helper then gets the same
process number as the last time, Fusion believes the old entry and calls ports
that nobody answers. Only temporary files: the sign-in itself is stored elsewhere.
"""
import shutil
from pathlib import Path

from froccs import core

FOLDERS = "drive_c/ProgramData/Autodesk/IDSDK/*/interprocess/*"


def clear_leftovers(app) -> None:
    folders = [f for f in Path(app.prefix).glob(FOLDERS) if f.is_dir() and not f.is_symlink()]
    if not folders or core.is_running(app):
        return                           # in use: they belong to a running Fusion
    for folder in folders:
        shutil.rmtree(folder, ignore_errors=True)
