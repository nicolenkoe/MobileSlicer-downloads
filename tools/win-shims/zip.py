import os, sys, zipfile
from pathlib import Path

args = [a for a in sys.argv[1:] if a not in ("-q", "-r")]
if len(args) < 2:
    sys.exit("zip: archive and files required")
archive = args[0]
items = args[1:]
mode = "a" if os.path.exists(archive) else "w"
with zipfile.ZipFile(archive, mode, compression=zipfile.ZIP_DEFLATED) as z:
    for item in items:
        p = Path(item)
        if p.is_dir():
            for f in p.rglob("*"):
                if f.is_file():
                    z.write(f, f.as_posix())
        elif p.is_file():
            z.write(p, p.name)
        else:
            sys.exit("zip: missing " + item)
