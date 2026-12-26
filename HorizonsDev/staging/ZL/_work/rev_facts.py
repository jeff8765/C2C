# reviewer r14-rev-f: print short snippets of the saved sources around each claim
import sys, os, re, glob
sys.dont_write_bytecode = True
SRC = sys.argv[1]
CHECKS = [l.split('|', 1) for l in open(sys.argv[2], encoding='utf-8').read().splitlines() if '|' in l]
for fpat, rx in CHECKS:
    files = glob.glob(os.path.join(SRC, fpat.strip()))
    if not files:
        print('## NO FILE %s' % fpat)
        continue
    for fn in files:
        t = open(fn, encoding='utf-8', errors='replace').read()
        hits = [m.start() for m in re.finditer(rx.strip(), t, re.I)]
        print('## %s  /%s/  %d hit(s)' % (os.path.basename(fn), rx.strip(), len(hits)))
        for h in hits[:2]:
            s = t[max(0, h - 160):h + 200].replace('\n', ' ')
            print('   ...' + s.encode('ascii', 'replace').decode() + '...')
