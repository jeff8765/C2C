"""grep a source for phrases: python -B chk.py File.txt "phrase1" "phrase2" ..."""
import sys, re, io
t = io.open('src/' + sys.argv[1], encoding='utf-8').read().replace('\n', ' ')
for ph in sys.argv[2:]:
    hits = [m.start() for m in re.finditer(ph, t, re.I)]
    print('==', ph, len(hits))
    for h in hits[:2]:
        print('   ', t[max(0, h - 160):h + 200].encode('ascii', 'replace').decode())
