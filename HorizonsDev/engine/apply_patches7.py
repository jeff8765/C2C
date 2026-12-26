# -*- coding: utf-8 -*-
"""Round 7 of the Horizons engine patches for engine\\c2c\\Sources (v44.BETA.8419): two correctness fixes for round 8
"Crescendo" (2026-11-14).  Apply after rounds 1-6 (apply_perf_patches.py ... apply_perf_patches4.py,
apply_patches5.py, apply_patches6.py).  Not performance work.  Built as variant rebuilt7.
The font-character change G1 is a separate script, apply_patches7g.py (variant rebuilt7g = rebuilt7 + G1).

    python apply_patches7.py            apply
    python apply_patches7.py --check    report

E1. Victories added to the XML after a save was made.  CvInitCore saves the per-game victory switches as a plain
    count + bool array (no Type names, not remapped).  On load, every index at or above the saved count read as
    "victory off" (CvInitCore::getVictory returns false out of bounds), so a victory appended to the XML after the save
    was made - VICTORY_DYSON_SWARM (July 2026) in the player's 2024 save, the four victories of round 8 - could never be
    won in that save.  Now CvInitCore::read extends the array to GC.getNumVictoryInfos() and switches the new entries
    ON, which is what a new game does (refreshVictories).  A save with as many or more victories than the XML is read
    exactly as before.  The save format does not change (the writer writes count + array as before, now with the
    longer count).  Reasoning with every reader of the count: engine\\NOTES_REBUILT7.md.

F1. Food eaten by a very large city.  CvCity::getFoodConsumedByPopulation multiplied two ints, 100 P x (360 + 20 P)
    with the live defines (FOOD_CONSUMPTION_PER_POPULATION 4, ..._PERCENT 20); the product passes 2^31 at 1,028
    citizens and the city then "ate" a negative amount and fed itself.  The product is now formed in 64 bits and the
    result clamped to MAX_INT (reached only beyond about 103,000 citizens).  Identical results wherever the 32-bit
    product fitted (both factors are non-negative; integer division truncates the same way in 32 and 64 bits).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = [
    ('E1: victories appended to the XML after a save was made are switched on when the save is read', 'CvInitCore.cpp',
     '''	SAFE_DELETE_ARRAY(m_abVictories);
	WRAPPER_READ(wrapper, "CvInitCore", &m_iNumVictories);
	if (m_iNumVictories > 0)
	{
		m_abVictories = new bool[m_iNumVictories];
		WRAPPER_READ_ARRAY(wrapper, "CvInitCore", m_iNumVictories, m_abVictories);
	}
''', '''	SAFE_DELETE_ARRAY(m_abVictories);
	WRAPPER_READ(wrapper, "CvInitCore", &m_iNumVictories);
	if (m_iNumVictories > 0)
	{
		m_abVictories = new bool[m_iNumVictories];
		WRAPPER_READ_ARRAY(wrapper, "CvInitCore", m_iNumVictories, m_abVictories);
	}
	// Horizons round 8 (2026-11): the switches are saved as a plain count + array.  A victory appended to the XML after
	// the save was made lies beyond the saved count, and getVictory() reads that as "off", so it could never be won in
	// that save.  Extend the array to the victories of the XML and switch the new ones ON, as a new game does
	// (refreshVictories).  A save with as many or more victories than the XML is read exactly as before.
	if (m_iNumVictories < GC.getNumVictoryInfos())
	{
		bool* abVictories = new bool[GC.getNumVictoryInfos()];
		for (int iI = 0; iI < GC.getNumVictoryInfos(); ++iI)
		{
			abVictories[iI] = (iI < m_iNumVictories) ? m_abVictories[iI] : true;
		}
		SAFE_DELETE_ARRAY(m_abVictories);
		m_abVictories = abVictories;
		m_iNumVictories = GC.getNumVictoryInfos();
	}
'''),
    ('F1: food eaten by the population in 64 bits (overflowed from 1,028 citizens)', 'CvCity.cpp',
     '''int CvCity::getFoodConsumedByPopulation(const int iExtra) const
{
	return getPopulationPlusProgress100(iExtra) * getFoodConsumedPerPopulation100() / 10000;
}
''', '''int CvCity::getFoodConsumedByPopulation(const int iExtra) const
{
	// Horizons round 8 (2026-11): the product in 64 bits.  In 32 bits, 100 P x (360 + 20 P) passed 2^31 at 1,028
	// citizens and such a city "ate" a negative amount.  Identical results wherever the 32-bit product fitted.
	const int64_t iEaten = static_cast<int64_t>(getPopulationPlusProgress100(iExtra)) * getFoodConsumedPerPopulation100() / 10000;
	return iEaten > MAX_INT ? MAX_INT : static_cast<int>(iEaten);
}
'''),
]


def run(patches, src=SRC, check=CHECK):
    bad = 0
    texts = {}
    for name, path, before, after in patches:
        full = os.path.join(src, path)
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
        if check:
            print('applicable      : %s (%s)' % (name, path))
        else:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
            print('applied         : %s (%s)' % (name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not check:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(t)


def main():
    src = SRC
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    run(PATCHES, src)


if __name__ == '__main__':
    main()
