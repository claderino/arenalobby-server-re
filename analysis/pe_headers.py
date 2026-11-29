#!/usr/bin/env python3
"""Static PE header inspection of ArenaLobby.exe (read-only, no execution)."""
import os
import pefile

EXE = r"D:\service\ArenaLobby\bin\ArenaLobby.exe"
OUT = r"C:\serverside_re\arenalobby\analysis\pe_headers.txt"

pe = pefile.PE(EXE)
lines = []


def w(s=""):
    lines.append(str(s))


w("FILE: %s" % EXE)
w("size on disk: %d bytes" % os.path.getsize(EXE))
w("Machine: %#x  NumberOfSections: %d  TimeDateStamp: %#x (%s)" % (
    pe.FILE_HEADER.Machine, pe.FILE_HEADER.NumberOfSections,
    pe.FILE_HEADER.TimeDateStamp,
    __import__("datetime").datetime.utcfromtimestamp(pe.FILE_HEADER.TimeDateStamp).isoformat() + "Z"))
o = pe.OPTIONAL_HEADER
w("Magic: %#x (PE32+)" % o.Magic)
w("ImageBase: %#x  AddressOfEntryPoint: %#x  SizeOfImage: %#x  SizeOfHeaders: %#x" % (
    o.ImageBase, o.AddressOfEntryPoint, o.SizeOfImage, o.SizeOfHeaders))
w("FileAlignment: %#x  SectionAlignment: %#x  Subsystem: %d  DllCharacteristics: %#x" % (
    o.FileAlignment, o.SectionAlignment, o.Subsystem, o.DllCharacteristics))
w()
w("== SECTIONS ==")
w("%-8s %10s %10s %10s %10s %10s  %s" % (
    "Name", "VirtualAddr", "VirtSize", "RawPtr", "RawSize", "Characteristics", "flags"))
for s in pe.sections:
    flags = []
    c = s.Characteristics
    if c & 0x00000020: flags.append("CODE")
    if c & 0x00000040: flags.append("INIT_DATA")
    if c & 0x00000080: flags.append("UNINIT_DATA")
    if c & 0x20000000: flags.append("EXECUTE")
    if c & 0x40000000: flags.append("READ")
    if c & 0x80000000: flags.append("WRITE")
    w("%-8s %#10x %#10x %#10x %#10x %#10x  %s" % (
        s.Name.rstrip(b"\x00").decode("latin1"), s.VirtualAddress,
        s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData, c, ",".join(flags)))
w()
w("== DATA DIRECTORIES (nonzero) ==")
for i, d in enumerate(o.DATA_DIRECTORY):
    if d.VirtualAddress or d.Size:
        w("  dir[%2d] %-28s rva=%#08x size=%#x" % (i, d.name, d.VirtualAddress, d.Size))
w()
w("== IMPORTS ==")
if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
    for d in pe.DIRECTORY_ENTRY_IMPORT:
        dll = d.dll.decode("latin1")
        names = []
        for imp in d.imports:
            if imp.name:
                names.append(imp.name.decode("latin1"))
            else:
                names.append("ordinal_%d" % imp.ordinal)
        w("  %-32s %d imports" % (dll, len(names)))
        w("      " + ", ".join(names))
else:
    w("  (no import directory)")
w()
w("== EXPORTS ==")
if hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
    for s in pe.DIRECTORY_ENTRY_EXPORT.symbols:
        w("  ord=%s name=%s rva=%#x" % (s.ordinal, s.name, s.address))
else:
    w("  (no export directory)")

# Version resources
w()
w("== VERSION RESOURCES ==")
try:
    if hasattr(pe, "FileInfo"):
        for fi in pe.FileInfo:
            for entry in fi:
                if hasattr(entry, "StringTable"):
                    for st in entry.StringTable:
                        w("  StringTable lang=%s" % st.entries.get("Translation", ""))
                        for k, v in sorted(st.entries.items()):
                            try:
                                kk = k.decode("utf-8") if isinstance(k, bytes) else k
                                vv = v.decode("utf-8") if isinstance(v, bytes) else v
                            except Exception:
                                kk, vv = repr(k), repr(v)
                            w("    %-28s = %s" % (kk, vv))
                elif hasattr(entry, "VarFileInfo"):
                    w("  VarFileInfo translation=%s" % entry.VarFileInfo.Translation)
    # fixed version
    if hasattr(pe, "VS_FIXEDFILEINFO"):
        f = pe.VS_FIXEDFILEINFO[0]
        w("  FixedFileInfo:")
        for attr in ("FileVersionMS", "FileVersionLS", "ProductVersionMS",
                     "ProductVersionLS", "FileFlagsMask", "FileFlags",
                     "FileOS", "FileType", "FileSubtype"):
            w("    %-22s = %#x" % (attr, getattr(f, attr)))
        def ver(ms, ls):
            return "%d.%d.%d.%d" % (ms >> 16, ms & 0xFFFF, ls >> 16, ls & 0xFFFF)
        w("    FileVersion   = %s" % ver(f.FileVersionMS, f.FileVersionLS))
        w("    ProductVersion= %s" % ver(f.ProductVersionMS, f.ProductVersionLS))
except Exception as ex:
    w("  (error reading version resources: %r)" % ex)

text = "\n".join(lines) + "\n"
open(OUT, "w", encoding="utf-8").write(text)
print(text)
print("\nWrote", OUT)
