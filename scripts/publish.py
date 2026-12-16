#!/usr/bin/env python3
"""Upload a new release using the Factorio Mod Portal API."""
from pathlib import Path
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
import zipfile

def request_json(request):
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)
    except (urllib.error.URLError, ValueError):
        sys.exit("Portal request failed. Check permissions and release status in the portal.")
    if result.get("error"):
        sys.exit("Portal rejected the request: " + str(result["error"]))
    return result

def main():
    key = os.environ.get("FACTORIO_UPLOAD_API_KEY")
    if not key:
        sys.exit("FACTORIO_UPLOAD_API_KEY is required.")
    path = Path(sys.argv[1])
    with zipfile.ZipFile(path) as archive:
        info_path = next(n for n in archive.namelist() if n.count("/") == 1 and n.endswith("/info.json"))
        info = json.loads(archive.read(info_path))
    name, version = info["name"], info["version"]
    if os.environ.get("GITHUB_REF_NAME") != "v" + version:
        sys.exit("Tag must match the mod version.")
    with urllib.request.urlopen(f"https://mods.factorio.com/api/mods/{name}", timeout=60) as response:
        releases = json.load(response)["releases"]
    if any(r["version"] == version for r in releases):
        sys.exit("This version already exists on the portal. Bump info.json before releasing.")
    init = urllib.request.Request(
        "https://mods.factorio.com/api/v2/mods/releases/init_upload",
        data=urllib.parse.urlencode({"mod": name}).encode(),
        headers={"Authorization": "Bearer " + key},
        method="POST",
    )
    url = request_json(init)["upload_url"]
    if not url.startswith("https://"):
        sys.exit("Portal returned an insecure upload URL.")
    boundary = uuid.uuid4().hex
    data = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        "Content-Type: application/zip\r\n\r\n"
    ).encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    upload = urllib.request.Request(url, data=data, headers={"Content-Type": "multipart/form-data; boundary=" + boundary}, method="POST")
    if not request_json(upload).get("success"):
        sys.exit("Portal upload did not report success.")
    print(f"Published {name} {version}")

if __name__ == "__main__":
    import urllib.parse
    main()
