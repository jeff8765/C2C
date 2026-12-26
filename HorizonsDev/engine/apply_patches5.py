# -*- coding: utf-8 -*-
"""Round 5 of the Horizons engine patches for engine\\c2c\\Sources (v44.BETA.8419): two 32-bit overflows that the
"Orbitals" content round (2026-11-12) makes reachable.  Apply after rounds 1-4.  Not performance work.

    python apply_patches5.py            apply
    python apply_patches5.py --check    report

1. "Real population" of a very large city.  CvCity::getRealPopulation() returns a 64-bit number (200 million at
   size 103, ten million more for every further citizen), but
     - CyCity::getRealPopulation() handed it to Python as a 32-bit int: measured in the game 2026-11-12, a city of
       300 shows -2,104,967,296 (Domestic Advisor and Revolution Watch columns), and
     - the city-name hover text passed the 64-bit value to a formatter that reads 32 bits.
   Orbital megacities of this round reach 340 to 450 citizens.  Now Python gets the full number (as CyPlayer already
   does) and the hover text prints it in full.  Display only: no game state is touched.

2. CvTeam::changeResearchProgressPercent multiplied the tech cost by the percentage in 32 bits.  With the 6,000,000
   capstone tech (180 million beakers at Normal speed, 1.8 billion at Eternity) an event that grants "35 percent of a
   tech" wrapped round and could take research away (the core event EVENT_LABORATORY_1 does exactly that).  The
   product is now formed in 64 bits; the result is identical wherever the old product fitted.

3. Building help text: the line for YieldPerPopChanges ("+3 production (Per Population)") began with a stray ", "
   when it stood on a line of its own.  Text only.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = [
    ('real population to Python in 64 bits (declaration)', 'CyCity.h',
     '''	int getRealPopulation() const;
''', '''	int64_t getRealPopulation() const; // Horizons round 5: was int, wrapped negative from about 300 citizens
'''),
    ('real population to Python in 64 bits (definition)', 'CyCity.cpp',
     '''int CyCity::getRealPopulation() const
{
	return m_pCity->getRealPopulation();
}
''', '''// Horizons round 5 (2026-11): the value is 64-bit in CvCity and passes two billion at about 300 citizens.
int64_t CyCity::getRealPopulation() const
{
	return m_pCity->getRealPopulation();
}
'''),
    ('city-name hover: real population printed in full', 'CvDLLWidgetData.cpp',
     '''		szBuffer.append(gDLL->getText("TXT_KEY_CITY_POPULATION", pHeadSelectedCity->getRealPopulation()));
''', '''		{
			// Horizons round 5 (2026-11): the number is 64-bit and passes two billion at about 300 citizens, but the
			// text formatter reads 32-bit arguments.  Below that nothing changes; above it the localized line is built
			// with 0 and the full number is put in the place of that 0 (the number ends the line in every language).
			const int64_t iRealPopulation = pHeadSelectedCity->getRealPopulation();
			if (iRealPopulation <= MAX_INT)
			{
				szBuffer.append(gDLL->getText("TXT_KEY_CITY_POPULATION", (int)iRealPopulation));
			}
			else
			{
				CvWString szLine = gDLL->getText("TXT_KEY_CITY_POPULATION", 0);
				if (!szLine.empty() && szLine[szLine.length() - 1] == L'0')
				{
					szLine.erase(szLine.length() - 1);
				}
				CvWString szNumber;
				szNumber.Format(L"%I64d", iRealPopulation);
				szBuffer.append(szLine);
				szBuffer.append(szNumber);
			}
		}
'''),
    ('tech percent of an expensive tech: 64-bit product', 'CvTeam.cpp',
     '''		if (iPercent > 0)
		{
			iBeakers = std::min(getResearchLeft(eIndex), (getResearchCost(eIndex) * iPercent) / 100);
		}
		else
		{
			iBeakers = std::max(getResearchLeft(eIndex) - getResearchCost(eIndex), (getResearchCost(eIndex) * iPercent) / 100);
		}
''', '''		// Horizons round 5 (2026-11): cost x percent in 64 bits.  The 32-bit product wrapped for the 6,000,000
		// capstone tech (180 million beakers at Normal speed) and an event could then take research away.
		const int iShare = (int)(((int64_t)getResearchCost(eIndex) * iPercent) / 100);
		if (iPercent > 0)
		{
			iBeakers = std::min(getResearchLeft(eIndex), iShare);
		}
		else
		{
			iBeakers = std::max(getResearchLeft(eIndex) - getResearchCost(eIndex), iShare);
		}
'''),
    ('per-citizen yield line in the building help: no leading comma', 'CvGameTextMgr.cpp',
     '''		setYieldPerPopChangeHelp(szBuffer, L", ", L"", L"", aiYields, false, true);
''', '''		// Horizons round 5 (2026-11): on a line of its own this text must not begin with the ", " separator
		// (no building used YieldPerPopChanges before the Orbitals round, so the stray comma was never seen).
		setYieldPerPopChangeHelp(szBuffer, L"", L"", L"", aiYields, false, true);
'''),
]


def main():
    bad = 0
    texts = {}
    for name, path, before, after in PATCHES:
        full = os.path.join(SRC, path)
        if path not in texts:
            raw = io.open(full, encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        b = before.replace('\n', nl)
        a = after.replace('\n', nl)
        if a in t:
            print('applied already : %s (%s)' % (name, path))
            continue
        n = t.count(b)
        if n != 1:
            print('!!! NOT APPLICABLE: %s (%s): before-text found %d times' % (name, path, n))
            bad += 1
            continue
        if CHECK:
            print('applicable      : %s (%s)' % (name, path))
        else:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
            print('applied         : %s (%s)' % (name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not CHECK:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(SRC, path), 'w', encoding='latin-1', newline='').write(t)


if __name__ == '__main__':
    main()
