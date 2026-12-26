# one-off text corrections to gen_nm.py after the fact check (r14-th6); kept for the record
import io, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_nm.py')
t = io.open(F, encoding='ascii').read()
PAIRS = [
    ('"The Lamp of Memory", aphorism 31;', '"The Lamp of Memory", section XX;'),
    ('"Morris founded a society against it. The congress at Athens in 1931 agreed a seven-point manifesto for "\n'
     '          "restoration, and the charter of Venice of 1964, sixteen articles long, set the rules still followed: "\n'
     '          "keep the authentic fabric, repair rather than rebuild, and let every addition be recognisable.',
     '"Morris founded a society against it. The congress at Athens in 1931 agreed a seven-point manifesto for "\n'
     '          "restoration, and the charter of Venice of 1964, sixteen articles long, asked for respect for the "\n'
     '          "original material, ruled out reconstruction and required replaced parts to be distinguishable.'),
    ('The German "\n          "architect Albrecht Meydenbauer named the art of measuring buildings from photographs photogrammetry in "\n'
     '          "1867,',
     'The German "\n          "architect Albrecht Meydenbauer coined the word photogrammetry, measurement from photographs, in "\n'
     '          "1867,'),
    ('has been reproduced four times, most recently in a centre', 'has been reproduced several times, most recently in a centre'),
    ('"churches, castles and ruins he found. Every listed building receives a file, and every change to it "\n'
     '        "needs the office\'s consent. France came to distinguish',
     '"churches, castles and ruins he found. From such tours grew the lists of protected buildings. France "\n'
     '        "came to distinguish'),
    ('"In 1849 John Ruskin called the restoration of "\n        "his day a lie,',
     '"In 1849 John Ruskin wrote that restoration "\n        "was a lie from beginning to end,'),
    ('Its rule of protection in place of restoration shaped the later charters: "\n'
     '        "the conference at Athens in 1931 and the charter of Venice in 1964 asked that old fabric be kept, "\n'
     '        "repaired with care and never imitated in a way that deceives.',
     'The National Trust took up its approach of protection "\n'
     '        "rather than restoration from 1895, and the charter of Venice of 1964 asked that replaced parts be "\n'
     '        "distinguishable from the original so that restoration does not falsify the evidence.'),
    ('"Depression; it never stopped, and its measured drawings, photographs and histories now fill the "\n'
     '        "national library.',
     '"Depression; it never stopped, and its measured drawings, photographs and histories are kept in the "\n'
     '        "Library of Congress.'),
    ('"record whole towns at risk. Such archives later served as the primary sources of the preservation "\n'
     '        "movement, and its present successor holds',
     '"record whole towns at risk. The American survey gave the young preservation movement its primary "\n'
     '        "sources, and the English record\'s present successor holds'),
    ('"since 1908 was merged on 1 April 1999 into the national heritage body, which advises on listing, gives "\n'
     '        "grants for repairs and is consulted on plans that touch historic places.',
     '"since 1908 was merged on 1 April 1999 into the national heritage body."'),
    ('"of colour images, filled sixty gigabytes. Later projects scanned whole cathedrals, and divers now map "',
     '"of colour images, filled sixty gigabytes. Later projects scanned whole cathedrals, and maritime "\n'
     '        "archaeologists map "'),
    ('"The sea keeps what it swallows. The Swedish warship Vasa sank on her maiden voyage in 1628 about 1,300 "\n'
     '        "metres from where she was launched;',
     '"The sea keeps what it swallows. The Swedish warship Vasa sank in 1628 after sailing about 1,300 metres "\n'
     '        "on her maiden voyage;'),
    ('"and historical monuments, and they published their inventories county by county for almost a century. "',
     '"and historical monuments, and they compiled their inventories county by county. "'),
]
for a, b in PAIRS:
    if a not in t:
        print('MISSING:', a[:90])
    t = t.replace(a, b)
io.open(F, 'w', encoding='ascii', newline='\n').write(t)
print('done')
