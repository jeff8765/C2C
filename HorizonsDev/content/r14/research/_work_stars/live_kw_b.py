# Live items whose texts speak of the interstellar: keyword search over English text, mapped to loaded entries.
import os, re, pickle, collections, xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
W = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(os.path.join(W, 'scan.pkl'), 'rb'))
text, techs = d['text'], d['techs']
dead = {t for t, x in techs.items() if x.get('bDisable') == '1'}
SKIP = ('P2K_Multimaps_Test', 'zWIP', 'Alt_Timelines', 'Bad_Karma')
KW = re.compile(r"(?i)\b(?:interstellar|exoplanet|proxima\b|alpha centauri|barnard|tau ceti|epsilon eridani|trappist|"
                r"generation ship|worldship|seedship|sleeper ship|embryo ship|embryo colon|starshot|light ?sail|laser sail|oort|heliopause|"
                r"heliosphere|interstellar medium|daedalus|project icarus|longshot|starwisp|bussard|ramjet|von neumann|"
                r"bracewell|gravitational lens|focal mission|other stars|another star|nearest star|light[- ]years?|"
                r"golden record|pioneer plaque|arecibo message|daughter world|exo-earth|'oumuamua|oumuamua|borisov|"
                r"voyager (?:1|2|i|ii|program|probe|golden)|new horizons|lightyears|ross 128|wolf 359|luyten|gliese|teegarden|kepler-?\d)")
# loaded entries: Type -> (kind, file, all text keys, gates, mapcats)
ent = {}
paths = []
for root, ds, fs in os.walk(os.path.join(MOD, 'Assets')):
    if any(x in root for x in SKIP): continue
    for f in fs:
        if f.lower().endswith('.xml'): paths.append(os.path.join(root, f))
def s(t): return t.split('}')[-1] if isinstance(t, str) else t
for fp in sorted(paths, key=lambda p: (1 if 'Modules' in p else 0, p)):
    try: r = ET.parse(fp).getroot()
    except Exception: continue
    if s(r.tag) == 'Civ4GameText': continue
    for el in r.iter():
        ty = None
        for c in el:
            if s(c.tag) == 'Type': ty = (c.text or '').strip()
        if not ty or len(list(el)) < 2: continue
        keys = set(); gates = set(); req = []
        for c in el.iter():
            v = (c.text or '').strip()
            if v.startswith('TXT_KEY_'): keys.add(v)
            if v in dead and s(c.tag) in ('PrereqTech', 'TechPrereq', 'TechReveal'): gates.add(v)
            if s(c.tag) in ('PrereqTech', 'TechPrereq') and v and v not in ('NONE',): req.append(v)
        e = ent.setdefault(ty, dict(kind=s(el.tag), file=os.path.relpath(fp, MOD), keys=set(), gates=set(), req=[]))
        e['keys'] |= keys; e['gates'] |= gates
        if req: e['req'] = req
        if 'Modules' in fp: e['file'] = os.path.relpath(fp, MOD)
key2ty = collections.defaultdict(set)
for ty, e in ent.items():
    for k in e['keys']: key2ty[k].add(ty)
hits = collections.OrderedDict()
for k, v in text.items():
    if not v: continue
    m = KW.findall(v)
    if not m: continue
    for ty in key2ty.get(k, ()):
        hits.setdefault(ty, set()).update(x.lower() for x in m)
out = open(os.path.join(W, 'live_kw3.txt'), 'w', encoding='utf-8')
for ty, kws in sorted(hits.items(), key=lambda kv: (ent[kv[0]]['kind'], kv[0])):
    e = ent[ty]
    if e['gates'] or (e['kind']=='TechInfo' and ty in dead): continue
    tech = e['req'][0] if e['req'] else '-'
    col = techs.get(tech, {}).get('iGridX', '')
    descs = [k for k in e['keys'] if k.endswith(ty.split('_', 1)[-1]) or k == 'TXT_KEY_' + ty]
    nm = text.get(sorted(e['keys'])[0], '') if not descs else text.get(descs[0], '')
    for k in e['keys']:
        if not (k.endswith('_PEDIA') or k.endswith('_HELP') or k.endswith('_STRATEGY') or k.endswith('_QUOTE')):
            nm = text.get(k, nm); break
    out.write('\t'.join([e['kind'], ty, re.sub(r'\s+', ' ', nm or '')[:60], tech, col,
                         '/'.join(sorted(kws))[:80], e['file']]) + '\n')
out.close()
pickle.dump(ent, open(os.path.join(W, 'ent.pkl'), 'wb'))
print(len(hits))
