# Review of batch WN (round 11) - reviewer r11-rev-m1, 2026-11-28

Brief: `content\r11\REVIEW_BRIEF_R11.md`; rulings DECISIONS_R11 15 (WN accepted; worker builds go to the round-11
worker units through THEIR generators - not this batch's job). `TECH_PLAN_R11.final` did NOT exist during the review.
All changes are in `_work\gen_wn.py` (marked `reviewer r11-rev-m1`); the staged XML was regenerated from it.

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| `python tools\validate_r11.py staging\WN` | `ERRORS: 0  WARNINGS: 15` (part A 8 x R11-K1, part B 7 x C2 of other batches) | `ERRORS: 0  WARNINGS: 11` (part A 4 x R11-K1 for the two draft technologies, part B the same 7) |
| `python tools\names_r11.py --batch WN` | `batch WN: 0 clash(es)` | `batch WN: 0 clash(es)` |
| `python _work\verify_wn.py` | `RULE PROBLEMS 0 / PROBLEMS 0` (then, after the plan moved Ranching: `PROBLEMS 1`, see 2) | `RULE PROBLEMS 0 / PROBLEMS 0` |

The round-10 layer validator's gaps the author reported (9 x C4, 14 x REF) are closed by the tools engineer: part B
now prints the nine C4 lines as INFO ("a new improvement of a round-11 batch ... not judged here") and no REF error.
The 7 part-B warnings (C2 pairs GROUNDWATER_WELL + HZ_CENTRE_PIVOT, HZ_WAYSIDE_INN + watchtowers ...) concern round
10's own complementaries, not WN.

Generator lines now: `PROVISIONAL: TECH_HZ_INTERSPECIES_COMMUNICATION` and `PROVISIONAL: TECH_HZ_CRYOGENIC_DEPOTS`
(column 144). The plan meanwhile placed Pastoral Nomadism 34, Artificial Harbors 45, Frontier Settlement 58,
Ranching 94, Coastal Engineering 116.

## 2. Changes made (all through `gen_wn.py`)

1. **Cattle Ranch: Refrigeration rung removed.** The plan put Ranching at new-grid column 94, AFTER Refrigeration (85):
   the +1 commerce rung would have been part of the base yield from the first day (verifier D flagged it). Base stays
   2/1/1, Gene Manipulation +1 food. Worker-AI margin now 86 (44 vs Suburbs 130 at column 117).
2. **Summer Pasture narrowed by an engine-read rule:** `PrereqNatureYields` food 1 (schema position after
   `ArtDefineTag`, as the cottage line). Read by `CvPlot::canHaveImprovement` (`engine\c2c\Sources\CvPlot.cpp`
   3029-3038: `calculateNatureYield(food) < getPrereqNatureYield(food)` refuses), loaded in `CvImprovementInfo.cpp`
   666-674; live users: IMPROVEMENT_FARM and the cottage line. Hills take -1 food (`CIV4YieldInfos.xml`
   `iHillsChange` -1), terrain food: grassland 2, lush 3, plains 1, scrub 1, taiga 1, tundra / desert / ice 0. So the
   pasture now stands only on hills that grow grass by nature - grassland and lush hills, or a hill whose feature
   (very tall grass, ancient forest, cactus) or revealed food bonus gives food. Desert, snow, tundra and the dry
   plains / scrub / taiga hills are out. That is the honest reading of a summer pasture (a meadow); the author's
   "valid on every hill" is gone. No other engine rule narrows `bHillsMakesValid` (the validators in
   `canHaveImprovement` are all OR-rules: terrain, hills, fresh water, riverside, feature; the AND-rules are nature
   yield, flatlands, feature required, irrigation, no fresh water). Note: `rule_wn.py` still sweeps all six hill kinds
   for the worker-AI margin - conservative (it can only over-count where the pasture stands); smallest margin 24.
3. **Texts** (each claim the helper report `factfetch\fetch_051_ad7f81ef43.md` did not carry, or carried differently):
   - Summer Pasture: "its merino flocks moved along royal drove roads" -> "its flocks walked every year between winter
     and summer grazing" (merino / canadas not on a fetched page; the walk is what transhumance is).
   - Cattle Ranch: "the cattle estates of New Spain ... set the pattern later followed from the Argentine pampas to the
     Texas plains" (no source; the pampas did not take their pattern from New Spain) -> "where mounted herders, the
     vaqueros, worked them on open range long before the cowboys of the Texas plains".
   - Saltpetre Beds: "kept under sheds" removed (not on the page, report 18a); "when Chilean nitrate ... made them
     unnecessary" -> "Mined nitrates later took the place of the beds, and ... Haber-Bosch ... ended the old dependence
     altogether" (Chile not on a fetched page; Oppau 1913 confirmed).
   - Hydrophone Array: "followed a single whale across an ocean" -> "through the Pacific" (report 19e: Woods Hole, "a
     lone whale" in the Pacific).
   A page-fetch helper of mine (agent af1b28ac666b799ed) was asked about Mesta / Vaquero / nitre beds / Alpine dairying /
   SOSUS; its report did not reach me in time, so the texts were rewritten not to depend on those details.

## 3. The ten corrections of fetch_051 - each present in the texts

| report item | in the text now |
|---|---|
| 1 Mesta "did not create ... assume its existence" | "was already old when Alfonso X granted the earliest of its surviving charters in 1273" |
| 2 UNESCO / yayla not found | both absent; seter kept (confirmed) |
| 3 Columbus 1493 not found | absent |
| 6 fenced pastures / hay not found | absent; "hard winters of 1885-1887 ... hundreds of thousands ... ended the open-range era" |
| 7 Le Frigorifique 1876, Strathleven year disputed | "From 1876 ... from Argentina, and soon from Australia" (no Strathleven year) |
| 8b oxen sold, Xu not found | "sold them oxen cheaply and took over half of each harvest", no Xu |
| 8c hereditary households not found | "under the Ming the garrisons themselves farmed" (weisuo) |
| 11 Whidbey, 1841 not found | "designed by John Rennie and Joseph Whidbey, was laid in 1812", no completion year |
| 12 Leeghwater not found | absent; Beemster 1609-1612 + World Heritage |
| 13 Haarlemmermeer 1848 | "Steam pumps began to empty the Haarlemmermeer in 1848, and it was dry by 1852" |
| 16b Parakramabahu enlarged | "joined and enlarged older reservoirs into the Parakrama Samudra" |
| 18b/c not found / output not stated | English saltpetre men absent; "French gunpowder became plentiful and good" |
| 19e species not named | "a lone/single whale through the Pacific" (no species) |
| 20a Bader, 20d HiRISE | Bader named; "orbiting cameras have seen ice only a metre or two under the dust" |

Remaining general statements without a date or name (accepted): Alpine butter and cheese on the high pastures; tank
cascades (the GIAHS designation's own name); "Every state that made gunpowder needed such works".

## 4. Art: the crash rule, re-proved independently

My own script (`scratchpad\wn_artproof.py`, ElementTree, comments ignored) read every live
`ImprovementArtInfo` (core `Assets\XML\Art\CIV4ArtDefines_Improvement.xml` + every module `*ArtDefines_Improvement.xml`)
and every live `ImprovementInfo`, and compared each staged define with the donor named in its comment:

| WN define | donor define (defined once, live) | children equal except Type / Button | KFM (WN = donor) | donor improvement uses it | donor in `CIV4PlotLSystem.xml` |
|---|---|---|---|---|---|
| SUMMER_PASTURE | NOMADIC_HERD | yes | Camp/Camp.kfm | IMPROVEMENT_NOMADIC_HERD | no (0 x Type, 0 x define) |
| CATTLE_RANCH | HZ_STEPPE_FARMSTEAD | yes | none | IMPROVEMENT_HZ_STEPPE_FARMSTEAD | no |
| TUNTIAN | WOODEN_PALISADE | yes | none | IMPROVEMENT_WOODEN_PALISADE | no |
| BREAKWATER | HZ_SALT_PANS | yes | none | IMPROVEMENT_HZ_SALT_PANS | no |
| POLDER | HZ_OPEN_SKY_FIELDS | yes | none | IMPROVEMENT_HZ_OPEN_SKY_FIELDS | no |
| VILLAGE_TANK | HZ_CRATER_LAKE | yes | none | IMPROVEMENT_HZ_CRATER_LAKE | no |
| SALTPETRE_BEDS | STONE_TOOLS_WORKSHOP | yes | RockGatherer/Camp.kfm | SALT_GATHERER, EARLY_MOUNTAIN_MINE, EARLY_QUARRY, STONE_TOOLS_WORKSHOP | none of the four |
| HYDROPHONE_ARRAY | OFFSHORE_PLATFORM | yes | OilRig/OilRig.kfm | IMPROVEMENT_OFFSHORE_PLATFORM | no |
| RODWELL | HZ_ICE_BOREHOLE | yes | OilWell/OilWell.kfm | IMPROVEMENT_HZ_ICE_BOREHOLE | no |

The plot-art file (`Assets\XML\Buildings\CIV4PlotLSystem.xml`, the generated round-10 file, 1,060,044 bytes, comments
blanked) was searched for every donor improvement Type, every improvement that shares the donor's define, and the
define name: 0 hits each, so every donor is drawn today from its own art define, not by a plot-art production. No WN
Type is in it either, and each WN improvement points at its own define (1 user each). The validator's part C says
the same (R11-ART 0 errors; R10-K1 45 ArtRefs, 0 errors). The pack-model NIFs exist on disk; the Firaxis paths
(Camp, Palisade, RockGatherer, OilRig, OilWell) are not loose files in the mod (base-game packed art) - they are the
donors' own live paths, drawn in the game today. Still owed (decision 15): a real game picture of one WN tile.

## 5. Yields against live neighbours (same terrain, same era)

Read against the live Farm (2 food, +1 irrigated, needs irrigation and nature food 1), Pasture / Nomadic Herd (bonus
only), Reindeer Camp 1/0/1, Hamlet line and Mine, and the author's `rule_wn.py` sweep (worker AI 10 / 8 / 6; RULE
PROBLEMS 0): Summer Pasture 1/0/1 on a grass hill (= Reindeer Camp; below Hamlet 50 / Mine 40); Tuntian 2/0/0 +15
defence = the unirrigated Farm's base, one food below an irrigated Farm, does not carry irrigation; Village Tank 1/0/1
carries irrigation (below Hamlet); Polder 3/0/1 on marsh = an irrigated marsh Farm + 1 commerce + 25 health at Atomic;
Saltpetre Beds 0/1/1 at -25 health; Breakwater 0/0/1 (+1/+1 later; the AI's pick only on polar coast, where nothing
else stands); Hydrophone 0/0/2 (below the Submerged Town); Rodwell 2/0/1 + 50 health on Martian ice (live precedent
Hybrid Forest 100, Tree Farm 50). No food or population gift beyond a tile yield; nothing changes terrain.

## 6. Other rules

- R11-CUT: all main technologies at new-grid column 27 or later (Village Tank on live TECH_IRRIGATION 27). Saltpetre's
  build obsoletes at TECH_HZ_NITROGEN_FIXATION - a round-7 pack technology (plan row TF, column 98), live, not a
  round-11 one.
- No religion-founding (`bGlobal`) technology is used.
- Texts: ASCII, no percent sign, no markup, 107-146 words, museum tone for the saltpetre / sonar texts, no era name
  for its own technology, none ends on "leads to".
- Art requests (`art_WN.tsv`): nine one-line briefs, each with shape, material and setting - kept.

## 7. To re-run after `content\r11\TECH_PLAN_R11.final` exists

`python _work\live_wn.py` (only if something was installed meanwhile), `python _work\gen_wn.py` (must print no
PROVISIONAL line; a FALLBACK line means the plan dropped Interspecies Communication -> Language Models 122 or
Cryogenic Depots -> Lunar Manufacturing 126), `python _work\verify_wn.py` (check D: every rung after its main
technology - Ranching 94 vs Gene Manipulation, Coastal Engineering 116 vs Gene Manipulation, Cryogenic Depots vs
Extraterrestrial Agriculture; if one fails, drop or move that rung as in change 1), `python tools\names_r11.py --batch
WN`, `python tools\validate_r11.py staging\WN` (expect no R11-K1 warning).

## 8. Open

- Bench: one real game picture of a WN tile per donor kind (decision 15).
- The worker builds for round-11 worker units are added by those batches' reviewers (decision 15, list in notes 7).
