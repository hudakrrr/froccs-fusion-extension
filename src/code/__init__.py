"""Hooks of the Fusion extension, called by Fröccs (see froccs/extensions.py)."""
from froccs.i18n import _

from . import cores, signin, spacemouse, telemetry


def on_launch(app, options) -> dict:
    telemetry.apply(app)
    signin.clear_leftovers(app)          # before anything starts in there
    if options.get("spacemouse"):
        spacemouse.start(app)
    return cores.limit() if options.get("limit_cores") else {}


def command(args) -> int:
    if args == ["spacemouse-relay"]:
        return spacemouse.relay()
    print("Used by Fröccs itself: froccs ext fusion spacemouse-relay")
    return 1


def health() -> list:
    driver, device = spacemouse.driver_running(), spacemouse.device_connected()
    if not driver and not device:
        return []                       # doesn't have one: nothing to say
    if driver and device:
        return [("ok", "SpaceMouse", _("Working"), "")]
    return [("warn", "SpaceMouse", _(
        "The driver runs, but no SpaceMouse is plugged in.") if driver else _(
        "A SpaceMouse is plugged in, but its driver isn't running. Install the SpaceMouse "
        "driver (froccs-spacemouse)."), "")]
