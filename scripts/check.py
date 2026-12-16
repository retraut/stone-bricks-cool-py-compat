#!/usr/bin/env python3
"""Validate mod metadata, Lua syntax and release archive layout."""
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import zipfile
from build import build, ROOT, MOD

info = json.loads((MOD / "info.json").read_text())
assert re.fullmatch(r"[a-z0-9][a-z0-9-]*", info["name"]), "Invalid mod name"
assert re.fullmatch(r"\d+\.\d+\.\d+", info["version"]), "Invalid version"
assert re.fullmatch(r"\d+\.\d+", info["factorio_version"]), "Invalid Factorio version"
assert (MOD / "LICENSE").is_file(), "Missing license"
assert (MOD / "changelog.txt").is_file(), "Missing changelog"
compiler = shutil.which("luac5.4") or shutil.which("luac")
if not compiler:
    sys.exit("Install luac to validate Lua syntax.")
for path in sorted(MOD.rglob("*.lua")):
    subprocess.run([compiler, "-p", str(path)], check=True)
archive = build()
prefix = f"{info['name']}_{info['version']}/"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(n.startswith(prefix) for n in z.namelist())
    assert json.loads(z.read(prefix + "info.json")) == info
    for name in z.namelist():
        relative = name[len(prefix):]
        assert z.read(name) == (MOD / relative).read_bytes(), relative
print(f"Validated {info['name']} {info['version']} and {len(list(MOD.rglob('*.lua')))} Lua files")
