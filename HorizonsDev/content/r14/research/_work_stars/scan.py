# Read-only scan of the live Assets XML: techs, disabled techs, everything that names them, English text.
import os, re, sys, pickle, xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
OUT = os.path.join(MOD, r"HorizonsDev\content\r14\research\_work_stars")
ASSETS = os.path.join(MOD, "Assets")

def strip(tag):
    return tag.split('}', 1)[-1]

files = []
for root, ds, fs in os.walk(ASSETS):
    for f in fs:
        if f.lower().endswith('.xml'):
            files.append(os.path.join(root, f))

techs = {}      # type -> dict
entries = []    # (file, kind, type, elem) for entries with <Type>
text = {}
bad = []
for fp in files:
    try:
        tree = ET.parse(fp)
    except Exception as e:
        bad.append((fp, str(e)[:80])); continue
    r = tree.getroot()
    for el in r.iter():
        el.tag = strip(el.tag) if isinstance(el.tag, str) else el.tag
    if strip(r.tag) == 'Civ4GameText':
        for t in r.iter('TEXT'):
            tg = t.find('Tag'); en = t.find('English')
            if tg is not None and en is not None:
                s = en.text or ''
                if not s.strip():
                    tx = en.find('Text')
                    if tx is not None: s = tx.text or ''
                text[tg.text] = s
        continue
    for el in r.iter():
        ty = el.find('Type')
        if ty is not None and ty.text and len(list(el)) > 1:
            entries.append((os.path.relpath(fp, MOD), el.tag, ty.text.strip(), el))
            if el.tag == 'TechInfo':
                d = {c.tag: (c.text or '').strip() for c in el if len(list(c)) == 0}
                d['file'] = os.path.relpath(fp, MOD)
                d['and'] = [p.text for p in el.iter('PrereqTech') if p.text]
                andp = el.find('AndPreReqs'); orp = el.find('OrPreReqs')
                d['andp'] = [p.text for p in andp] if andp is not None else []
                d['orp'] = [p.text for p in orp] if orp is not None else []
                techs[ty.text.strip()] = d

dead = {t for t, d in techs.items() if d.get('bDisable') == '1'}
# references
refs = []
for fp, kind, ty, el in entries:
    if kind == 'TechInfo':
        continue
    def walk(e, path):
        for c in e:
            p = path + '/' + c.tag
            if c.text and c.text.strip() in dead:
                refs.append((fp, kind, ty, p, c.text.strip()))
            walk(c, p)
    walk(el, '')
pickle.dump({'techs': techs, 'dead': dead, 'refs': refs, 'text': text, 'bad': bad,
             'entries': [(a, b, c) for a, b, c, _ in entries]}, open(os.path.join(OUT, 'scan.pkl'), 'wb'))
print('files', len(files), 'bad', len(bad), 'techs', len(techs), 'dead', len(dead), 'refs', len(refs), 'text', len(text))
for b in bad[:10]: print('BAD', b)
