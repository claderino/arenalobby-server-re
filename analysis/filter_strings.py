#!/usr/bin/env python3
"""Split strings_with_rva.txt into filtered interesting subsets."""
import os
import re

SRC = r"C:\serverside_re\arenalobby\analysis\strings_with_rva.txt"
OUTDIR = r"C:\serverside_re\arenalobby\analysis\string_subsets"
os.makedirs(OUTDIR, exist_ok=True)

rows = []
for line in open(SRC, encoding="utf-8", errors="replace"):
    if line.startswith(";"):
        continue
    parts = line.rstrip("\n").split(None, 3)
    if len(parts) < 4:
        continue
    rva, sec, typ, text = parts
    rows.append((rva, sec, typ, text))

# Filters. Each value: (filename, predicate)
filters = {
    "config_names": lambda t: re.search(r"(?i)(config|option|\.xml|\.cfg|ini|section|server[._-]?id|bind|port|ip|thread|log)", t),
    "log_formats": lambda t: ("[" in t and "]" in t) or re.search(r"(%[0-9.*\-+0-9]*[sdifxXc%])|(%ls|%ws|%llu|%I64)", t),
    "cpp_files": lambda t: re.search(r"(?i)\. (cpp|h|hpp|cc|cxx)\b|\.cpp|\.hpp|\.cc\b|\.cxx|\.h\b", t),
    "dll_names": lambda t: re.search(r"(?i)\.dll|\.exe|\.lib", t),
    "packet_cmd_names": lambda t: re.search(r"(?i)(packet|command|opcode|msg|protocol|request|response|send|recv)", t) and len(t) > 6,
    "percent_formats": lambda t: "%" in t and re.search(r"%.", t),
    "version_strings": lambda t: re.search(r"(?i)(version|ver[.\-_]?\d|build|copyright|NCSoft|Blade|Lobby)", t),
}

for name, pred in filters.items():
    out = os.path.join(OUTDIR, name + ".txt")
    hits = [r for r in rows if pred(r[3])]
    with open(out, "w", encoding="utf-8", errors="replace") as fh:
        fh.write("; %s  (%d hits)\n" % (name, len(hits)))
        fh.write("; RVA       SEC     TYPE TEXT\n")
        for rva, sec, typ, text in hits:
            fh.write("%s  %-8s %s  %s\n" % (rva, sec, typ, text))
    print("%-20s %5d -> %s" % (name, len(hits), out))
