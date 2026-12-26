# r10-wr-text - hand-back (batches GE texts, GU, GK), 2026-11-17

STATUS: DONE ~00:30 - GE, GU, GK staged and generated, validators clean, core patch proved on a copy, TEXT_AUDIT.md
written. Nothing installed; the game and the bench were not touched (a bench test was running meanwhile).

## 1. Facts the work rests on (file and line)
- Keys the DLL asks for: `R10\engine\apply_patches8core1/core2/ai/gfx.py` (core2 as of 22:55 = rc2; ai and gfx ask for
  none): 23 keys. 9 are LIVE keys of the game (pillage / event / espionage / bombard / upgrade turns / "will destroy");
  14 are new (12 `TXT_KEY_STRATA_*` + the option's two, named by `engine\core1\xml\CIV4GameOptionInfos.xml.diff`); plus
  the 16 `TXT_KEY_LANDUSE_*`, built as "TXT_KEY_" + the mark name (core2 T8; names: core1 `s_aszLandUseMarkNames`).
- The red "will destroy" line is the live `TXT_KEY_ACTION_WILL_DESTROY_IMP` (core2 T12, also for every complementary a
  main build destroys), already `[COLOR_WARNING_TEXT]Will destroy the %s1_ImpName[COLOR_REVERT]`
  (`Assets\XML\GameText\Global_CIV4GameText.xml`). The pillage help (live `TXT_KEY_ACTION_DESTROY_IMP`) already names
  the real target (core2 T9). So the plan's `STRATA_ACTION_DESTROYS` and `STRATA_PILLAGE_TARGET` are not needed.
- Text loading: `HZ\engine\c2c\Sources\CvXMLLoadUtilitySet.cpp` 682-694 (`xml\GameText\*.xml`, then
  `modules\*_CIV4GameText*.xml`; `addText` is in the exe). The mod defines **no text tag twice** anywhere (0 duplicates
  over every GameText file, `text_overlap.py` here), so which of two definitions wins is unproven: I override no core key
  by a second definition. The one core text that must change gets a core patch script instead (section 2, GU).
- Refusal codes: core2 `placementCheck` 162-240 (2 downgrade, 3 no room, 4 land use; with bTestVisible 3 and 4 are not
  tested); waiting upgrades: `canUpgradeImprovementInLayer` 257-308, `doComplementaryUpgrade` 594 ff. (returns with no
  choice, the upgradable flag stays set).
- Option names: "Automated Workers Leave Old Improvements" (`PLAYEROPTION_SAFE_AUTOMATION`,
  `Assets\XML\GameInfo\CIV4PlayerOptionInfos.xml` 76-81), "Automated Workers Leave Forests". The game's name of the
  turbine is "Modern Windmill"; Watermill = Waterwheels (Classical), Windmill = Windmills (Medieval).

## 2. What is made
| batch | file | content |
|---|---|---|
| GE | `HZ\staging\GE\XML\GameText\Modules\Horizons\Horizons_GE_CIV4GameText.xml` | 30 texts: the option's name and help, 12 STRATA lines, 16 mark names. Replaces BOTH engine drafts (`engine\core1\xml\Horizons_GE_...`, `engine\core2\xml\Horizons_GL_...`), so `Horizons_GL_...` is free for the land batch |
| GU | `HZ\staging\GU\XML\GameText\Modules\Horizons\Horizons_GU_CIV4GameText.xml` | `TXT_KEY_IMPROVEMENT_HZ_SOLAR_PANELS_PEDIA` (live text + what solar refuses and the ladder) |
| GU | `HZ\staging\GU\_work\apply_core_patch_gu.py` | core patch (check / apply / revert `--root`, form of GX's): the English line of `TXT_KEY_PLAYER_OPTION_WORKERS_LEAVE_OLD_IMPS_HELP` in `Global_CIV4GameText.xml` (decision 11 Q3), fenced; other languages untouched |
| GK | `HZ\staging\GK\Modules\Horizons\Horizons_GK_CIV4NewConceptInfos.xml`, `..._GK_CIV4Hints.xml`, `XML\GameText\...\Horizons_GK_CIV4GameText.xml`, `notes_GK.md` | 7 Concepts pages "Strata 1-7" + 7 hints (21 texts) |
| all | `HZ\staging\GU\_work\r10_texts.py` | THE table of every word above; `r10_textlib.py` = escaping and the writer |
| audit | `R10\stage4\r10-wr-text\TEXT_AUDIT.md` (by `make_text_audit.py`) | 114 rows: every string of the round (mine and the four content batches') with where it shows and how to make it show; section 6 = wording that contradicts the concept page |

Pages: 1 "Sharing a tile" (hand-written: main / complementary, families, land use with the solar rule in the user's
terms, what a build keeps / replaces / will destroy / why refused, waiting upgrades, pillage order, workers /
automation / AI, the mills from the Classical and Medieval eras, old saves, index); 2-4 "Who shares with whom"
(generated: per mark who counts as it and who refuses it, from the merged staged XML; the 45 complementary Types; the
13 that share with anything); 5 energy, 6 field / road / border, 7 water and space (generated: each new or retuned
Type with technology, era, yields built / at best from `CONTENT_R10.tsv` CHECKED against the staged XML, land use,
refusals, the rule paragraph of its own Civilopedia text; a closing line for the live Types that become complementary).
The generator stops on an unknown Type, a mark outside the 16, a staged number that differs from the table, or a
complementary Type that is on no page.

**Regenerate** (from `HZ`; all read-only towards the game):

    python -I staging\GE\_work\gen_ge.py        (--check = check only)
    python -I staging\GU\_work\gen_gu.py        (also runs the core patch's check)
    python -I staging\GK\_work\gen_gk.py        (re-run after GX GS GL GW GO or CONTENT_R10.tsv change)
    python -I content\r10\stage4\r10-wr-text\make_text_audit.py

## 3. Validators (2026-11-17 ~00:20)
- `python -I staging\GE\_work\gen_ge.py`: "23 keys asked by the engine patches (9 of them live keys of the game, 14
  written here); 30 texts here (14 DLL lines, 16 mark names)", no PROBLEM (checks: every asked key has a text here or
  live; none of mine is live; none unasked; each key's `%s` arguments = what its call site passes).
- `python tools\validate_r8.py staging\GK`: ERRORS 0, WARNINGS 0. `staging\GE`: ERRORS 0, WARNINGS 30 (all "text key is
  not referenced by any staged info file" - the DLL asks for them in code). `staging\GU`: ERRORS 0, WARNINGS 1 (the Solar
  Panels pedia key, until GS points at it).
- `python -I content\r10\stage4\r10-wr-xs\validate_r10.py` (GX GS GL GW GO): ERRORS 0, WARNINGS 7 (C2 same-home pairs,
  not mine).
- Core patch on a scratch copy of the live file: apply (backup), apply again ("already applied"), check ("applied"),
  revert = **byte-identical** to the live file, backup removed.

## 4. Where I left the plan, and why
1. Hover word: `TXT_KEY_STRATA_PLOT_COMPLEMENTARY` = "%s1_ImpName (complementary)", not "(beside)": true also on a
   tile with no main improvement, and the same word as the Civilopedia line. ENGINE_RC1 test C8 looks for "(beside)":
   it should look for "(complementary)".
2. Player word for the primary layer: "main improvement" everywhere (the DLL's "primary" never reaches the screen).
3. Not written, because the DLL asks for none of them (plan section 9 "missing"): `STRATA_ACTION_DESTROYS` (the live
   red line serves), `STRATA_PILLAGE_TARGET` (the live pillage line names the target), `STRATA_MSG_DESTROYED`,
   `STRATA_RECOMMEND_ADD`, `WB_STRATA_LAYER_1/2` (WorldBuilder port not done), `STRATA_UPGRADE_WAITS_COMPLEMENTARY`
   (see 5.1: the one key serves both cases).
4. Solar Panels' changed pedia is a NEW key, not a change of the live core key (no override, section 1).
5. 7 pages, not 6: "who shares with whom" needs three pages under the pack's 8,000-character page limit (`gen_bk.py`
   PAGE_LIMIT); the plan's "sea" and "space" pages are one page (6 Types).
6. 7 hints (the plan's 6, reworded, + the pointer to the pages as BK has).

## 5. For others (patch notes; I edited nothing of theirs)
1. **Engine (r10-eng-core1), the waiting COMPLEMENTARY upgrade has no line.** core2 T2's complementary loop
   (`apply_patches8core2.py` ~2080-2095) prints "(Upgrade: n Turns)" while `isLayerUpgradable` is set and progress is
   below the time - but `doComplementaryUpgrade` returns early when no edge target passes
   `canUpgradeImprovementInLayer`, so on Hedgerows under a Windmill the countdown shows and never moves. Wanted: in that
   loop, when the layer's edge targets all fail `canUpgradeImprovementInLayer(iHzLayer, ...)` and one of them has a
   land-use conflict with another layer, print `TXT_KEY_STRATA_UPGRADE_WAITS` (%s1 = the target, %s2 = the layer in the
   way, i.e. the same arguments as the primary case) instead of the turns. No new key needed; the GE wording fits both.
2. Optional, engine: `TXT_KEY_STRATA_ACTION_LAND_USE` names only the improvement in the way; a second argument with
   the conflicting mark names ("... the Farm (cropland)") would answer "which land use". The wording would then be
   "Cannot be built: it cannot share the tile with the %s1_ImpName (%s2)". Not needed for the round.
3. **Bench (ENGINE_RC1.md Phase B / C)**: copy `staging\GE\...\Horizons_GE_CIV4GameText.xml` instead of the two engine
   drafts. Never install core2's draft `Horizons_GL_CIV4GameText.xml` together with batch GL (same file name).
4. **r10-wr-xs, `gen_gs.py`**: the full entry of `IMPROVEMENT_SOLAR_PANELS` should name
   `<Civilopedia>TXT_KEY_IMPROVEMENT_HZ_SOLAR_PANELS_PEDIA</Civilopedia>`; optional rule paragraphs for the two parks and
   the Airborne Wind Station (TEXT_AUDIT section 6 item 5 has a proposal).
5. **r10-wr-lwo, `lwo_texts.py`**: the Offshore Wind Farm's "the first improvement that gives a water tile real
   production" is false (Tidal Harness, Tide Mill) - TEXT_AUDIT section 6 items 1-3.
6. **Tools** (`integrate.py`, `art\build_art.py`): `GE GU GK` in the round-10 slice. `integrate.core_scripts()` finds
   `staging\GU\_work\apply_core_patch_gu.py` by itself (GX's hand-back: any staged `_work\apply_core_patch_*.py` taking
   `--root`); its `check` must pass before an install (it refuses if the live English line is not the expected one).
   `assemble.py` should run `staging\GK\_work\gen_gk.py` when a round-10 batch is staged, as it runs `gen_bk.py` for
   round 9. GE and GU texts need the option entry (core1) installed with them.

## 6. What a game test must look at
TEXT_AUDIT.md sections 1-4 list each string with how to make it show. The ones that can go wrong in the game:
the option name and help on the set-up screen; the "(complementary)" hover lines and the red refusal lines in build
help (whether refusal 2 is ever visible as a button, see the audit); the land-use comma lists on Solar Panels, Centre
Pivot and Rectenna pages; Concepts > "Strata 1" to "Strata 7" (links work, pages not cut off, the red quoted line
shows red); the patched "leave old improvements" hover on the Options screen; the hints. Not seen in any game yet.

## 7. What I could not do
- No game, no picture (the rules). The words "(complementary)", the refusal lines and the pages are judged on paper.
- Whether the build button of refusal 2 (downgrade) is ever shown depends on `canBuild` with bTestVisible, not read to
  the end.
- Strata 5-7 show yields from the table; route, irrigation and resource bonuses are only named ("more on a route").

## 8. Addendum 2026-11-17: "Wind Turbine" (coordinator's ruling)
- `IMPROVEMENT_MODERN_WINDMILL` is the "Wind Turbine" in the whole round. Live English lines that named it (grep of every
  GameText file): `TXT_KEY_IMPROVEMENT_MODERNWINDMILL` "Modern Windmill" (`Improvements_CIV4GameText.xml` 1443) and
  `TXT_KEY_BUILD_MODERN_WINDMILL` "Build [LINK=...]Modern Windmill[\LINK]" (`Build_CIV4GameText.xml` 652). Its pedia is
  the Windmill's shared `TXT_KEY_IMPROVEMENT_WINDMILL_PEDIA` (`CIV4ImprovementInfos.xml` 8595), which does not name it;
  the Windmills tech pedia's "modern windmills take the form of wind turbines" is general prose and stays.
- `apply_core_patch_gu.py` now applies the table `r10_texts.CORE_EDITS` (3 English lines in 3 files: the
  leave-old help + the two names); other languages untouched. Proof on scratch copies of the three live files: apply
  (3 backups), apply again (3 x "already applied"), check (all "applied"), the patched files parse, revert = all three
  BYTE-IDENTICAL, backups removed.
- Texts: GE option help, GU Solar Panels pedia, GK pages and hints and the audit say "wind turbine" / "Wind Turbine";
  the mark `LANDUSE_WIND` is now "wind power" (carried by Windmill and Wind Turbine); `gen_gk.py` takes the renamed
  name from `r10_texts.RENAMED`. No "Modern Windmill" left in GE / GU / GK; the audit names it only in the rename row.
- Validators after the change: `validate_r8.py` GK 0 errors, GE 0 errors, GU 0 errors; `gen_ge.py` no problem.

## 9. Addendum 2026-11-17: decision 27 renames (Bee Yard, Fish Haven)
- `r10_texts.py` page 1 "keep apiaries" -> "keep bee yards"; GK regenerated (`staging\GK\_work\gen_gk.py` - it lives
  there, not in `tools`): the links and lists take "Bee Yard" / "Fish Haven" from GL / GW's texts; read once, every
  sentence reads right. GU and GE unchanged (no name of the two in them). Audit regenerated (item 4: "Bee Yard").
- `CONTENT_R10.tsv` column `name` of the two rows only (every other column byte-equal, checked); `ROUND10_GUIDE.md`
  section 5: "bee yard (apiary)", "fish haven (artificial reef)". The plan left alone.
- Leftovers in the eight staged batches: none in player text. "Apiary" / "artificial reef" remain only as Type names,
  `TECH_APICULTURE`, generator comments, and the Fish Haven pedia's "... sunk on bare sand to make an artificial
  reef" (the real-world term for what it is, kept).
- `python -I tools\validate_r10.py` on GX GS GL GW GO GE GU GK: **ERRORS 0, WARNINGS 7** (all C2 same-home pairs, part
  A 0 / 0), exit 0.

## 10. Addendum 2026-11-17 ~08:30: decisions 36 / 38 (solar cut, pillage rule, M1)
- Tandem-Cell Solar Park 0/26/20 -> 0/30/26 (table and GS changed by r10-wr-xs at 08:24-08:25; GK regenerated after
  them, so Strata 5 shows the new numbers and the retuned Solar Fuel Array 0/32/14 -> 0/34/16 from the table). Ratio
  at the top rung recomputed: 3.5 turbines when it arrives (46 / 13 energy, column 127), 3.1 with every technology
  (56 / 18): Strata 5 intro and `ROUND10_GUIDE.md` section 3 say "about three times" (was three and a half); the
  guide's ladder row, the ratio sentence and the Core Mine stack (0/58/41 -> 0/54/37) changed. GE / GU / hints quote
  no numbers. `gen_gk.py` got a `YIELD_OVERRIDE` hook for rulings ahead of the table (now empty).
- Pillage rule (decision 36, test D5) in Strata 1 and guide rule 2.7: the newest complementary is DOWNGRADED along its
  pillage chain (Stone Watchtower -> Wooden Watchtower, Shelterbelt -> Hedgerows); only the last step removes it.
- Guide section 3: M1's finding in one sentence (roughly four fifths more production; forests and sanctuaries refuse
  the park).
- `python -I tools\validate_r10.py` on the eight batches: ERRORS 0, WARNINGS 7 (the same C2 pairs).
