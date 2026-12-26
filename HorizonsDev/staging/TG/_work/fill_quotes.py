# -*- coding: ascii -*-
"""One-off editor (kept for the record): put the verified quotations into gen_tg.py's TT table, replacing the
PENDING placeholders. Running it again changes nothing. Sources: notes_TG.md, section "Quotations"."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'gen_tg.py')
Q = {
    'TECH_HZ_CHARCOAL_BURNING': (
        '"The best charcoal is made from the closest wood ... wherefore these are used in silver-mines for the first '
        'smelting of the ore." - Theophrastus',
        'Theophrastus, Enquiry into Plants, book V chapter 9 (about 300 BC), translated by Arthur Hort (Loeb, 1916)'),
    'TECH_HZ_GLAZING': (
        '"For years my furnaces were without any covering or protection, and while attending them I have been for nights '
        'at the mercy of the wind and the rain." - Bernard Palissy',
        'Bernard Palissy on his search for enamel glazes, Discours admirables (1580), as translated in Samuel Smiles, '
        'Self-Help (1859), chapter on the great potters'),
    'TECH_HZ_COKE_SMELTING': (
        '"He not discouraged, had the coal coak\'d into Cynder, as is done for drying Malt, and it then succeeded to his '
        'satisfaction." - Abiah Darby',
        'Abiah Darby, undated letter about her father-in-law Abraham Darby I (about 1775, after T. S. Ashton, Iron and '
        'Steel in the Industrial Revolution), spelling of the transcription'),
}
s = open(P, encoding='ascii').read()
for tech, (quote, src) in Q.items():
    i = s.index("TT['%s'] = (" % tech)
    j = s.index("TT['", i + 5) if "TT['" in s[i + 5:] else s.index('# ====', i)
    block = s[i:j]
    if 'QUOTE_PENDING' not in block:
        continue
    block = block.replace("'QUOTE_PENDING', 'SOURCE_PENDING'", '%r, %r' % (quote, src))
    s = s[:i] + block + s[j:]
    print('filled', tech, len(quote))
s = s.replace("vol. 55 no. 1422, 25 February 1887 (said of the rare earths)'",
              "vol. 55 no. 1422, 25 February 1887 (said of the elements in a lecture that goes on to the rare earths)'")
open(P, 'w', encoding='ascii', newline='\n').write(s)
