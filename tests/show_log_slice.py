import sys, glob, os

f = sys.argv[1]
a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
b = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
if '*' in f:
    fs = glob.glob(f)
    f = max(fs, key=os.path.getmtime)
with open(f, encoding='utf-8', errors='replace') as fh:
    for i, line in enumerate(fh, 1):
        if a <= i <= b:
            print('%5d %s' % (i, line.rstrip('\n')[:400]))
