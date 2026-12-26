# Reviewer: where does the live game already tell an anchor?  python rev_told.py "<regex>" [...]  (Assets GameText, read only)
import os, re, sys, glob
A = r'C:\Program Files (x86)\Steam\steamapps\common\Sid Meier' + "'" + r's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets'
files = [f for f in glob.glob(os.path.join(A, '**', '*.xml'), recursive=True) if 'Text' in os.path.basename(f)]
rx_entry = re.compile(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', re.S)
for pat in sys.argv[1:]:
    for f in files:
        try:
            t = open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if not re.search(pat, t, re.I):
            continue
        for tag, eng in rx_entry.findall(t):
            for s in re.split(r'(?<=[.!?])\s+', eng):
                if re.search(pat, s, re.I):
                    print('[%s] %s %s: %s' % (pat, os.path.basename(f)[:30], tag[:44], s.strip()[:260].encode('ascii', 'replace').decode()))
