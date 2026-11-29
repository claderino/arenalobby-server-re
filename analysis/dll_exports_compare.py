#!/usr/bin/env python3
"""Compare exported symbol sets: original DLLs vs sibling-repo reimplementations."""
import os
import pefile

OUT = r"C:\serverside_re\arenalobby\analysis\dll_exports_compare.txt"
pairs = {
    "XmlReader_sv64.dll": [
        r"D:\service\ArenaLobby\bin\XmlReader_sv64.dll",
        r"C:\serverside_re\ranking\XmlReader_sv64\build\XmlReader_sv64.dll",
        r"C:\serverside_re\ranking\release\XmlReader_sv64.dll",
        r"C:\serverside_re\accountinventory\XmlReader_sv64\build\XmlReader_sv64.dll",
        r"C:\serverside_re\postoffice\PostOfficeDaemon\XmlReader_sv64\build\XmlReader_sv64.dll",
    ],
    "bsConsole_sv64.dll": [
        r"D:\service\ArenaLobby\bin\bsConsole_sv64.dll",
        r"C:\serverside_re\ranking\bsConsole_sv64\build\bsConsole_sv64.dll",
        r"C:\serverside_re\ranking\release\bsConsole_sv64.dll",
        r"C:\serverside_re\accountinventory\bsConsole_sv64\build\bsConsole_sv64.dll",
        r"C:\serverside_re\cache\bsConsole_sv64\build\bsConsole_sv64.dll",
    ],
    "GeoData_sv64.dll": [r"D:\service\ArenaLobby\bin\GeoData_sv64.dll"],
    "StsMsgSrv64.dll": [r"D:\service\ArenaLobby\bin\StsMsgSrv64.dll"],
    "ggauth64_53.dll": [r"D:\service\ArenaLobby\bin\ggauth64_53.dll"],
    "ncguardserver64.dll": [r"D:\service\ArenaLobby\bin\ncguardserver64.dll"],
}


def exports(path):
    try:
        pe = pefile.PE(path, fast_load=True)
        pe.parse_data_directories([pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_EXPORT"]])
        names = sorted(s.name.decode("latin1") for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name)
        ords = sorted(s.ordinal for s in pe.DIRECTORY_ENTRY_EXPORT.symbols)
        return names, ords
    except Exception as ex:
        return None, str(ex)


lines = []
def w(s=""):
    lines.append(str(s))


sets = {}
for name, paths in pairs.items():
    w("== %s ==" % name)
    for p in paths:
        names, ords = exports(p)
        label = os.path.relpath(p, "C:\\") if p.startswith("C:") else p
        if names is None:
            w("  %s: ERROR %s" % (label, ords))
            continue
        w("  %s" % p)
        w("    %d named exports, %d total exports, ordinals %s..%s" % (
            len(names), len(ords), ords[0] if ords else "-", ords[-1] if ords else "-"))
        w("    " + ", ".join(names[:40]) + (" ..." if len(names) > 40 else ""))
        sets.setdefault(name, []).append((p, set(names)))
    w()

w("== export-set diffs vs original ==")
for name, vals in sets.items():
    if len(vals) < 2:
        continue
    orig = vals[0][1]
    w()
    w("-- %s (original has %d named exports)" % (name, len(orig)))
    for p, s in vals[1:]:
        w("   %s" % p)
        w("     missing from reimpl: %s" % (", ".join(sorted(orig - s)) or "(none)"))
        w("     extra in reimpl:     %s" % (", ".join(sorted(s - orig)) or "(none)"))
        w("     IDENTICAL export set: %s" % (s == orig))

text = "\n".join(lines) + "\n"
open(OUT, "w", encoding="utf-8").write(text)
print(text)
print("Wrote", OUT)
