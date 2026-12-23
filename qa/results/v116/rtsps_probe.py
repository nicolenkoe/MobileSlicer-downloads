# -*- coding: utf-8 -*-
"""Probe H2C RTSPS :322 with Studio access code. No secrets printed."""
import hashlib, re, socket, ssl, os
from pathlib import Path

ip = "192.168.3.224"
port = 322
path = "/streaming/live/1"
conf = Path(os.path.expandvars(r"%APPDATA%\BambuStudio\BambuStudio.conf")).read_text(encoding="utf-8", errors="replace")
code = re.search(r'"31B8BP612400429"\s*:\s*"([^"]+)"', conf).group(1)
user = "bblp"

def fingerprint(der):
    return hashlib.sha256(der).hexdigest().upper()

def md5(s):
    return hashlib.md5(s.encode("latin1")).hexdigest()

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

raw = socket.create_connection((ip, port), timeout=8)
ssock = ctx.wrap_socket(raw, server_hostname=ip)
der = ssock.getpeercert(binary_form=True)
pin = fingerprint(der)
print("TLS_OK pin_prefix", pin[:16], "len", len(pin))

def send(method, uri, extra="", body="", nonce=None, realm=None):
    headers = [
        f"{method} {uri} RTSP/1.0",
        "CSeq: 1",
        "User-Agent: MobileSlicerProbe",
        f"Content-Length: {len(body)}",
    ]
    if extra:
        headers.extend(extra.strip().split("\r\n"))
    if nonce is not None:
        ha1 = md5(f"{user}:{realm}:{code}")
        ha2 = md5(f"{method}:{uri}")
        resp = md5(f"{ha1}:{nonce}:{ha2}")
        headers.append(
            f'Authorization: Digest username="{user}", realm="{realm}", nonce="{nonce}", uri="{uri}", response="{resp}"'
        )
    if body:
        headers.append("")
        msg = "\r\n".join(headers) + "\r\n" + body
    else:
        msg = "\r\n".join(headers) + "\r\n\r\n"
    ssock.sendall(msg.encode("latin1"))
    data = b""
    ssock.settimeout(8)
    while b"\r\n\r\n" not in data and len(data) < 65536:
        chunk = ssock.recv(4096)
        if not chunk:
            break
        data += chunk
    head, _, rest = data.partition(b"\r\n\r\n")
    head_s = head.decode("latin1", "replace")
    m = re.search(r"Content-Length:\s*(\d+)", head_s, re.I)
    need = int(m.group(1)) if m else 0
    while len(rest) < need:
        chunk = ssock.recv(need - len(rest))
        if not chunk:
            break
        rest += chunk
    body_s = rest[:need].decode("latin1", "replace")
    status = re.search(r"RTSP/1\.0\s+(\d+)", head_s)
    print("RESP", method, status.group(1) if status else "?", "bytes", need)
    # sanitize: never print auth/code
    safe = re.sub(r"(Authorization:[^\r\n]+)", "Authorization: ***", head_s, flags=re.I)
    print(safe[:500])
    if body_s:
        # print SDP keys only
        lines = [ln for ln in body_s.splitlines() if ln.startswith(("v=", "o=", "s=", "m=", "a=rtpmap", "a=fmtp", "a=control", "c="))]
        print("SDP", lines[:30])
    return head_s, body_s

uri = f"rtsps://{ip}:{port}{path}"
h1, b1 = send("OPTIONS", uri)
h2, b2 = send("DESCRIBE", uri, extra="Accept: application/sdp")
wa = re.search(r'WWW-Authenticate:[^\r\n]*realm="([^"]*)"[^\r\n]*nonce="([^"]*)"', h2, re.I)
if not wa:
    wa = re.search(r'WWW-Authenticate:[^\r\n]*nonce="([^"]*)"[^\r\n]*realm="([^"]*)"', h2, re.I)
    if wa:
        realm, nonce = wa.group(2), wa.group(1)
    else:
        print("NO_WWW_AUTH")
        realm = nonce = None
else:
    realm, nonce = wa.group(1), wa.group(2)
if realm is not None:
    print("AUTH_REALM_LEN", len(realm), "NONCE_LEN", len(nonce))
    h3, b3 = send("DESCRIBE", uri, extra="Accept: application/sdp", nonce=nonce, realm=realm)
    # second www-authenticate may rotate nonce
    wa2 = re.search(r'WWW-Authenticate:[^\r\n]*realm="([^"]*)"[^\r\n]*nonce="([^"]*)"', h3, re.I)
    if wa2 and "401" in h3[:20]:
        realm, nonce = wa2.group(1), wa2.group(2)
        h3, b3 = send("DESCRIBE", uri, extra="Accept: application/sdp", nonce=nonce, realm=realm)
ssock.close()
print("DONE")
