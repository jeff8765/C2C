# Patch of `Assets\Python\Screens\CvVictoryScreen.py` - the destinies in a Mastery game (batch DA)

For the tools engineer (install checklist item 15). Apply with a backup (`.pre-horizons.bak`), as round 7's screen
patches were applied. Not to be applied while the game runs.

**Why.** With the Mastery victory valid (the player's own game), `showVictoryConditionScreen` draws only the Mastery
table and returns before the per-victory list (lines 312-547 of the live file), so a destiny is never shown there,
and a fulfilled destiny cannot end a Mastery game (ENGINE_FACTS_R8_ENDGAME section 10). The block below adds a
"Destinies" part to the Mastery table: each destiny (the four of round 8 and the Dyson Swarm) with "Fulfilled" or
"n of m stations" for the active player's team and for the best rival the screen already shows, then one row per
station ("Reached" or empty). The rows come from `HzCrescendo.destinyRows(team, rival team)`, which returns [] on any
failure; the block itself is wrapped so that any exception leaves the screen as it was. Text keys: batch DA's
`TXT_KEY_HZ_CRESCENDO_DESTINIES / _FULFILLED / _STATIONS / _REACHED`. Fulfilled = `CyTeam.getVictoryCountdown(v)
>= 0` (kept by the engine in a Mastery game). In a game without Mastery this code is never reached.

**Where.** Insert the block BEFORE the anchor line below, which occurs exactly once in the live file (line 522 on
2026-11-14), inside the Mastery branch: five tabs of indentation, the same as the block. Pure insertion; revert =
remove the fenced lines.

```anchor
					# Score Totals
```

```insert-before
					# horizons-crescendo begin - the destinies in a Mastery game (Contrib\HzCrescendo.py)
					try:
						import HzCrescendo
						iHzRival = -1
						if iBestTeam != -1 and bMetHuman:
							iHzRival = iBestTeam
						lHzRows = HzCrescendo.destinyRows(iTeamAct, iHzRival)
						if lHzRows:
							iRow = screen.appendTableRow(szTable)
							screen.setTableText(szTable, 0, iRow, ufont3b + TRNSLTR.getText("TXT_KEY_HZ_CRESCENDO_DESTINIES", ()), "", eWidGen, 1, 2, 1<<0)
							for iHzLevel, szHzName, szHzOwn, szHzRival in lHzRows:
								szHzFont = ufont2
								if iHzLevel == 0:
									szHzFont = ufont2b
								iRow = screen.appendTableRow(szTable)
								screen.setTableText(szTable, 0, iRow, szHzFont + szHzName, "", eWidGen, 1, 2, 1<<iHzLevel)
								screen.setTableText(szTable, 1, iRow, szHzFont + szHzOwn, "", eWidGen, 1, 2, 1<<0)
								if szHzRival:
									screen.setTableText(szTable, 3, iRow, szHzFont + szHzRival, "", eWidGen, 1, 2, 1<<0)
							screen.appendTableRow(szTable)
					except:
						pass
					# horizons-crescendo end
```

Names used from the surrounding method (all defined before the Mastery branch, live file lines 128-157 and
309-323): `screen`, `szTable`, `iRow`, `iTeamAct`, `iBestTeam`, `bMetHuman`, `ufont3b`, `ufont2b`, `ufont2`,
`eWidGen`, `TRNSLTR`. The new local names all start with `Hz` so nothing of the method is overwritten (except
`iRow`, which the following "Score Totals" code assigns afresh). Column 0 alignment: `1<<0` for a destiny, `1<<1`
for its stations (as the screen's own sub-rows, e.g. the religions, lines 424 and 515). Tested offline
(`_work\py_check\test_da.py`, section 17): the block is taken from this file, compiled in python24.dll and run with
a fake screen - rows as expected, and nothing at all when HzCrescendo cannot be imported.
