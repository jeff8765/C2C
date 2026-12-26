# -*- coding: utf-8 -*-
"""Round 4 of the Horizons performance patches for the engine source in engine\\c2c\\Sources (v44.BETA.8419):
units on border-patrol or city-defence automation that stand outside their owner's borders.  Apply after rounds 1-3.

    python apply_perf_patches4.py            apply
    python apply_perf_patches4.py --check    report

UNLIKE ROUNDS 1-3 THIS ONE CHANGES BEHAVIOUR (slightly), with the player's consent of 2026-11-11: "It's fine if the
behavior isn't identical as long as the general spirit is the same".

Before: CvUnitAI::AI_returnToBorders, for a unit more than two plots outside its owner's borders, ran a path search to
EVERY plot the owner has in that area (5,313 in the measured game, about a second per unit per turn) and went to the
one reached in the fewest turns.
After: the owner's plots are sorted by distance from the unit (nearest first; ties by plot number, so the order no
longer depends on memory addresses) and path searches are made in that order until six of them have succeeded and
one has been accepted, at most 60 in all.  Among those the same rule as before picks the destination (fewest turns,
end-of-turn plot not exposed to danger).  So the unit still heads home by a short, safe route - it may pick another
nearby plot than the old code, and in a pocket where none of the 60 nearest plots is acceptable it now carries on
with its other patrol duties this turn instead of trekking to a far one.

The routine is only called from AI_borderPatrol and AI_cityDefense, which only run for units a human player has put
on those automations, so AI players and non-automated units are not affected (verify_dll.py still passes in full).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = [('return to borders: nearest plots first, bounded', 'CvUnitAI.cpp', '''	CvReachablePlotSet plotSet(getGroup(), 0, MAX_INT);

	for (CvReachablePlotSet::const_iterator itr = plotSet.begin(); itr != plotSet.end(); ++itr)
	{
		const CvPlot* plotX = itr.plot();
		if (plotX->area() == area()
		&& plotX->getOwner() == getOwner()
		&& !plotX->isVisibleEnemyUnit(this)
		&& generatePath(plotX, 0, true, &iPathTurns))
		{
			const int iValue = 1000 / (iPathTurns + 1);

			if (iValue > iBestValue)
			{
				const CvPlot* endTurnPlot = getPathEndTurnPlot();

				if (endTurnPlot == plotX || !exposedToDanger(endTurnPlot, 65))
				{
					iBestValue = iValue;
					pBestPlot = endTurnPlot;
				}
			}
		}
	}
	if (pBestPlot)
''', '''	CvReachablePlotSet plotSet(getGroup(), 0, MAX_INT);

	// Horizons performance patch, round 4 (2026-11) - changes behaviour slightly, see engine\\apply_perf_patches4.py.
	// The old loop ran a path search to every plot of ours in this area (thousands for a big empire, about a second
	// per unit per turn).  Now: our plots nearest first (ties by plot number, so the order is the same on every
	// machine), path searches in that order until six have succeeded and one destination has been accepted, at
	// most sixty in all; among those the old rule decides (fewest turns, end-of-turn plot not exposed to danger).
	std::vector< std::pair<int, int> > candidates; // (step distance from here, plot number)

	for (CvReachablePlotSet::const_iterator itr = plotSet.begin(); itr != plotSet.end(); ++itr)
	{
		const CvPlot* plotX = itr.plot();
		if (plotX->area() == area()
		&& plotX->getOwner() == getOwner()
		&& !plotX->isVisibleEnemyUnit(this))
		{
			candidates.push_back(std::make_pair(
				stepDistance(getX(), getY(), plotX->getX(), plotX->getY()),
				GC.getMap().plotNum(plotX->getX(), plotX->getY())));
		}
	}
	std::sort(candidates.begin(), candidates.end());

	const int iMaxPathsFound = 6;
	const int iMaxPathsTried = 60;
	int iPathsFound = 0;

	for (int iI = 0; iI < (int)candidates.size() && iI < iMaxPathsTried; iI++)
	{
		if (iPathsFound >= iMaxPathsFound && pBestPlot != NULL)
		{
			break;
		}
		const CvPlot* plotX = GC.getMap().plotByIndex(candidates[iI].second);

		if (plotX != NULL && generatePath(plotX, 0, true, &iPathTurns))
		{
			iPathsFound++;
			const int iValue = 1000 / (iPathTurns + 1);

			if (iValue > iBestValue)
			{
				const CvPlot* endTurnPlot = getPathEndTurnPlot();

				if (endTurnPlot == plotX || !exposedToDanger(endTurnPlot, 65))
				{
					iBestValue = iValue;
					pBestPlot = endTurnPlot;
				}
			}
		}
	}
	if (pBestPlot)
''')]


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
                print('wrote %s' % path)


if __name__ == '__main__':
    main()
