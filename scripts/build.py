#!/usr/bin/env python3
"""Build a deterministic Factorio mod archive from mod/."""
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod"

def build():
    info = json.loads((MOD / "info.json").read_text())
    stem = f"{info['name']}_{info['version']}"
    target = ROOT / "dist" / f"{stem}.zip"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(MOD.rglob("*")):
            if not path.is_file() or path.name == ".DS_Store":
                continue
            entry = zipfile.ZipInfo(f"{stem}/{path.relative_to(MOD).as_posix()}", (2026, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes())
    return target

if __name__ == "__main__":
    print(build())
