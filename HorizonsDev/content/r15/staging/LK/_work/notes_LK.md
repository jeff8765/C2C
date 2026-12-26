# Batch LK - the 48 stage markers (tools agent, 2026-12-06)

`python -B _work\gen_lk.py` writes everything; validator `ERRORS: 0  WARNINGS: 0` (48 of 48 markers), names
`--batch LK`: 0 clashes.

## What

`BUILDING_HZ_LV_<STAR>_S1..S4` for the 12 keys of `plan\ships_r15.tsv` (exactly the Types `PYTHON_SPEC_R15` 3 / 5
and `items_r15.tsv` name; the generator stops on any mismatch with the plan's Types or names). Names: "Landfall at
<star>", "Foothold at <star>", "Settlement at <star>", "Daughter World of <star>".

| Stage | Worldship (6 stars) | Seedship (6 stars) |
|---|---|---|
| S1 | CommerceChanges culture 60 research 40; Great Artist 1 | culture 40 research 60; Great Scientist 1 |
| S2 | 120 / 80; GlobalCommerceModifiers culture 1; GA 1 | 80 / 120; research 1; GS 1 |
| S3 | 240 / 160; culture 2 research 1; iGlobalHappiness 1; GA 1 | 160 / 240; culture 1 research 2; happy 1; GS 1 |
| S4 | 400 / 250; culture 3 research 2; happy 1; GA 4 | 250 / 400; culture 2 research 3; happy 1; GS 4 |

Tags (the live Departure Hall's, `HZ\staging\AX`, + The Fleet Is Away's eight map categories, `HZ\staging\DV`):
Type, Description, Civilopedia, Strategy, Advisor, ArtDefineTag, GreatPeopleUnitType, iGreatPeopleRateChange,
bNeverCapture 1, bNukeImmune 1, iCost -1, MapCategoryTypes (all eight), iGlobalHappiness, fVisibilityPriority,
CommerceChanges, GlobalCommerceModifiers. No PrereqTech, no Flavors (never built: the AI never weighs them), no
`GlobalBuildingExtraCommerces` or any other "+N from every X" tag.

**Reading of the plan (one number each in `VALUES`):** section B names great people points at Landfall (1) and
Daughter World (4) and nothing at Foothold and Settlement; read as "the point stays" (1, 1, 1, 4), because a stage
replaces the one before and should not take an effect away. The coordinator may set them to 0.

## How a stage replaces the one before

Not in XML: a marker is never built (iCost -1), so no replacement or obsoletion tag applies. `HzVoyages.py` (LV,
`PYTHON_SPEC_R15` 3) does it when the NEWS of stage n reaches home: `CyCity.changeHasBuilding(S_n, True)` in the
capital and `(S_n-1, False)`; its keep step (every 4th turn) makes the capital hold exactly the marker of each
colony's stage (capital moved, a marker lost, a copy in another city removed). The values above are therefore
TOTALS per colony, not increments. A captured capital loses its markers (bNeverCapture 1) and the keep step gives
them to the new capital.

## On a recalculation

Every effect is a plain XML tag of a building that stands in the city (CommerceChanges, GlobalCommerceModifiers,
iGlobalHappiness, iGreatPeopleRateChange), so "recalculate modifiers" rebuilds exactly the same values from the
buildings present - nothing doubles (no "+N from every X" tag, the bug of `ROUND14_GUIDE`) and nothing is lost
(Python never writes a city value). Removal of round 15: the markers leave with their XML and their effects end
(`PYTHON_SPEC_R15` 10).

## Texts

Civilopedia = one sentence block of the 2 x 4 table `SENTENCES` (worldship / seedship x stage: what the colonists
do; no discovery, no life, no planet named - they live in habitats of "the system's own material") + the star's
line (distance, published crossing years, light delay, what is known in 2026). Strategy = two sentences in words
(PRIMER 5; no star name, some carry digits). ASCII, no percent sign, no colon in a name.

The star lines use `ships_r15.tsv` "known_today" except where `KNOWN_OVERRIDE` rewrites it, each with its source
in a comment (the LS author's fetched pages in `staging\LS\_work\web`, Wikipedia revisions of November 2026, and
`R14\research\anchors_interstellar.tsv`):
- Alpha Centauri: the plan's "not seen again in 2025" is not in the page; now "a candidate only" (anchors).
- TRAPPIST-1: the plan's "the inner two show no thick atmosphere" is more than the page says for b ("either
  airless or has a hazy CO2-rich atmosphere"); now "still being measured (JWST, 2023-24)".
- Ross 128 b: minimum mass 1.35 Earth masses (page), not "1.4"; year 9.9 days (page).
- Tau Ceti: "more than ten times as much dust ... as in the Solar System" (page wording).
- Epsilon Eridani, Teegarden's Star, Luyten's Star, Wolf 1061, Gliese 1061: reworded only so the line reads as
  a sentence; Wolf 1061 c "in the temperate zone" (anchors) instead of the plan's "near the inner edge".
UNVERIFIED by a page I read: Lalande 21185 (anchors only), Wolf 1061 (anchors only).

## Art

Own art define file `Horizons_LK_CIV4ArtDefines_Building.xml` (the round-13 DT form): 48 defines, 8 buttons
`Art/Interface/Buttons/Horizons/hz_lv_{world,seed}_s1..s4.dds`. Requests: `_work\art_LK.tsv`, 8 icons, two
silhouettes per stage pair (hull / domes / ring / ring interior; lander / hands with seedling / domes / figures
with dish). The validator does not check the button paths of a batch's own art define file (no warning for
the 8 missing pictures); Stage B must make `build_art.py` pack these 8 ids as BUTTONS without a second define
(`own_building_defines('LK')` does the latter; see `R15_TOOLS.md` section B).
