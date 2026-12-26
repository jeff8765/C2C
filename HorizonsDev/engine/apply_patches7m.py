# -*- coding: utf-8 -*-
"""M1 (round 8, 2026-11-15): a Mastery win is declared as VICTORY_SCORE.  PREPARED, NOT BUILT: it is in neither
rebuilt7 nor rebuilt7g (it arrived after the rebuilt7g link had finished; no extra link was to be started for it).
Apply it in the next engine build, after apply_patches7.py (and apply_patches7g.py if G1 is adopted).

    python apply_patches7m.py                 apply to engine\\c2c\\Sources
    python apply_patches7m.py --check         report
    python apply_patches7m.py --src=<dir>     apply to another copy of Sources (a build copy)

CvGame::testVictory() (CvGame.cpp 7485-7503) looks for the bTotalVictory entry (VICTORY_TOTAL, "Mastery").  When
Mastery is VALID it breaks out of the loop before `iVictoryTypeMastery = iI` is reached, so the variable keeps its
initial 0 and both the Mastery winner at the turn limit and a Mercy-rule winner of a Mastery game (7609-7637) are
declared with victory 0 = VICTORY_SCORE ("Score victory" text, no Mastery movie, Hall of Fame / replay / statistics
record a score victory).  Found by r8-res-endgame (ENGINE_FACTS_R8_ENDGAME.md 10c).  Fix: store the index first.
When Mastery is NOT valid nothing changes (the assignment ran there before and the loop goes on as before).  The index
is used nowhere else; no saved state changes until a game is won.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from apply_patches7 import run, SRC, CHECK   # noqa: E402

PATCHES = [
    ('M1: a Mastery win reports VICTORY_TOTAL, not victory 0 (VICTORY_SCORE)', 'CvGame.cpp',
     '''		if (GC.getVictoryInfo((VictoryTypes)iI).isTotalVictory())
		{
			if (isVictoryValid((VictoryTypes)iI))
			{
				// sorry, folks, no winners today by usual means, only Mastery Victory is achievable;)
				aaiWinners.clear();
				if (getMaxTurns() > 0 && getElapsedGameTurns() >= getMaxTurns())
				{
					bMastery = true;
				}
				break;
			}
			iVictoryTypeMastery = iI;
		}
''', '''		if (GC.getVictoryInfo((VictoryTypes)iI).isTotalVictory())
		{
			// Horizons round 8 (2026-11): store the index BEFORE the break below; it was stored only when Mastery was
			// off, so a Mastery (or Mercy-rule) winner was declared with victory 0 = VICTORY_SCORE.
			iVictoryTypeMastery = iI;
			if (isVictoryValid((VictoryTypes)iI))
			{
				// sorry, folks, no winners today by usual means, only Mastery Victory is achievable;)
				aaiWinners.clear();
				if (getMaxTurns() > 0 && getElapsedGameTurns() >= getMaxTurns())
				{
					bMastery = true;
				}
				break;
			}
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
