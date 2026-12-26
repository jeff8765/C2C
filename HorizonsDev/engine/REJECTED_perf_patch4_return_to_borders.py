# -*- coding: utf-8 -*-
"""REJECTED 2026-11-11 - DO NOT APPLY.  Kept as a record.

Measured on the 318-unit border-patrol scenario (bench\\patrol.py): 30.3 s -> 24 s only, and the units end the turn on
different plots (unit digest 3fc4ad1f -> 12b75a8e).  The choice of the destination is the same by arithmetic, but
skipping the later path searches changes the state of the path generator, and its results depend on the searches
made before (reuse of the search tree, optimisation limits).  So "fewer path searches" is never result-neutral here.

Original description: Round 4 of the Horizons performance patches for the engine source in engine\\c2c\\Sources (v44.BETA.8419):
units on border-patrol (or city-defence) automation that stand outside their owner's borders.  Apply after rounds 1-3.

    python apply_perf_patches4.py            apply
    python apply_perf_patches4.py --check    report

Profile (bench\\out\\bp250\\profile.txt): CvUnitAI::AI_returnToBorders is 94 % of the border-patrol time.  A unit more
than two plots outside its owner's borders runs a full path search to EVERY plot its owner has in that area (5,313
plots in the measured game) and keeps the one it reaches in the fewest turns.  The value of a candidate is
1000 / (turns + 1), and a later candidate only replaces the best one if its value is strictly greater.  A plot the
unit can reach in the current turn has turns = 0 and value 1000, which nothing can exceed - so once such a plot has
been accepted, the remaining path searches cannot change the result and are skipped.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = [('return to borders: stop at an unbeatable candidate', 'CvUnitAI.cpp', '''				if (endTurnPlot == plotX || !exposedToDanger(endTurnPlot, 65))
				{
					iBestValue = iValue;
					pBestPlot = endTurnPlot;
				}
			}
		}
	}
	if (pBestPlot)
	{
		if (!isWaitingOnUnitAIAny())
		{
			FAssert(!atPlot(pBestPlot));
			return getGroup()->pushMissionInternal(MISSION_MOVE_TO, pBestPlot->getX(), pBestPlot->getY());
		}
		return getGroup()->pushMissionInternal(MISSION_SKIP);
	}
	return false;
}
''', '''				if (endTurnPlot == plotX || !exposedToDanger(endTurnPlot, 65))
				{
					iBestValue = iValue;
					pBestPlot = endTurnPlot;

					// Horizons performance patch, round 4 (2026-11): iValue is 1000 / (path turns + 1) with path
					// turns >= 0, so 1000 (a plot reached in the current turn) is the largest value there is, and
					// a later plot only replaces this one if its value is strictly greater.  Nothing can, so the
					// path searches to all the remaining plots (thousands, for a big empire) are skipped.
					if (iBestValue >= 1000)
					{
						break;
					}
				}
			}
		}
	}
	if (pBestPlot)
	{
		if (!isWaitingOnUnitAIAny())
		{
			FAssert(!atPlot(pBestPlot));
			return getGroup()->pushMissionInternal(MISSION_MOVE_TO, pBestPlot->getX(), pBestPlot->getY());
		}
		return getGroup()->pushMissionInternal(MISSION_SKIP);
	}
	return false;
}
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
