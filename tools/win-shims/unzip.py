import sys, zipfile
from pathlib import Path

argv = sys.argv[1:]
pipe = False
listing = False
overwrite = False
dest = None
args = []
i = 0
while i < len(argv):
    a = argv[i]
    if a == "-p":
        pipe = True
    elif a == "-l":
        listing = True
    elif a == "-q":
        pass
    elif a.startswith("-") and set(a[1:]) <= set("oq"):
        if "o" in a:
            overwrite = True
    elif a == "-d":
        i += 1
        dest = argv[i]
    else:
        args.append(a)
    i += 1

if not args:
    sys.exit("unzip: archive required")
archive = args[0]
members = args[1:]
with zipfile.ZipFile(archive) as z:
    names = z.namelist()
    if listing:
        for n in names:
            print(n)
        raise SystemExit(0)
    if pipe:
        data = z.read(members[0] if members else names[0])
        sys.stdout.buffer.write(data)
        raise SystemExit(0)
    selected = names
    if members:
        selected = []
        for pat in members:
            prefix = pat[:-1] if pat.endswith("*") else None
            for n in names:
                if prefix is not None and n.startswith(prefix):
                    selected.append(n)
                elif n == pat:
                    selected.append(n)
    out = Path(dest) if dest else Path(".")
    for n in selected:
        if n.endswith("/"):
            continue
        target = out / n
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and not overwrite:
            continue
        target.write_bytes(z.read(n))
