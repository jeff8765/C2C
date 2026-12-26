# The language ladder (round 11, decision 1) - installed 2026-11-28

Every language civic is now a clear step up in gold and research from the one before it (`DECISIONS_R11.md`,
decision 1). Nine core civics changed in the core file, five pack civics through their generators; both are in the
installed game. Proof from the installed files: `python content\r11\research\language_ladder_check.py` (exit 0).

## Checker output (installed files, 2026-11-28)

```
rung civic                         src   technology                    col G/R/C/E         upkeep   happiness              maintenance
0    CIVIC_NONVERBAL               core  NONE                            - 0/0/0/0         NONE     -                      -
1    CIVIC_NATIVE_LANGUAGE         core  TECH_LANGUAGE                   1 6/6/1/0         NONE     -                      -
2    CIVIC_TRADE_LANGUAGE          core  TECH_TRADE                     25 13/13/3/0       LOW      -                      distance +5%, cities +5%
3    CIVIC_INTERPRETERS            core  TECH_WRITING                   29 19/19/4/1       LOW      -                      distance +5%, cities +7%
4    CIVIC_HZ_SACRED_LANGUAGE      pack  TECH_HZ_THE_CODEX              39 22/23/5/0       LOW      SR happy +1            -
5    CIVIC_HZ_VERNACULAR           pack  TECH_HZ_WOODBLOCK_PRINTING     52 24/26/5/0       LOW      happy +1               -
6    CIVIC_HZ_LANGUAGE_ACADEMIES   pack  TECH_HZ_ENCYCLOPEDISM          65 26/28/6/0       MEDIUM   -                      distance -10%
7    CIVIC_CODIFIED                core  TECH_COMPULSORY_EDUCATION      80 30/30/5/0       HIGH     -                      -
8    CIVIC_WORLD_LANGUAGE          core  TECH_GLOBALIZATION             92 37/37/7/-2      HIGH     -                      -
9    CIVIC_HZ_MULTILINGUALISM      pack  TECH_MINORITY_RIGHTS           98 41/41/8/0       MEDIUM   happy +2               cities +5%
10   CIVIC_HZ_PLAIN_LANGUAGE       pack  TECH_DIGITIZATION             112 45/45/0/0       MEDIUM   happy +1               cities -10%
11   CIVIC_UNIVERSAL_TRANSLATOR    core  TECH_UNIVERSAL_TRANSLATOR     133 50/50/10/-3     EXTREME  happy +1               -
12   CIVIC_TELEPATHIC              core  TECH_MIND_UPLOADING           141 60/60/15/-10    EXTREME  happy +2               -
13   CIVIC_XENOSEMIOTIC            core  TECH_ASTROANTHROPOLOGY        159 70/80/20/-5     EXTREME  happy +1               distance +5%

language ladder: OK - 14 rungs, gold and research rise strictly at every rung; every baseline civic gains at least +5/+5 over the previous one
```

G/R/C/E = the empire-wide `CommerceModifiers` in percent (gold, research, culture, espionage). The happiness and
maintenance columns list only the non-zero lines; they are unchanged except Language Academies (happiness -1 removed).
The capital modifiers of the core civics (e.g. Native Language +2/+2/+2 in the capital) are unchanged and not shown.

## Files changed

Core (by `HorizonsDev\tools\language_ladder.py`, new; apply / `--check` / `--undo`, refuses while the game runs):
* `Assets\XML\Civilizations\CIV4CivicInfos.xml` - 16 numbers (gold and research of the eight civics Native Language
  ... Xenosemiotic). Verified against the backup with a line diff and an independent `xml.etree` parse: well formed,
  183 civics before and after, exactly 16 changed lines, all `<iCommerce>` values; LF line ends and encoding kept.
* Backup: `Assets\XML\Civilizations\CIV4CivicInfos.xml.pre-language-ladder.bak` (the file as it was before; earlier
  `.bak` files beside it are older edits and were not touched).

Pack (batches TI and VB, round 7 and round 8; generators re-run, outputs then copied into `HorizonsDev\final` and
installed by `python tools\integrate.py install`):
* Installed: `Assets\Modules\Horizons\Horizons_TI_CIV4CivicInfos.xml`, `Horizons_VB_CIV4CivicInfos.xml`,
  `Assets\XML\GameText\Modules\Horizons\Horizons_TI_CIV4GameText.xml`, `Horizons_VB_CIV4GameText.xml` (the strategy
  texts of the five civics no longer state the old trade-off).
* Staging: `staging\TI\_work\gen_ti.py`, `verify_ti.py`, `selftest_ti.py`, `notes_body.md`, `staging\TI\notes_TI.md`
  and the regenerated outputs (`civics_TI.tsv`, `compare_TI.md`); the same set in `staging\VB` (`gen_vb.py`,
  `verify_vb.py`, `selftest_vb.py`, `notes_VB.md`, `civics_VB.tsv`, `compare_VB.md`). The verifiers got a
  `LANGUAGE_LADDER` table (exact CommerceModifiers of the five civics, POS_MAX warning lifted for their gold and
  research) and the selftests three new cases; details in the dated paragraphs at the end of `notes_TI.md` / `notes_VB.md`.
* Install record: `integrate.py check` exit 0 before (4,687 same) -> after refreshing final: 4 CHANGE, 0 stale ->
  `install` exit 0 ("installed 4 files ... 4 pack files refreshed", engine rebuilt14 unchanged) -> `check --deep` exit 0,
  4,687 of 4,687 same. Fingerprint of all 7,227 files under `Assets` before / after
  (`HorizonsDev\backups\r11_language_ladder\fingerprint_*.json`): 0 added, 0 removed, content changed in exactly the
  four files above; `Python\Contrib\HzAtlas.py` and `HzTapestry.py` got a new time stamp with identical bytes (the
  install re-applies the pack's core patches every time). Logs in the same folder.

## Undo

* Core: `python tools\language_ladder.py --undo` (from `HorizonsDev`; puts the 16 old values back with the same
  exact-value checks), or copy `CIV4CivicInfos.xml.pre-language-ladder.bak` over the file. Tested 2026-11-28: `--undo`
  gives the backup byte for byte, a new apply gives the applied file byte for byte.
* Pack: copy the four files of `HorizonsDev\backups\r11_language_ladder\final_before\` (same relative paths) into
  `HorizonsDev\final\Assets\`, then `python tools\integrate.py check` (expect 4 CHANGE), `python tools\integrate.py
  install`, `python tools\integrate.py check --deep`. The pre-change generators, checkers and notes are in
  `backups\r11_language_ladder\staging_before\` (copy back and re-run `gen_ti.py` / `gen_vb.py`).
* Note: the installer archived the four OLD pack files in `backups\r9_state` (it does that for every file replaced
  while round 10 is installed). A later `integrate.py remove GX GW GS GL GO GE GU GK` (taking round 10 out) would
  therefore put the pre-ladder TI / VB files back; re-install the four files afterwards if that ever happens.

## What a game in progress will show

The civic values live in the XML, but a player's empire-wide commerce modifiers are a running total that
`CvPlayer::processCivics` (CvPlayer.cpp 18145) adds to and subtracts from when a civic is adopted or dropped; a save
keeps the old total. The commerce modifiers are part of `CvCivicInfo::getCheckSum` (CvInfos.cpp 9120), so the asset
checksum the DLL computes after loading the XML (`CvInitCore::calculateAssetCheckSum`, from CvXMLLoadUtilitySet.cpp
1054) differs from the one stored in the save; on loading, `CvGame` calls `CvInitCore::checkVersions()` (CvGame.cpp
571, CvInitCore.cpp 2218), which opens the popup `BUTTONPOPUP_MODIFIER_RECALCULATION` for the human player: "Should
the modifiers be recalculated? Assets or DLL have changed since this savegame was created ...". **The player should
click Yes.** That sends `CvNetRecalculateModifiers` -> `CvGame::recalculateModifiers()` (CvGame.cpp 11297), which
rebuilds every team, player and city total from the current XML (`CvPlayer::recalculateModifiers`, CvPlayer.cpp
28548, re-applies each adopted civic with the new values). If the player clicks No, the old total stays until a
recalculation, and dropping the current language civic later would subtract its NEW value (for example Codified
+5 in the save, -30 on leaving it), leaving the empire 25 points short; the recalculation can be run at any time with
Ctrl+Shift+R (or Ctrl+Shift+T; CvEventReporter.cpp 65-73, the popup text names Ctrl-Shift-T). Nothing else is needed:
no civic Type was added or removed, so the save loads without migration, and the AI picks up the new values at once
(it reads the XML when it values civics). The popup can hold back later popups until it is answered (bench finding of
round 7).
