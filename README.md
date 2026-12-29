# Autodesk Fusion for Fröccs

Extension for [Fröccs](https://github.com/hudakrrr/Froccs) 0.7.4 or newer that installs
and runs Autodesk Fusion on Linux.

## Install

1. In Fröccs: ☰ → **Preferences → Extensions → Add extension…**, choose the
   `.froccsext` file.
2. Click **Install**. It needs about 15 GB.
3. Start Fusion from the apps menu and sign in in the browser. Allow the link to open.

`froccs-fusion-X.froccsext` (600 MB) contains the Proton build,
`froccs-fusion-X-small.froccsext` downloads it. Fusion itself always comes from
Autodesk's server, because its licence doesn't allow redistribution.

## What it changes

- installs with Autodesk's full installer; the web installer often fails under Wine
- runs Fusion on GE-Proton11-Fusion, which has fixes for its windows and text
- limits Fusion to 6 cores: it starts one worker per thread, and waking them all costs
  more than it gains. Can be turned off in Fusion → Settings → Advanced
- renames the blocked `ADPClientService.exe`, since each attempt to start it froze
  Fusion for 0.1 s
- clears the sign-in helper's leftover files before a start
- passes SpaceMouse movements to Fusion, from
  [froccs-spacemouse](https://github.com/hudakrrr/froccs-spacemouse) or spacenavd

## If it's slow

Turn on NTSYNC (Settings → Advanced) and set Fusion's graphics to performance. With
fractional scaling GNOME makes Fusion draw far more pixels than the screen has; 100 %
in GNOME and the scaling in Fröccs avoids that.

## Known problems

- Panels can be black for a moment when they open.
- Fusion doesn't get SpaceMouse buttons. Assign key combinations in the driver.

## Build

`./build.sh` writes the full file to `dist/`, `./build.sh --small` the small one.

## Licence

GPL-3.0. Settings and Proton build from
[cryinkfly](https://codeberg.org/cryinkfly/Autodesk-Fusion-360-on-Linux) and
[Lolig4](https://codeberg.org/Lolig4/Autodesk-Fusion-360-on-Linux) (MIT, Proton's own
licences). `siappdll.dll` from
[SpaceMouse_Fusion360_Wine](https://codeberg.org/Lolig4/SpaceMouse_Fusion360_Wine)
(GPL-3.0, source in `siappdll-source/`). Not affiliated with Autodesk or 3Dconnexion.
