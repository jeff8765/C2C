# Review of batch RP "the Powder" (round 11) - reviewer r11-rev-t1, 2026-11-28

Plan FINAL; RP rows after the last swap pass: Fire Lances x51 (cc45, Medieval), **Cannon Founding x74, Gunnery x75**
(the swap the ruling asked for), War Rockets x76, Percussion Ignition x77 (both moved to **Renaissance**, cc60), Solid
Propellants x119 (Atomic, cc85), Explosive Excavation x151 (Nanotech, cc109). No RP technology dropped, no spare placed.
Generator re-run; no PROVISIONAL line.

| check | before | after |
|---|---|---|
| `validate_r11.py staging\RP` | ERRORS 8, WARNINGS 0 (provisional prices, tradition unknown at the time) | **ERRORS 0, WARNINGS 0** |
| `names_r11.py --batch RP` | - | 0 clashes |
| `_work\verify_rp.py` | - | **ERRORS 0, WARNINGS 0** |
| role scan (UC's scan adapted, final grid) | - | 2 edges, 0 lost, 0 not later, 0 hidden-line faults, **0 windows under 8** |

## Changes (all through `_work\gen_rp.py`)

1. **Capstone Royal Arsenal** trimmed to the capstone rule exactly: 55.3 -> **7.3** against 1.5 x 1160 x 4.07 / 1000 =
   7.1 (War Rockets is Renaissance now; 1.03 x). Kept: +1 research on every Gunnery School (the one
   `GlobalBuildingExtraCommerces` line the target leaves room for - two lines would already be 8.4+), +15 percent
   military production, +3 siege / +2 gunpowder experience, the tradition. `bForceNoPrereqScaling` 1 (round 8
   `BUILDING_HZ_CAPSTONE_BELL`); the generator orders tags by the schema, so it sits before `PrereqAmountBuildings` -
   the engine reads it by name (`CvBuildingInfo.cpp` 2622) and the validator accepts the order. `USE_TRADITION` on
   (NA staged `PROMOTION_HZ_TRADITION_POWDER`). Strategy text and hint now say "every Gunnery School".
2. **Units** on the final grid: Howitzer Gunnery x75 -> Light Artillery x87 = 12, kept. **Mitrailleuse** Percussion
   Ignition x77 -> Gatling x84 = 7 -> **re-timed to Gunnery** (x75, window 9; it was an artillery weapon, designed by
   the artillery officer Reffye and served in six-gun batteries; Gunnery is the thread's artillery science).
   Percussion Ignition's `iPower:10` went with it. **Tactical Rocket Battery** dropped: Solid Propellants x119 is after
   its only target Rocket Artillery (Composites x112) - never trainable; RP has no earlier honest technology.
   Both remaining edges are the clones' live edges; targets carry ammunition gates the sources lack (as the live
   Mortar / Organ Gun edges), so they hide later or never where ammunition is missing, never earlier.
3. **Royal Small Arms Factory**: at the Renaissance price it measured 1.74 x the era median; commerce 3/3/3 -> 2/2/2,
   Great Engineer points 3 -> 2 -> 5.76 per 1,000 = 1.42 x. Others: Tsar Cannon 1.35, Royal Artillery College 1.34,
   Srirangapatna Fort 1.54 (all between 1 and 1.6). No strong empire-wide effect in the batch.
4. **No "it leads to <technology>"** in any strategy. No text calls War Rockets or Percussion Ignition "Industrial"
   (the word appears only as "industrial age" / "industrial disasters" in history).
5. Texts corrected from the saved reports (fetch_010, fetch_012) and my own page reads:
   - Fire Lances: "the defenders burned the attackers' siege towers" (NOT FOUND) -> the Song garrison sallied against
     the Jin with fire lances (fetch_010: "in a sortie against the Jin"); "Mongol fleets threw bombs ... in 1274 and
     1281" (1281 not on the pages) -> bombs in 1274 only; Heilongjiang gun "dates from about 1288" -> "a small bronze
     hand gun ... made no later than 1288" (Wikipedia, read).
   - Explosive Excavation: Banska Stiavnica was NOT the first recorded blasting (the page: "one of the first times in
     the world (After Le Thillot, France)") -> "among the first anywhere"; "the fallout ended such plans" -> "fears of
     fallout". Apollo 17 charges: no count in any text (the two pages disagree - ruling).
   - Royal Artillery College: Proust "taught at the Chemistry School in Segovia" (Wikipedia, read) - the claim that he
     did his definite-proportions work in the college laboratory is gone; "for four years" (unverified) gone; "gutted"
     -> "damaged" (the page: a fire destroyed ceilings).
   - Mitrailleuse "it was deadly" -> "it proved effective" (museum tone).
6. Re-home Fireworks Shop -> Fire Lances: `rehome_check_r11.py` on the final plan **SAFE-EARLIER** (51 -> 45, nothing
   stranded; Firecrackers works from column 51 as before). Accepted.

## Quotations

- Bacon I.129 - verbatim in Wikisource (Spedding), read by me; quote stops at a semicolon.
- Ultima ratio regum - Louis XIV's cannon (fetch_012 item 14).
- Galileo, Third Day opening - verbatim in Wikiquote (Crew and de Salvio).
- Key - the Wikipedia lyric reads "rockets' red glare" (plural); quote changed to that wording.
- **Nobel** - was a Peace Center wording with "even ... peace congresses"; nobelprize.org ("Alfred Nobel's thoughts
  about war and peace", read by me) prints "Perhaps my factories will put an end to war sooner than your congresses"
  (1891). Changed.
- **Goddard** - "It is difficult to say what is impossible, for ..." could not be found on any page; Wikipedia quotes
  the oration (Clary, Rocket Man p. 19): "... it has often proved true that the dream of yesterday is the hope of today
  and the reality of tomorrow." The quote is now that clause.
- Isaiah 2:4 KJV - verbatim (Wikisource); source line now quotes Plowshare's "atomic sword ... beaten into a plowshare"
  instead of asserting the name's origin.

## Facts checked by me today (beyond the author's list)

Mons Meg built 1449 for Philip the Good, sent to James II (the page says 1454; the text gives no year); Dardanelles Gun
1464 (Royal Armouries); Plowshare ended 1977, Sedan 6 July 1962. Memory items left as standard history (no page
contradicts them): Wujing Zongyao 1044 (fetch_010 confirms the date), Orban 1453, Weald iron guns 1543, Wilkinson 1774,
Tartaglia 1537, Robins 1742, Euler 1745, Congreve 1804 / Copenhagen 1807 (fetch_015 confirms both), Hale 1844, Howard
1800 (paper "On a New Fulminating Mercury", Phil. Trans. 90, 1800 - read), Forsyth 1807 (Wikipedia, read), Dreyse 1841,
Nobel's cap 1865, Arroyo Seco 1936, Parsons 1942, Polaris 1960, Minuteman 1962, Shuttle 1981, DART 2022, Gribeauval 1765.

## Engine sense, art

Sulphur gates are continuous (`Bonus`) and tradeable long before Fire Lances; Boring Mill / Tsar Cannon need the live
Cannon Forge (never obsolete); Cartridge Works lists the whole ammunition chain (OR, construction-only). Space: Lunar
Excavation Works (LUNAR, commerce 6 / production 8, no percent) and Regolith Blasting Rig (CISLUNAR + SOLAR_SYSTEM,
one 3 percent modifier) under the Nanotech caps. Art: briefs say shape / material / setting; the thread's buildings
differ in silhouette (timber workshop, boring machine, slate classroom, rocket rack, cartridge tray, booster hall).
No worker unit (no WN builds).

## Open

- Nothing for the coordinator. Stories batch EA has its own RP story technologies (not touched).
