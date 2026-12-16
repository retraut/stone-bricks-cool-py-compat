#!/usr/bin/env python3
"""Verify upload permission without publishing a release."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

key = os.environ.get("FACTORIO_UPLOAD_API_KEY")
if not key:
    sys.exit("FACTORIO_UPLOAD_API_KEY is missing.")
with open("mod/info.json") as f:
    name = json.load(f)["name"]
request = urllib.request.Request(
    "https://mods.factorio.com/api/v2/mods/releases/init_upload",
    data=urllib.parse.urlencode({"mod": name}).encode(),
    headers={"Authorization": "Bearer " + key},
    method="POST",
)
try:
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.load(response)
except (urllib.error.URLError, ValueError):
    sys.exit("Portal authorization check failed.")
if not result.get("upload_url"):
    sys.exit("Portal did not grant upload permission.")
print("Portal upload permission verified. No release was uploaded.")
