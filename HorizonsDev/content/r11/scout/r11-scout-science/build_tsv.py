"""Build scout\candidates_r11-scout-science.tsv from rows_*.txt (one row per line, fields separated by ' || ',
order: domain type name era from also to note dup_check unlocks rank). Lines starting with # are skipped."""
import os, glob
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(os.path.dirname(here), 'candidates_r11-scout-science.tsv')
H = ['domain', 'type', 'name', 'era', 'from', 'also', 'to', 'note', 'dup_check', 'unlocks', 'rank']
lines = ['\t'.join(H)]
for f in sorted(glob.glob(os.path.join(here, 'rows_*.txt'))):
    for ln in open(f, encoding='utf-8'):
        ln = ln.strip()
        if not ln or ln.startswith('#'): continue
        p = [x.strip() for x in ln.split(' || ')]
        if len(p) != 11:
            raise SystemExit('%s: %d fields: %s' % (os.path.basename(f), len(p), ln[:80]))
        lines.append('\t'.join(p))
open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print(len(lines) - 1, 'rows ->', out)
