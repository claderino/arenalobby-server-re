import glob, os, re, difflib, sys

def latest(d):
    fs = [f for f in glob.glob(d + r'\log\*.log') if 'matching' not in f]
    return max(fs, key=os.path.getmtime)

def norm(p):
    out = []
    for line in open(p, encoding='utf-8', errors='replace'):
        s = re.sub(r'^\d{4}/\d\d/\d\d-\d\d:\d\d:\d\d\.\d\d\d,', '', line.strip())
        s = s.replace(r'C:\serverside_re\arenalobby\tests\orig_run', '<RUN>')
        s = s.replace(r'C:\serverside_re\arenalobby\tests\our_run', '<RUN>')
        s = re.sub(r'0x[0-9A-Fa-f]+', '0xPTR', s)
        out.append(s)
    return out

a = norm(latest(r'C:\serverside_re\arenalobby\tests\orig_run'))
b = norm(latest(r'C:\serverside_re\arenalobby\tests\our_run'))
# compare startup prefix only: up to the "start, daemon" record
def cut(lines):
    for i, l in enumerate(lines):
        if 'Daemon.cpp,530' in l:
            return lines[:i+1]
    return lines[:650]
a, b = cut(a), cut(b)
print('orig startup lines=%d our startup lines=%d' % (len(a), len(b)))
diff = list(difflib.unified_diff(a, b, fromfile='orig', tofile='our', n=0))
print('diff hunks lines=%d' % len(diff))
print('\n'.join(diff[:100]))
