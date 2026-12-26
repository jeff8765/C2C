## Judging base (brief B1): the installed game WITH the Horizons module

Round 8 judged against the game WITHOUT the Horizons module (`HZ_EXCLUDE=Horizons`, `tools\hz_refs.json`) plus every
staged batch, because round 8's batches were themselves about to be installed. For round 9 that base is wrong:
`python prove_base_r9.py` (2026-11-15, after round 8's install) shows

| | round 8's base B (hz_refs.json of 2026-11-14 + staging + plans) | round 9's base A (`hz_refs_r9_installed.json`) |
|---|---|---|
| Types of the installed Horizons module known | 7262 - 1955 (every art define the art build generated: 1346 building, 592 movie, 17 bonus) | 7262 of 7262 |
| live non-pack buildings with the installed PrereqTech | 137 differ (re-homes of rounds 7 and 8, e.g. BUILDING_ADVERTISING_AGENCY TECH_PROPAGANDA -> TECH_HZ_ADVERTISING) | all |
| technologies | 944 + 316 plan rows; 0 differ in era / enabled | 1260 as installed |
| SLOTS_R9 / TECH_DEPTH_R9 cost_col against the frozen cost column | - | 0 differ |

So `validate_r9.py` sets `HZ_EXCLUDE=''` and loads `hz_refs_r9_installed.json` (written by `build_refs_r9.py`:
`tools\build_refs.py` run read-only with its output redirected, and round 8's 175 technologies added to the frozen
cost columns from `TECH_PLAN_R8.tsv`, as validate_r8 did). Consequences: a reference to any live Type of rounds 1-8
resolves; a round-9 Type that already exists anywhere in the installed game is "Type already exists in the mod (a
same-named entry would silently patch it)" - a round-9 entry is never read as a merge of a live one; a text key of
the pack is "already exists". The staged batches of rounds 1-8 are still read for cross-batch references (harmless
duplicates). When the installed game changes, run `python build_refs_r9.py` again (the validator prints a note when
the Horizons module is newer than the cache).

## The live validator on round-9 files: what is dropped or changed (Report9._keep)

* BR's resources are map resources: the manufactured-bonus messages "map-placement tag; manufactured bonuses must not
  have any" and "TechReveal and TechCityTrade differ" are dropped for BR (R9-R1 ... R9-R4 judge them).
* "art file not found" for a path under an `.../Horizons/...` art folder becomes a WARN: art is painted after round 8
  closes (DECISIONS 9); R9-A2 checks that it is requested in `art_<B>.tsv`.
* "English name ... also used by X in staging" is dropped when both entries name ONE text key (an improvement and its
  build), as round 8 did.
* `ART_DEF_MOVIE_HZ_<NAME>_<B>` is accepted when the plain define is already taken (round 8's art build rule).

## For the coordinator (readings the guide leaves open; the validator takes the reading closest to its words)

1. **Commerce cap (R9-E1)** counts `CommerceChanges` AND the commerce of `YieldChanges` and `TechCommerceChanges`
   (the guide names `CommerceChanges` only; flat yield commerce is flat commerce too).
2. **Percent modifiers (R9-E6)**: the "at most one" applies to every ordinary building, BG's lines included (6.6: "everything else
   obeys section 5"); National / World Wonders get value caps only (8; 15 local / 3 empire-wide), no count. An
   empire-wide modifier on an ordinary building is an ERROR (it stacks once per city); on a National Wonder the World
   Wonder's 3 applies. Modifiers that multiply no output (anarchy, war weariness, hurry anger, nuke, air, upgrade
   price, occupation, capture resistance) are R9-E16 WARN above 3 / 8 / 15 - batch BM uses `iNukeModifier -20`.
   BI's 5-percent allowance covers `BonusProductionModifiers` and `BonusYieldModifiers` (BI uses the latter for its
   goods).
3. **Class multipliers** (NW x2, WW x4) are applied to every row of the cap table, specialists and property sources
   included.
4. **Food (R9-E8)**: every form counts (flat, percent, per citizen, plot / terrain / bonus yields, `iFoodKept`, a faster
   growth rate). The BH / Granary / BR allowances count FLAT food; `iFoodKept` there is a WARN.
5. **Free specialists (R9-E12)** and **empire-wide extra commerce on other buildings** (`GlobalBuildingExtraCommerces`,
   R9-E13; used today by BC, BE, BZ) are WARN "by review" - they scale with the city or the empire and the guide does
   not name them.
6. **Trade routes (R9-E11)**: `iCoastalTradeRoutes` / `iGlobalTradeRoutes` only on World Wonders (at most 1).
7. **BG (R9-G4)**: step eras read from "one more in Nanotech, one or two in Transhuman, one or two in Stellar": step 1
   Nanotech, step 2 Transhuman, step 3 Transhuman or Stellar, step 4 Stellar. A per-citizen FOOD effect is allowed
   only on the Granary line's last step (the Granary charter itself has none).
8. **Slots (R9-L1)**: an empty slot is an ERROR (DECISIONS 2: slot quotas are exact); "within three cost columns" is
   measured on `cost_col`, not the live column; the moves are found by a maximum matching, so the author need not
   say which slot moved where (but must list them in the notes, R9-L2).
9. **National Wonders (R9-L3)**: exactly 5 per slot batch is an ERROR rule (the guide: "5 per batch").
10. **BI (R9-BI4)**: "at least ten buildings make a LIVE resource" is an ERROR rule, as binding as the rest of 6.3.
11. **BZ (R9-Z2)**: a feature gate replaces the terrain gate, so a feature-gated building belongs to no named line;
    the line counts leave them out and say how many there are (WARN only).
12. **BR art ids**: round 7's convention (`hz_bonus_<name>` icon, `hz_bn_<name>` model, `hz_glyph_<name>` glyph); any
    glyph / model row whose id contains the resource's name is accepted.
13. **Strategy (R9-T4)**: counted by sentence ends; the authors' short label sentences ("A National Wonder.") count.
14. **Pedia length (R9-T3)**: one band 60-160 words (the tool cannot tell a real proposal from an extrapolation).
15. **Wonders gated on planet terrains (R9-W6, WARN)**: 6.9 allows "a terrain gate as 6.7"; BY / BQ gate on Mercury,
    the Sun, Venus, the giants, Kuiper objects and cislunar terrains. By orbmodel_r9's rules (a deep-space city with
    any SOLAR_SYSTEM body in reach) `BUILDING_HZ_VENUS_SPIN_WORKS` (BQ) can be built by NO orbital city - Venus
    terrains carry another map category; `slots_check_r9.py` section 4 lists such buildings.
16. **Charter technologies**: BG's `BUILDING_HZ_CHARTER_BASTION` sits at cost_col 106 (WARN, "early to middle
    Nanotech"); the charters on cost_col 100 need `BUILDING_HZ_BERNAL_SPHERE`, which comes with Planetary Manufacturing
    (x104) - the live validator's "requires X well after" WARN; a habitat cannot take such a charter before x104.

## Proof (brief B4)

`python selftest_r9.py` (fixtures in `fixtures\good\`, broken copies in `fixtures\broken\`, scratch staging
`fixtures\staging\`; nothing in `HZ\staging`): the seven correct batches pass with `ERRORS: 0` (BS 33 slot buildings
with one legal slot move, BG 8 charters + 32 line steps, BZ 32, BI 33 with two new goods, BH 33, BX 16 wonders, BR two
resources); every one of the 95 broken copies is caught by its rule at its level (table: `fixtures\SELFTEST_R9.txt`).

## Run over the authors' staged batches (2026-11-15 evening; the batches were not edited)

Tool faults found and fixed on the way:
* R9-BI3 did not count `BonusYieldModifiers` as a use of a trade good (BI uses it for Fabber Kits) - now it does, with
  the 5-percent cap.
* `iNukeModifier` (BM) was counted as a percent modifier with the cap 3 - modifiers that multiply no output are now
  R9-E16 (WARN, by review).
* R9-A1 reported a missing `art_BR.tsv` while BR had staged nothing - now only when a picture is needed.
* R9-L1 reported legal slot moves as ERROR - they are WARN.
* the space workers are `UNIT_SOLARSAIL_WORKER`, `UNIT_MAGSAIL_WORKER`, `UNIT_NANOWORKER` (batch OT's merge file).

Findings that are the batches' own (for their authors / reviewers): BM `FLAVOR_HAPPY` is no live flavour (4x), BM
`iNukeModifier -20` (R9-E16), BC 14 buildings with great-people points (at most ten), BC an ordinary building with
`iMaintenanceModifier -10`, BY three text keys also defined by BQ, many Strategy texts of three short sentences
(R9-T4), `GlobalBuildingExtraCommerces` in BC / BE / BX / BY / BZ (R9-E13, for the coordinator).
