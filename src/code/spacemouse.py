"""
3Dconnexion SpaceMouse for Fusion.

3Dconnexion's own Windows driver can't run under Wine. On Linux the driver is
froccs-spacemouse (or the original spacenavd, which speaks the same language).
Speed, directions and buttons are set there. The path of a movement:

    SpaceMouse -> driver -> /run/spnav.sock -> relay (this file)
      -> 127.0.0.1:11111 -> siappdll.dll next to the program -> the program

The relay runs only while such a program does, and listens on this PC only.
The protocol is that of `spconvd` from Lolig4's SpaceMouse_Fusion360_Wine:
packets of eight 32-bit integers, straight from the driver
(0, x, y, z, rx, ry, rz, period) or (1/2, button, ...).
"""
from __future__ import annotations

import filecmp
import os
import select
import shutil
import socket
import struct
import subprocess
import time
from pathlib import Path

from froccs import core

DLL = Path(__file__).resolve().parent / "windows" / "siappdll.dll"
SOCKETS = ("/run/spnav.sock", "/var/run/spnav.sock")
ADDRESS = ("127.0.0.1", 11111)
RECIPE = "autodesk-fusion"
PACKET = struct.Struct("=8i")
INTERVAL = 0.03       # pass movements on 33x a second; every one redraws the view


def driver_running() -> bool:
    s = _connect_driver()
    if s:
        s.close()
    return s is not None


def device_connected() -> bool:
    """A 3Dconnexion device (own USB id 256f, or the older Logitech ones)."""
    for d in Path("/sys/bus/usb/devices").glob("*/idVendor"):
        try:
            vendor = d.read_text().strip()
            product = (d.parent / "idProduct").read_text().strip()
        except OSError:
            continue
        if vendor == "256f" or (vendor == "046d" and product.startswith("c6")
                                and 0xc603 <= int(product, 16) <= 0xc62b):
            return True
    return False


def _connect_driver() -> socket.socket | None:
    for path in SOCKETS:
        if os.path.exists(path):
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                s.connect(path)
                return s
            except OSError:
                s.close()
    return None


def install_dll(app: core.App) -> None:
    """Put the DLL next to the program. Done at each start, since Fusion moves
    to a new folder with every update."""
    if not app.exe or not Path(app.exe).is_file():
        return
    dest = Path(app.exe).with_name("siappdll.dll")
    if dest.exists():
        if filecmp.cmp(DLL, dest, shallow=False):
            return
        backup = dest.with_name("siappdll.dll.original")
        if not backup.exists():
            dest.rename(backup)
    shutil.copyfile(DLL, dest)


def start(app: core.App) -> None:
    """Called at each launch, before the program starts."""
    try:
        install_dll(app)
    except OSError:
        return                                 # never block a start over this
    subprocess.Popen(["sh", "-c", f"exec {core.launcher_command()} ext fusion spacemouse-relay"],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)


def _program_running() -> bool:
    return any(a.recipe == RECIPE and core.foreground_programs(a.prefix)
               for a in core.load_apps())


class Relay:
    def __init__(self, address=ADDRESS):
        self.server = socket.create_server(address)
        self.clients: list[socket.socket] = []
        self.driver: socket.socket | None = None
        self.motion = [0] * 6
        self.sent = self.tried = 0.0

    def _drop_driver(self) -> None:
        if self.driver:
            self.driver.close()
        self.driver, self.motion = None, [0] * 6

    def _send(self, data: bytes) -> None:
        for c in list(self.clients):
            try:
                c.sendall(data)
            except OSError:                    # gone, or not reading any more
                self.clients.remove(c)
                c.close()

    def _read_driver(self) -> None:
        try:
            data = self.driver.recv(PACKET.size, socket.MSG_WAITALL)
        except OSError:
            data = b""
        if len(data) != PACKET.size:
            self._drop_driver()                # driver restarted: reconnect later
            return
        packet = PACKET.unpack(data)
        if packet[0] == 0:
            self.motion = [a + b for a, b in zip(self.motion, packet[1:7])]
        else:
            self._send(data)                   # buttons at once

    def step(self) -> None:
        now = time.monotonic()
        if self.clients and not self.driver and now - self.tried > 2:
            self.tried = now
            self.driver = _connect_driver()
        elif self.driver and not self.clients:
            self._drop_driver()
        watch = [self.server, *self.clients, *([self.driver] if self.driver else [])]
        busy = any(self.motion)
        for s in select.select(watch, [], [], INTERVAL if busy else 1.0)[0]:
            if s is self.server:
                c, _addr = self.server.accept()
                c.settimeout(0.5)
                c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                self.clients.append(c)
            elif s is self.driver:
                self._read_driver()
            elif s in self.clients:
                try:
                    alive = bool(s.recv(64))
                except OSError:
                    alive = False
                if not alive:
                    self.clients.remove(s)
                    s.close()
        now = time.monotonic()
        if any(self.motion) and now - self.sent >= INTERVAL:
            period = min(int((now - self.sent) * 1000), 100)
            self._send(PACKET.pack(0, *self.motion, period))
            self.motion, self.sent = [0] * 6, now


def relay(start_timeout: float = 90) -> int:
    """Run until no program that uses a SpaceMouse is left."""
    try:
        r = Relay()
    except OSError:
        return 0                               # one is already running
    began = checked = time.monotonic()
    seen = False
    while True:
        r.step()
        now = time.monotonic()
        if now - checked < 5:
            continue
        checked = now
        if _program_running():
            seen = True
        elif seen or now - began > start_timeout:
            return 0
