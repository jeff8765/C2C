import pickle, os, collections, re
W = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(os.path.join(W, 'scan.pkl'), 'rb'))
techs, dead, refs, text = d['techs'], d['dead'], d['refs'], d['text']
dead.discard('TECH_DUMMY')
GATE = {'/PrereqTech', '/TechPrereq', '/TechTypes/PrereqTech', '/TechReveal', '/PrereqTech'}
# entry -> (file, desc key) lookup
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
descs = {}
rows = collections.OrderedDict()
other = collections.Counter()
for fp, kind, ty, path, tech in refs:
    if tech not in dead: continue
    if path in GATE:
        rows.setdefault((kind, ty), [fp, set()])[1].add(tech)
    else:
        other[(kind, path)] += 1
# fetch descriptions
need = collections.defaultdict(set)
for (kind, ty), (fp, ts) in rows.items(): need[fp].add(ty)
for fp, tys in need.items():
    r = ET.parse(os.path.join(MOD, fp)).getroot()
    for el in r.iter():
        if not isinstance(el.tag, str): continue
        ty = None
        for c in el:
            if isinstance(c.tag, str) and c.tag.split('}')[-1] == 'Type': ty = (c.text or '').strip()
        if ty in tys:
            for c in el:
                if isinstance(c.tag, str) and c.tag.split('}')[-1] == 'Description':
                    descs[ty] = re.sub(r'\s+', ' ', text.get((c.text or '').strip(), c.text or ''))[:70]
def era(t): return techs[t].get('Era', '').replace('C2C_ERA_', '')
o = open(os.path.join(W, '..', 'dead_interstellar.tsv'), 'w', encoding='utf-8')
o.write('kind\ttype\tname\tgating_dead_techs\tera_of_gate\tfile\n')
for t in sorted(dead, key=lambda t: (int(techs[t].get('iGridX', 0)), t)):
    o.write('TechInfo\t%s\t%s\t-\t%s (col %s)\t%s\n' % (t, re.sub(r'\s+', ' ', text.get(techs[t].get('Description'), '')), era(t), techs[t].get('iGridX'), techs[t]['file']))
cnt = collections.Counter(); bym = collections.Counter()
for (kind, ty), (fp, ts) in sorted(rows.items()):
    cnt[kind] += 1
    mod = 'core' if 'Modules' not in fp else fp.split('\\')[2]
    bym[(kind, mod)] += 1
    o.write('%s\t%s\t%s\t%s\t%s\t%s\n' % (kind, ty, descs.get(ty, ''), ','.join(sorted(ts)), '/'.join(sorted({era(t) for t in ts})), fp))
o.close()
print(cnt)
print(sorted(bym.items()))
print(other)
