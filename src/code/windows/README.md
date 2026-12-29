# siappdll.dll

Replacement for 3Dconnexion's `siappdll.dll`. Windows programs load it to read
a SpaceMouse; it gets the movements from Fröccs over `127.0.0.1:11111`
(see `../spacemouse.py`).

- Source: <https://codeberg.org/Lolig4/SpaceMouse_Fusion360_Wine> (folder `siappdll/`),
  copied to `siappdll-source/` in this project
- License: GPL-3.0-or-later. Copyright (C) 2014 John Tsiombikas, (C) 2015 Luke
  Nuttall, and the authors of the projects above
- Unmodified `siappdll-msvc.dll` from 2026-08-19, SHA-256
  `b008b3f3a1f5c5a4baf3d60ec2fee7affc23f271fd224f543365e0901311a572`
