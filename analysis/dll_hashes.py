#!/usr/bin/env python3
"""Hash DLLs in ArenaLobby\bin and find byte-identical copies anywhere under
D:\service\*\bin and C:\serverside_re\ (read-only scan, no execution)."""
import hashlib
import os

ROOT_BIN = r"D:\service\ArenaLobby\bin"
SCAN_ROOTS = [r"D:\service", r"C:\serverside_re"]
OUT = r"C:\serverside_re\arenalobby\analysis\dll_hashes.txt"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


lines = []
def w(s=""):
    lines.append(str(s))


targets = [os.path.join(ROOT_BIN, f) for f in os.listdir(ROOT_BIN)
           if f.lower().endswith(".dll")]
target_hash = {}
w("== ArenaLobby\\bin DLLs ==")
for p in sorted(targets):
    h = sha256(p)
    target_hash[os.path.basename(p)] = h
    w("%-28s %8d  %s" % (os.path.basename(p), os.path.getsize(p), h))

# Build global hash index over all scanned files that share a basename of interest,
# plus all DLLs (to catch reimplementations with different names).
w()
w("== matching copies by exact SHA256 (same basename elsewhere) ==")
by_hash = {}
for root in SCAN_ROOTS:
    for dirpath, dirnames, filenames in os.walk(root):
        for fn in filenames:
            if not fn.lower().endswith(".dll"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                h = sha256(fp)
            except Exception:
                continue
            by_hash.setdefault(h, []).append(fp)

for name, h in sorted(target_hash.items()):
    w()
    w("-- %s  sha256=%s" % (name, h))
    copies = by_hash.get(h, [])
    me = os.path.join(ROOT_BIN, name)
    others = [c for c in copies if os.path.normcase(c) != os.path.normcase(me)]
    if not others:
        w("   (no byte-identical copy found elsewhere)")
    else:
        for c in sorted(others):
            w("   IDENTICAL: %s" % c)

# Explicit named reimplementation repos
w()
w("== explicit sibling-repo reimplementation candidates ==")
for name in ("XmlReader_sv64.dll", "bsConsole_sv64.dll"):
    w()
    w("-- %s (target sha256=%s)" % (name, target_hash.get(name)))
    for root in SCAN_ROOTS:
        for dirpath, dirnames, filenames in os.walk(root):
            for fn in filenames:
                if fn.lower() == name.lower():
                    fp = os.path.join(dirpath, fn)
                    w("   %s  sha256=%s" % (fp, sha256(fp)))

text = "\n".join(lines) + "\n"
open(OUT, "w", encoding="utf-8").write(text)
print(text)
print("Wrote", OUT)
