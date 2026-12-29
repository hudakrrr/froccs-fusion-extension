"""Used by build.sh."""
import hashlib
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

small = "--small" in sys.argv
src, payload, dist = Path("src"), Path("payload"), Path("dist")
version = json.loads((src / "extension.json").read_text())["version"]
recipe = json.loads((src / "recipes" / "autodesk-fusion.json").read_text())
proton = recipe["proton"]
dist.mkdir(exist_ok=True)
payload.mkdir(exist_ok=True)

files = {f.relative_to(src).as_posix(): f for f in sorted(src.rglob("*"))
         if f.is_file() and "__pycache__" not in f.parts}
files["LICENSE"] = Path("LICENSE")
if not small:
    tar = payload / proton["file"]
    if not tar.is_file():
        print("Downloading", proton["file"])
        part = tar.with_suffix(".part")
        urllib.request.urlretrieve(proton["url"], part)
        part.rename(tar)
    with open(tar, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != proton["sha256"]:
            sys.exit(f"{tar} is damaged (checksum mismatch). Delete it and try again.")
    files[f"payload/{tar.name}"] = tar
    exe = payload / recipe["installer"]["file"]
    if exe.is_file():
        files[f"payload/{exe.name}"] = exe
        print("NOTE: contains Autodesk's installer. For your own use only.")

out = dist / f"froccs-fusion-{version}{'-small' if small else ''}.froccsext"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name, f in files.items():
        z.write(f, name, zipfile.ZIP_STORED if name.startswith("payload/") else None)
print(f"{out}  ({out.stat().st_size / 1e6:.1f} MB)")
