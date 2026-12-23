# -*- coding: utf-8 -*-
import json, os, urllib.request
from pathlib import Path

token_path = Path(os.path.expandvars(r"%TEMP%\pcmon-gh-token.json"))
token = json.loads(token_path.read_text(encoding="utf-8"))["access_token"]
apk = Path(r"C:\Users\Админ\Documents\MobileSlicer\output\MobileSlicer-v0.126.apk")
repo = "nicolenkoe/MobileSlicer-downloads"
headers = {
    "Authorization": "Bearer " + token,
    "Accept": "application/vnd.github+json",
    "User-Agent": "MobileSlicer-publish",
    "X-GitHub-Api-Version": "2022-11-28",
}

def api(method, url, data=None, content_type=None, timeout=180):
    h = dict(headers)
    body = None
    if data is not None:
        if isinstance(data, (bytes, bytearray)):
            body = data
            h["Content-Type"] = content_type or "application/octet-stream"
        else:
            body = json.dumps(data).encode("utf-8")
            h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return r.status, json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = {"message": raw[:400]}
        return e.code, parsed

status, existing = api("GET", f"https://api.github.com/repos/{repo}/releases/tags/v0.126")
if status == 200:
    rel = existing
    print("RELEASE_EXISTS", rel.get("id"))
else:
    status, rel = api("POST", f"https://api.github.com/repos/{repo}/releases", {
        "tag_name": "v0.126",
        "name": "MobileSlicer v0.126",
        "body": "Развернуть видео больше не крутит экран. Какой портрет или альбом стоит, такой и остаётся. Картинка на весь экран, пропорции сохраняются.",
        "draft": False,
        "prerelease": False,
        "make_latest": "true",
    })
    print("CREATE", status, rel.get("id"), rel.get("tag_name"), rel.get("message"))
    if status not in (200, 201):
        raise SystemExit(1)

assets = rel.get("assets") or []
for asset in assets:
    if asset.get("name") == "MobileSlicer.apk":
        st, _ = api("DELETE", f"https://api.github.com/repos/{repo}/releases/assets/{asset['id']}")
        print("DELETE_OLD_ASSET", st)

upload_url = rel["upload_url"].split("{", 1)[0] + "?name=MobileSlicer.apk"
st, uploaded = api("POST", upload_url, apk.read_bytes(), "application/vnd.android.package-archive", timeout=300)
print("UPLOAD", st, uploaded.get("name"), uploaded.get("size"), uploaded.get("state"), uploaded.get("message"))
if st not in (200, 201):
    raise SystemExit(1)

st, latest = api("GET", f"https://api.github.com/repos/{repo}/releases/latest")
print("LATEST", st, latest.get("tag_name"), latest.get("id"))
for asset in latest.get("assets") or []:
    if asset.get("name") == "MobileSlicer.apk":
        print("ASSET", asset.get("size"), asset.get("browser_download_url"))
