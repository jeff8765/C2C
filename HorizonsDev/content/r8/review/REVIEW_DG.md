ACCEPTED (2026-11-15 09:20) - reviewer r8-rev-destiny

Batch DG, the Garden (author r8-dg). No change was needed; the generator is unchanged (re-run once with the final
plan). `verify_dg.py --quick`: 0 PROBLEMS; `validate_r8.py`: ERRORS 0, WARNINGS 1 (the finale's `iConquestProb 0`,
deliberate, as the Dyson Swarm Coordinator; the event-only Gardeners' Covenant without technology is also intended);
`names_r8.py --batch DG`: 0 clashes.

## Hunt list (the player's 3,300-turn Mastery game)

* Victory carriers: `VictoryThresholds VICTORY_HZ_GARDEN 1` on exactly the five stations; no `VictoryPrereq`; no
  project threshold.
* Station 2 needs the Institute plus 4 Direct Air Capture Plants (round 7 TB), 3 Rewilderness (core, Gaia Ecology) and
  2 Biosphere Restoration Agencies (FutureBuildings, Planetary Terraforming), with `bForceNoPrereqScaling`: all three
  are ordinary Earth buildings, none limited per player, none obsolete or replaced, all on enabled technologies
  (checked in the live XML and the technology table) - buildable.
* Markers: `iCost -1`, no technology, `bNeverCapture`, `bNukeImmune`, every Sol category; Help texts match DA's rules
  (Green Mars: Institute + Planetary Terraforming = the technology of `BUILD_TERRAFORM_MARS` (P2K), a quarter of the
  Martian land plots rounded up, at least 12, inside the team's borders; Living Worlds: 3 of the 17 Terraformed World
  Wonders, all 17 named).
* Finale: World Wonder, 150,000, hurry 10000, movie, stations 1-4 without scaling, population above 40, `iConquestProb
  0`; golden age, +3 happiness +4 health everywhere, +5/+10/+15 percent - worth its price where the victory is off.
  Epilogue `iWeight -1`, unpaced, every choice grants The Gardeners' Covenant.
* AI: the Garden is human-led by decision (no Python greening); the Institute, Restoration and wonders have ordinary
  effects the AI values. `PrereqOrTerrain` entries use the correct two-level form.

## Findings

1. NOTE - The Mammoth Steppe Reserve is introduced as Pleistocene Park "at the scale of a continent"; the live core
   World Wonder `BUILDING_PLEISTOCENE_PARK` (round 7 re-homed it to De-Extinction) is that park. The pedia frames the
   Reserve as the next step, so it is "beside, not repeating"; if the author touches the batch again, a
   `GlobalBuildingExtraCommerces` bonus on the live Pleistocene Park (as DK did for the 10,000 Year Clock) would make
   the link visible in play. No action required.
2. NOTE - Quotations checked against the primary texts the author saved in `_work\src`: Green et al. 2017 (LPI
   abstract 8250, Fig. 2 caption), Zubrin and McKay 1993 (AIAA-93-2005), Clements 1916; E. O. Wilson, Half-Earth (2016)
   from two agreeing secondary sources - all genuine and correctly attributed. Spot-checked facts (Surtsey 1963 / 1965
   / 2008, Mount St Helens 18 May 1980, Treub 1886, Haynes 1990, McKay-Toon-Kasting 1991): no error found.
3. NOTE - Project movie defines `ART_DEF_MOVIE_HZ_DG_*` with splash rows `hz_proj_dg_*` follow `art\build_art.py`;
   the R8-A1 errors seen during the review came from the validator being changed at that moment and are gone.
