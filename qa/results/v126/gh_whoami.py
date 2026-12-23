# -*- coding: utf-8 -*-
import json, os, urllib.request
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
            return r.status, dict(r.headers), json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        return e.code, dict(e.headers), {"error": body}

st, hdrs, user = get("https://api.github.com/user")
print("USER_STATUS", st)
print("LOGIN", user.get("login"))
print("SCOPES", hdrs.get("X-OAuth-Scopes") or hdrs.get("x-oauth-scopes"))
st, _, repos = get("https://api.github.com/user/repos?per_page=100&affiliation=owner")
print("REPOS_STATUS", st)
if isinstance(repos, list):
    for r in repos:
        print("REPO", r.get("full_name"), "private=" + str(r.get("private")), "default=" + str(r.get("default_branch")))
else:
    print("REPOS_ERR", repos)
