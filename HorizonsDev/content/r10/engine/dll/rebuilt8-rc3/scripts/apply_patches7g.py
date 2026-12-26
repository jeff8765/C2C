# -*- coding: utf-8 -*-
"""G1 of the round-8 engine work (2026-11-14): religion and corporation font characters.  Apply AFTER
apply_patches7.py (rounds 1-6 + 7).  Built as variant rebuilt7g (= rebuilt7 + G1).  NOT YET CONFIRMED IN THE GAME:
install it only after test F0 has shown that the live religion / corporation icons are missing today.

    python apply_patches7g.py                 apply to engine\\c2c\\Sources
    python apply_patches7g.py --check         report
    python apply_patches7g.py --src=<dir>     apply to another copy of Sources (a build copy)

The exe calls CvGameTextMgr::assignFontIds(iFirstSymbolCode, 25) and the DLL numbers every font symbol class from
the code passed: yields, commerces, 2 per religion and 2 per corporation over the TGA-padded lists (50 + 50),
properties, invisibles, the 33 named symbols and the resources.  Only the four religion / corporation setters threw
the passed code away and hard-wired the codes of the vanilla exe (which passes 8483): 8550 + 2 x TGA index (holy
city + 1) and 8650 + 2 x TGA index (headquarters + 1).  The exe of this install passes 256 (bench symbol dumps: food
256, gold 275, crime 550, happy 625, wheat 675 ...), so every class numbered from the passed code sits 8225 below the
vanilla codes, while religions and corporations kept 8550-8749.  With G1 the four setters keep the code that
assignFontIds hands them: 325 + 2t / 326 + 2t for religion TGA t and 425 + 2t / 426 + 2t for corporation TGA t in
this install - the same texture cells as 8550 + 2t ... under the vanilla numbering.  Under the vanilla exe the
result is the hard-wired value, unchanged.  Precondition (true today, checked from the XML): TGA indices are 0..N-1
without gaps, so the position in the TGA-sorted list equals the TGA index.  Details: engine\\NOTES_REBUILT7.md.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from apply_patches7 import run, SRC, CHECK   # noqa: E402

NOTE = '''	// Horizons round 8 (2026-11), variant rebuilt7g: keep the code the exe's numbering gives (assignFontIds) instead
	// of the code of the vanilla exe (first symbol code 8483); see HorizonsDev\\engine\\NOTES_REBUILT7.md, G1.
'''

PATCHES = [
    ('G1: religion character = the code assignFontIds passes', 'CvInfos.cpp',
     '''void CvReligionInfo::setChar(int i)
{
	m_iChar = 8550 + m_iTGAIndex * 2;
}
''', '''void CvReligionInfo::setChar(int i)
{
''' + NOTE + '''	m_iChar = i;
}
'''),
    ('G1: holy-city character = the code assignFontIds passes', 'CvInfos.cpp',
     '''void CvReligionInfo::setHolyCityChar(int i)
{
	m_iHolyCityChar = 8551 + m_iTGAIndex * 2;
}
''', '''void CvReligionInfo::setHolyCityChar(int i)
{
''' + NOTE + '''	m_iHolyCityChar = i;
}
'''),
    ('G1: corporation character = the code assignFontIds passes', 'CvInfos.cpp',
     '''void CvCorporationInfo::setChar(int i)
{
	m_iChar = 8550 + (GC.getGAMEFONT_TGA_RELIGIONS() + m_iTGAIndex) * 2;
}
''', '''void CvCorporationInfo::setChar(int i)
{
''' + NOTE + '''	m_iChar = i;
}
'''),
    ('G1: headquarters character = the code assignFontIds passes', 'CvInfos.cpp',
     '''void CvCorporationInfo::setHeadquarterChar(int i)
{
	m_iHeadquarterChar = 8551 + (GC.getGAMEFONT_TGA_RELIGIONS() + m_iTGAIndex) * 2;
}
''', '''void CvCorporationInfo::setHeadquarterChar(int i)
{
''' + NOTE + '''	m_iHeadquarterChar = i;
}
'''),
]


def main():
    src = SRC
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    run(PATCHES, src, CHECK)


if __name__ == '__main__':
    main()
