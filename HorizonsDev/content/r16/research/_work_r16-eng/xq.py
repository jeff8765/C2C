"""xq.py <tag> <regex-on-entry> [files/globs...] : print entries <tag>...</tag> (comments blanked) whose text matches.
Options via env: XQ_FULL=1 print whole entry, else Type + matching lines."""
import re, sys, glob, os
ROOT = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
tag, rx = sys.argv[1], re.compile(sys.argv[2], re.S)
pats = sys.argv[3:] or ["**/*.xml"]
full = os.environ.get("XQ_FULL")
files = []
for p in pats:
    files += glob.glob(os.path.join(ROOT, p), recursive=True)
for f in sorted(set(files)):
    try:
        s = open(f, encoding="utf-8", errors="replace").read()
    except Exception:
        continue
    if "<" + tag + ">" not in s and "<" + tag + " " not in s:
        continue
    s = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r"<%s>(.*?)</%s>" % (tag, tag), s, re.S):
        b = m.group(1)
        if not rx.search(b):
            continue
        t = re.search(r"<Type>(.*?)</Type>", b)
        print("=== %s  %s" % (t.group(1) if t else "?", os.path.relpath(f, ROOT)))
        if full:
            print(re.sub(r"\n\s*\n+", "\n", b).rstrip())
