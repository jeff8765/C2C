# -*- coding: ascii -*-
"""One-off: updates notes_TG.md after r7-tg's review (2026-11-14)."""
import os, re
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'notes_TG.md')
s = open(P, encoding='utf-8').read()
lines = s.split('\n')
out = []
for l in lines:
    if l.startswith('| Glazing |'):
        l = ('| Glazing | "I was forced to burn the tables and the flooring of my house, to cause the melting of the second '
             'composition." (Bernard Palissy) | Discours admirables (1580), tr. Henry Morley, Palissy the Potter (1852) vol. II '
             'p. 223 - found and checked in the scan by reviewer r7-tg (replaces the Smiles passage used before). |')
    elif l.startswith('| Blast Furnace |'):
        l = ('| Blast Furnace | "He invented a water-power reciprocator for the casting of agricultural implements ... Thus '
             'the people got great benefit for little labor." (Book of the Later Han) | Hou Hanshu, biography of Du Shi '
             '(AD 31), tr. Needham, SCC 4.2 p. 370; https://en.wikipedia.org/wiki/Du_Shi . Needham\'s "(iron)" left out; the '
             'ellipsis marks the sentence on push-bellows between the two. |')
    elif l.startswith('| Rare Earth Processing |'):
        l = ('| Rare Earth Processing | "These earths form a group to themselves; chemically, they are so much alike that '
             'it taxes the utmost skill of the chemist to effect even a partial separation ..." (William Crookes) | Genesis of '
             'the Elements, Royal Institution lecture 18 Feb 1887, Chemical News 55 no. 1422 (25 Feb 1887) p. 83; '
             'https://archive.org/details/s713id13691570/page/83/mode/1up . Said of the rare earths (strict fit, found by '
             'reviewer r7-tg); the sentence continues and is cut at the ellipsis. The earlier "These elements perplex us" '
             'line was about the elements in general and was replaced. |')
    elif l.startswith('* **Crookes quotation**'):
        l = '* **Crookes quotation**: replaced by the strict-fit rare-earth sentence of the same lecture (review of r7-tg).'
    out.append(l)
s = '\n'.join(out)
s = s.replace("* North British Rubber Co. (Norris and Parmelee, 1855/56, Hancock's patents)",
              "* North British Rubber Co. (Norris and Parmelee, arrived January 1856 to work a Goodyear patent per Wikipedia "
              "'Hunter Boot Ltd' citing Woodruff 1955; Canmore says Hancock's - the text now names no patent)")
s += ('\n## Review by r7-tg (2026-11-14) - applied\n\n'
      'Applied with `_work\\fix_review.py`: Palissy furniture quotation (Morley 1852), ellipsis in the Du Shi quotation, '
      'strict-fit Crookes sentence, no patent named for the North British Rubber Company. Left to the coordinator: '
      'Water-Blown Furnace on iron ore with a river gate instead of iron ingots, and the furnace / Coke Ovens production '
      'percentages against Forge (+15), Foundry (+25) and Cottage Industry (+15).\n')
open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('notes updated')
