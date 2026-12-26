# -*- coding: ascii -*-
"""Cross-check IG Types and English names against everything the other batches have staged so far."""
import os, re, collections
from lxml import etree
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # ...\staging
types = collections.defaultdict(list)
names = collections.defaultdict(list)
NS = '{http://www.firaxis.com}'
for base, dirs, fs in os.walk(S):
    for f in fs:
        if not f.lower().endswith('.xml'):
            continue
        p = os.path.join(base, f)
        batch = os.path.relpath(p, S).split(os.sep)[0]
        try:
            root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
        except Exception as ex:
            print('unparsable', p, str(ex)[:80])
            continue
        if 'gametext' in f.lower():
            for t in root.iter(NS + 'TEXT'):
                tag = t.findtext(NS + 'Tag') or ''
                eng = (t.findtext(NS + 'English') or '').strip()
                if not tag.endswith(('_PEDIA', '_STRATEGY', '_HELP', '_QUOTE')) and len(eng) < 70:
                    names[eng.lower()].append((batch, tag))
        else:
            for e in root.iter():
                if isinstance(e.tag, str) and e.tag.rsplit('}', 1)[-1] == 'Type':
                    v = (e.text or '').strip()
                    if v.startswith(('BUILDING_HZ_', 'UNIT_HZ_', 'BONUS_HZ_')):
                        types[v].append(batch)
print('staged types:', len(types), ' staged short names:', len(names))
for t, b in types.items():
    if len(b) > 1:
        print('TYPE in several places:', t, b)
for n, lst in names.items():
    if len(lst) > 1 and any(b == 'IG' for b, _ in lst):
        print('NAME shared:', n, lst)
print('IG names:', len([n for n, lst in names.items() if any(b == 'IG' for b, _ in lst)]))
pat = re.compile(r'URAN|NEPTUN|TRITON|KUIPER|DEUTER|DIAMOND|NITROGEN|RING_|SOLETTA|CRYO|VORTEX|OBERON|MIRANDA|TITANIA|ARIEL|UMBRIEL|NEREID|PROTEUS|GLOBE|VERRIER|HERSCHEL|THOLIN|ICE_|WATER_ICE|SUPERCOND|LIGHTSAIL|PLASMA')
for t, b in sorted(types.items()):
    if 'IG' in b:
        continue
    if pat.search(t):
        print('  thematic neighbour in another batch:', t, b)
