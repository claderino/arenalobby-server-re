#!/usr/bin/env python3
"""Build a normalized startup log sample (first 1000 lines) from the read-only
production log. Collapses the DataManager band-index spam and the periodic
matching-queue ticks; preserves every distinct startup event verbatim."""
import collections
import os
import re

SRC = r"D:\log\ArenaLobby\arena-lobby(20261129-102429,02144)20261129-10.log"
OUT = r"C:\serverside_re\arenalobby\analysis\startup_log_sample.txt"
LIMIT = 1000

raw = open(SRC, encoding="utf-8", errors="replace").read().splitlines()
lines = raw[:LIMIT]

out = []
def w(s=""):
    out.append(str(s))


def parse(line):
    p = line.split(",", 5)
    if len(p) < 6:
        return None
    return {
        "ts": p[0], "file": p[1], "line": p[2], "level": p[3].strip("()"),
        "tag": p[4].strip(), "msg": p[5], "raw": line,
    }


def collapse(msg):
    """Template-ize a message: replace digits/hex/IPs with placeholders."""
    t = msg
    t = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "<ip>", t)
    t = re.sub(r"\b0x[0-9A-Fa-f]+\b", "<hex>", t)
    t = re.sub(r"\b\d{4,}\b", "<N>", t)
    t = re.sub(r"\b\d+\b", "<n>", t)
    return t


w("; Normalized startup sample from: %s" % SRC)
w("; Source lines 1..%d (of %d total). Original log line numbers kept as [NNNN]." % (LIMIT, len(raw)))
w("; Format: [line] timestamp | file:line | level | tag | message")
w("; Repeated DataManager band-index loads and matching-queue timer ticks are collapsed with counts.")
w("=" * 120)

# Section 1: configuration (lines 1-24)
w()
w("## 1. Configuration dump (lines 1-24)")
for i, line in enumerate(lines[:24], 1):
    d = parse(line)
    if d:
        w("[%04d] %s | %s:%s | %s | %s | %s" % (
            i, d["ts"], d["file"], d["line"], d["level"], d["tag"], d["msg"]))
    else:
        w("[%04d] %s" % (i, line))

# Section 2: DataManager spam collapsed
dm = [(i + 1, parse(l)) for i, l in enumerate(lines) if parse(l) and parse(l)["file"] == "DataManager.cpp"]
w()
w("## 2. DataManager band-index spam (collapsed)")
w("; %d DataManager.cpp log lines in the first %d lines; first timestamp %s, last %s" % (
    len(dm), LIMIT, dm[0][1]["ts"], dm[-1][1]["ts"]))
ct = collections.Counter(d["msg"] for _, d in dm)
w("; %d distinct message templates:" % len(ct))
for tpl, n in ct.most_common():
    w(";   %4dx  %s" % (n, tpl))
w("; example (line %d): %s" % (dm[0][0], dm[0][1]["raw"]))
w("; example (line %d): %s" % (dm[-1][0], dm[-1][1]["raw"]))
w("; non-DataManager lines interleaved in the spam region (lines 25-557):")
for i in range(24, 557):
    d = parse(lines[i])
    if d and d["file"] != "DataManager.cpp":
        w("[%04d] %s | %s:%s | %s | %s | %s" % (
            i + 1, d["ts"], d["file"], d["line"], d["level"], d["tag"], d["msg"]))

# Section 3: startup events after spam: arena-config, contents-rule, chatting connect, start
w()
w("## 3. Post-DataManager startup sequence (lines 558-634)")
for i in range(557, 634):
    d = parse(lines[i])
    if d:
        w("[%04d] %s | %s:%s | %s | %s | %s" % (
            i + 1, d["ts"], d["file"], d["line"], d["level"], d["tag"], d["msg"]))

# Section 4: first peer accept and ping (lines 824-834)
w()
w("## 4. First inbound peer session / ping (lines 824-834)")
for i in range(823, 834):
    d = parse(lines[i])
    if d:
        w("[%04d] %s | %s:%s | %s | %s | %s" % (
            i + 1, d["ts"], d["file"], d["line"], d["level"], d["tag"], d["msg"]))

# Section 5: collapsed matching-queue timer ticks (635-1000)
w()
w("## 5. Periodic matching-queue ticks (lines 635-1000, collapsed)")
mq = [(i + 1, parse(l)) for i, l in enumerate(lines)
      if 635 <= i + 1 <= 1000 and parse(l) and parse(l)["tag"] == "[match]"]
w("; %d matching-queue tick lines; %d distinct templates:" % (len(mq), len(set(d["msg"] for _, d in mq))))
for tpl, n in collections.Counter(d["msg"] for _, d in mq).most_common():
    w(";   %4dx  %s" % (n, tpl))
w("; other (non-[match]) lines in 635-1000:")
for i in range(634, 1000):
    d = parse(lines[i])
    if d and d["tag"] != "[match]":
        w("[%04d] %s | %s:%s | %s | %s | %s" % (
            i + 1, d["ts"], d["file"], d["line"], d["level"], d["tag"], d["msg"]))

# Section 6: log format templates
w()
w("## 6. Distinct log format templates observed (all %d lines, template-ized)" % LIMIT)
tpls = collections.Counter()
for l in lines:
    d = parse(l)
    if d:
        tpls[(d["tag"], collapse(d["msg"]))] += 1
for (tag, tpl), n in sorted(tpls.items(), key=lambda x: (-x[1], x[0][0])):
    w("; %4dx %-34s %s" % (n, tag, tpl))

text = "\n".join(out) + "\n"
open(OUT, "w", encoding="utf-8").write(text)
print("wrote", OUT, "(%d lines, %d bytes)" % (len(out), len(text)))
print("DataManager spam lines (first 1000):", len(dm))
print("distinct log templates:", len(tpls))
