# -*- coding: utf-8 -*-
"""Read-only survey helper for batch QP: entertainment buildings of the live mod by era (from HZ/survey/buildings_all.tsv)."""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TSV = os.path.join(HZ, 'survey', 'buildings_all.tsv')
KW = re.compile(r'(?i)theat|amphithe|odeon|opera|music|concert|circus|cinema|stage|drama|perform|minstrel|bard|story|storyt|dance|playhouse|'
                r'vaudev|stadium|holo|arena|festival|carnival|fair|tavern|jongleur|troubad|jester|acrobat|puppet|recital|orchestr|'
                r'entertain|ballet|fire pit|campfire|drum|lyre|song|hall|club|show|circle|gather|hearth|tent|cabaret|broadway|kabuki|noh|'
                r'zero.?g|virtual|immersive|sensorium')
rows = list(io.open(TSV, encoding='utf-8'))
hdr = rows[0].rstrip('\n').split('\t')
ix = dict((h, i) for i, h in enumerate(hdr))
out = []
for r in rows[1:]:
    c = r.rstrip('\n').split('\t')
    if len(c) < len(hdr):
        c += [''] * (len(hdr) - len(c))
    if c[ix['Class']] != 'REG' or c[ix['Buildable']] != '1':
        continue
    name = c[ix['EnglishName']]
    if not KW.search(name) and not KW.search(c[ix['Type']]):
        continue
    if c[ix['ReligionType']] or c[ix['PrereqReligion']]:
        continue
    gx = c[ix['EffGridX']]
    out.append((int(gx) if gx.isdigit() else 999, c[ix['Type']], name, c[ix['EffTech']], c[ix['EffEra']], c[ix['iCost']], c[ix['ObsoleteTech']], c[ix['MapScope']], c[ix['SourceFile']].split('\\')[-1]))
out.sort()
for o in out:
    print('%3s  %-45s %-36s %-34s %-12s %6s  obs=%-28s %-10s %s' % o)
