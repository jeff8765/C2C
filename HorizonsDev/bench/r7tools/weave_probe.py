# Stage 1 of round 7 installs TX + TV + TI only.  The weave's placeholder text file is EMPTY since 14:54 (every text
# key of the 141 technologies is now defined by a staged thread batch, and those batches are not part of this stage),
# so a plain "test_stage.py install TX TV TI" would give 141 technologies whose name, pedia text and quotation are raw
# TXT_KEY_ strings.  This script builds a PROBE copy of the weave output for "test_stage.py install ... --weave <dir>":
# the module tech file, the patch script and its data are byte-identical copies; only the placeholder text file is
# written anew - for every text key the module tech file names that neither TX / TV / TI nor the installed pack
# defines: the technology's display name from TECH_PLAN_R7.tsv, and plain placeholder sentences for the other texts.
#   python weave_probe.py            builds <scratch>\weave_probe and prints what it did
import hashlib, io, os, re, shutil, sys
from xml.sax.saxutils import escape

SP = os.path.dirname(os.path.abspath(__file__))
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
OUT = os.path.join(HZ, 'content', 'r7', 'weave', 'out')
DST = os.path.join(SP, 'weave_probe')
PH = 'Horizons_TX_placeholder_CIV4GameText.xml'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def tags(path):
    return set(re.findall(r'<Tag>\s*(TXT_KEY_[A-Z0-9_]+)\s*</Tag>', re.sub(r'<!--.*?-->', '', io.open(path, encoding='utf-8', errors='replace').read(), flags=re.S)))


mod_xml = re.sub(r'<!--.*?-->', '', io.open(os.path.join(OUT, 'Horizons_TX_CIV4TechInfos.xml'), encoding='utf-8').read(), flags=re.S)
plan = {}
rows = io.open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8').read().split('\n')
head = rows[0].rstrip('\r').split('\t')
for r in rows[1:]:
    if r.strip():
        d = dict(zip(head, r.rstrip('\r').split('\t')))
        plan[d['type']] = d['name']
need = []          # (key, kind, tech type)
for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', mod_xml, flags=re.S):
    e = m.group(1)
    t = re.search(r'<Type>\s*(\S+?)\s*</Type>', e).group(1)
    for tag in re.findall(r'<(\w+)>\s*(TXT_KEY_[A-Z0-9_]+)\s*</\1>', e):
        need.append((tag[1], tag[0], t))
have = set()
for b in ('TX', 'TV', 'TI'):
    d = os.path.join(HZ, 'staging', b, 'XML', 'GameText', 'Modules', 'Horizons')
    for f in os.listdir(d) if os.path.isdir(d) else []:
        if f.lower().endswith('.xml'):
            have |= tags(os.path.join(d, f))
d = os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')
for f in os.listdir(d):
    if f.lower().endswith('.xml'):
        have |= tags(os.path.join(d, f))
missing = [n for n in need if n[0] not in have]
kinds = {}
for k, kind, t in need:
    kinds[kind] = kinds.get(kind, 0) + 1
print('the module tech file names %d text keys (%s); defined by TX / TV / TI or the installed pack: %d; missing: %d' % (
    len(need), ', '.join('%s %d' % kv for kv in sorted(kinds.items())), len(need) - len(missing), len(missing)))

TEXTS = {
    'Civilopedia': 'Test stage of round 7: the Civilopedia text of this technology comes with its thread batch.',
    'Quote': '"The text of this technology comes with its thread batch." - Horizons test stage',
    'Strategy': 'Test stage of round 7: the strategy text of this technology comes with its thread batch.',
    'Help': 'Test stage of round 7.',
}
lines = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- TEMPORARY texts of the round-7 test stage (bench owner, stage 1): names of the new technologies from TECH_PLAN_R7.tsv, placeholders for their other texts. Written by weave_probe.py; installed and removed by tools/test_stage.py. -->',
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
seen = set()
unnamed = []
for key, kind, t in missing:
    if key in seen:
        continue
    seen.add(key)
    if kind == 'Description':
        if t not in plan:
            unnamed.append(t)
        text = plan.get(t, t)
    else:
        text = TEXTS.get(kind, 'Test stage of round 7.')
    text.encode('ascii')        # the game font: ASCII only
    lines += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % escape(text), '\t</TEXT>']
lines.append('</Civ4GameText>')
if os.path.isdir(DST):
    shutil.rmtree(DST)
os.makedirs(DST)
same = []
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    if os.path.isfile(p) and f != PH:
        shutil.copy2(p, os.path.join(DST, f))
        same.append('%s %s' % (f, 'identical' if sha(p) == sha(os.path.join(DST, f)) else 'DIFFERENT'))
io.open(os.path.join(DST, PH), 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')
print('probe folder %s:' % DST)
for s in same:
    print('  ' + s)
print('  %s: %d keys written (%d technology names from the plan%s)' % (PH, len(seen), len([1 for k, kind, t in missing if kind == 'Description']),
                                                                 '; NOT in the plan: %s' % unnamed if unnamed else ''))
