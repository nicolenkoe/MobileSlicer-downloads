# -*- coding: utf-8 -*-
import json, os, urllib.request, base64
from pathlib import Path

token = json.loads(Path(os.path.expandvars(r"%TEMP%\pcmon-gh-token.json")).read_text(encoding="utf-8"))["access_token"]
headers = {
    "Authorization": "Bearer " + token,
    "Accept": "application/vnd.github+json",
    "User-Agent": "MobileSlicer-handoff",
    "X-GitHub-Api-Version": "2022-11-28",
}

def get(url):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace")[:400]}

st, repo = get("https://api.github.com/repos/nicolenkoe/MobileSlicer-downloads")
print("DOWNLOADS", st, repo.get("private"), repo.get("default_branch"), repo.get("html_url"))
st, contents = get("https://api.github.com/repos/nicolenkoe/MobileSlicer-downloads/contents/")
print("CONTENTS", st)
if isinstance(contents, list):
    for c in contents:
        print("FILE", c.get("name"), c.get("type"), c.get("size"))
st, readme = get("https://api.github.com/repos/nicolenkoe/MobileSlicer-downloads/contents/README.md")
print("README", st)
if st == 200 and readme.get("content"):
    text = base64.b64decode(readme["content"]).decode("utf-8", "replace")
    print(text[:1500])
st, rel = get("https://api.github.com/repos/nicolenkoe/MobileSlicer-downloads/releases/latest")
print("LATEST", st, rel.get("tag_name"), rel.get("html_url"))
for a in rel.get("assets") or []:
    print("ASSET", a.get("name"), a.get("size"), a.get("browser_download_url"))
