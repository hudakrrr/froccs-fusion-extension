"""
Keep Fusion from stuttering over its blocked usage-data helper.

The recipe blocks ADPClientService.exe (Autodesk's usage data). Fusion doesn't
notice: about every 9 seconds, and after many clicks, it tries to start it
again. Wine only finds out that it's blocked after creating the new program,
and that froze the whole of Fusion for about 0.1 s each time. When the file
isn't there the start fails at once. So while it is blocked, it's renamed.
Checked at every start, because each Fusion update brings the file back.
"""
from pathlib import Path

NAME = "ADPClientService.exe"
OFF = NAME + ".froccs-off"
FOLDERS = "drive_c/Program Files/Autodesk/webdeploy/production/*"


def apply(app) -> None:
    blocked = app.dll_overrides.get(NAME.lower()) == "disabled"
    for folder in Path(app.prefix).glob(FOLDERS):
        on, off = folder / NAME, folder / OFF
        try:
            if blocked and on.is_file():
                on.replace(off)
            elif not blocked and off.is_file():
                if on.exists():
                    off.unlink()
                else:
                    off.replace(on)
        except OSError:
            pass                         # only costs smoothness, never the start
