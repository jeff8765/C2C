"""One line per live improvement from improvements_live_*.txt: python census_compact.py <census txt>"""
import sys, re
cur = None
rows = []
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    line = line.rstrip('\n')
    if line.startswith('== '):
        m = re.match(r'== (\S+) \[(.*?)\]', line)
        cur = {'type': m.group(1).replace('IMPROVEMENT_', ''), 'file': m.group(2).replace('_CIV4ImprovementInfos.xml', '').replace('CIV4ImprovementInfos.xml', 'core'),
               'y': '', 'flags': '', 'up': '', 'terr': '', 'builds': 0, 'tech': '', 'feat': ''}
        rows.append(cur)
    elif cur is None:
        continue
    elif line.startswith('   yields'):
        m = re.search(r"yields F/P/C \[(.*?)\]", line)
        cur['y'] = '/'.join(x.strip(" '") for x in m.group(1).split(',')) if m.group(1) else '-'
    elif line.startswith('   flags'):
        cur['flags'] = line[9:].strip()
    elif line.startswith('   upgrade'):
        m = re.match(r'   upgrade (\S*) time \S* pillage (\S*) alt', line)
        if m:
            cur['up'] = (m.group(1).replace('IMPROVEMENT_', '') or '-') + '<' + (m.group(2).replace('IMPROVEMENT_', '') or '-')
    elif line.startswith('   terrains'):
        t = line[12:].split()
        cur['terr'] = ' '.join(t[:4]) + (' +%d' % (len(t) - 4) if len(t) > 4 else '')
    elif line.startswith('   features'):
        cur['feat'] = line[12:].strip()[:40]
    elif line.startswith('   mapcat'):
        m = re.search(r'prereqtech (\S*)', line)
        cur['tech'] = m.group(1).replace('TECH_', '') if m else ''
    elif line.startswith('   build'):
        cur['builds'] += 1
for r in rows:
    print('%-34s %-14s %-9s b%d %-22s up<pil %-44s | %s | %s %s' % (r['type'], r['file'][:14], r['y'], r['builds'], r['tech'][:22], r['up'][:44], r['flags'][:60], r['terr'], ('feat ' + r['feat']) if r['feat'] else ''))
