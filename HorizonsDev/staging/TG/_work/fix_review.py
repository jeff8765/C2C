# -*- coding: ascii -*-
"""One-off editor (kept for the record): applies r7-tg's review of 2026-11-14 to gen_tg.py. Re-running changes nothing."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_tg.py')
s = open(P, encoding='ascii').read()
R = [
    ("""'"For years my furnaces were without any covering or protection, and while attending them I have been for nights at the mercy of the wind and the rain." - Bernard Palissy', 'Bernard Palissy on his search for enamel glazes, Discours admirables (1580), as translated in Samuel Smiles, Self-Help (1859), chapter on the great potters'""",
     """'"I was forced to burn the tables and the flooring of my house, to cause the melting of the second composition." - Bernard Palissy', 'Bernard Palissy, Discours admirables (1580), on firing his enamel glazes, translated in Henry Morley, Palissy the Potter (1852) vol. II p. 223 (checked by reviewer r7-tg in the scan)'"""),
    ("""'"He invented a water-power reciprocator for the casting of agricultural implements. Thus the people got great benefit for little labor." - Book of the Later Han'""",
     """'"He invented a water-power reciprocator for the casting of agricultural implements ... Thus the people got great benefit for little labor." - Book of the Later Han'"""),
    ("""a translator's bracketed (iron) is left out\"""",
     """a translator's bracketed (iron) is left out, and the sentence between the two (on push-bellows) is marked by the ellipsis\""""),
    ("""'"These elements perplex us in our researches, baffle us in our speculations, and haunt us in our very dreams." - William Crookes', 'William Crookes, Genesis of the Elements, lecture at the Royal Institution, printed in The Chemical News vol. 55 no. 1422, 25 February 1887 (said of the elements in a lecture that goes on to the rare earths)'""",
     """'"These earths form a group to themselves; chemically, they are so much alike that it taxes the utmost skill of the chemist to effect even a partial separation ..." - William Crookes', 'William Crookes, Genesis of the Elements, lecture at the Royal Institution, 18 February 1887, printed in The Chemical News vol. 55 no. 1422, 25 February 1887, p. 83 (of the rare earths; the sentence continues, and is cut at the ellipsis)'"""),
    ("""founded by two Americans in the 1850s to work Hancock's patents, made boots \"""",
     """founded by two Americans in 1856, made boots \""""),
]
for old, new in R:
    if old in s:
        s = s.replace(old, new)
        print('applied:', old[:60])
    elif new not in s:
        raise SystemExit('NOT FOUND: ' + old[:80])
open(P, 'w', encoding='ascii', newline='\n').write(s)
