"""Grep all test logs for chatting/A2G lines (read-only)."""
import glob, os, sys

root = sys.argv[1] if len(sys.argv) > 1 else r'C:\serverside_re\arenalobby\tests\chat_run\log'
pats = ['ChattingServerChannel', 'A2G', 'connect to', 'protocol', 'chatting', 'Session.cpp,431', 'error']
for f in glob.glob(os.path.join(root, '**', '*.log'), recursive=True):
    try:
        with open(f, encoding='utf-8', errors='replace') as fh:
            lines = fh.readlines()
    except Exception:
        continue
    hits = [(i + 1, l.rstrip('\n')) for i, l in enumerate(lines)
            if any(p.lower() in l.lower() for p in pats)]
    if not hits:
        continue
    print('===', os.path.relpath(f, root), 'hits', len(hits))
    for i, l in hits[:40]:
        print('%5d %s' % (i, l[:300]))
