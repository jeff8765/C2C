# Review of batch LF (the Frost) - r11-rev-t6, 2026-11-28, on the FINAL plan

Brief: `content\r11\REVIEW_BRIEF_R11.md`. All changes are in `_work\gen_lf.py` (marked `review r11-rev-t6`) and in
`_work\verify_lf.py`; the staged files are what the generator writes. Original state copied to the scratchpad before
the first change.

## 1. Rebuild and re-check

| check | before (staged files of the author, on the final plan) | after |
|---|---|---|
| `gen_lf.py` | would have re-added the two dropped techs as PROVISIONAL draft rows | `plan source: plan`, no PROVISIONAL line; 12 buildings (REG 8, WW 3, NW 1), 0 units, 56 text keys, 21 art rows |
| `validate_r11.py staging\LF` | ERRORS 14, WARNINGS 8 (dropped techs, prices off the final plan) | **ERRORS 0, WARNINGS 0** |
| `verify_lf.py` | 6 problems (5 prices off the plan, Ice Ship window 6 < 8) | **0 problems** |
| `names_r11.py --batch LF` | 0 clashes | **0 clashes** |

`gen_lf.py` now ignores draft `must` rows once `TECH_PLAN_R11.final` exists (only the plan counts). Plan rows of LF:
Artificial Cold (70, Renaissance), Ice Trade (93, Industrial), Gas Liquefaction (95, Industrial), Cryopreservation
(114, Atomic), Laser Cooling (135, Information). Neither spare (Ice Houses, Superfluidity) was placed: nothing to add.

## 2. Rulings applied

- **Dropped technologies** (decision 18): the four texts and the `techs_LF.tsv` rows of Cryogenic Depots and Induced
  Torpor are gone (TECHS entries removed; the generator writes texts and rows only for plan techs).
  - Cryocooler Plant (orbital) and Cold Trap Cryostore (LUNAR): moved to Laser Cooling, the thread's latest
    technology. No space city exists there: the first orbital city comes with the Cislunar Settler at Advanced
    Environmental Systems (new 139, cost_col 100; `Pepper2000\P2K_CIV4UnitInfos.xml`), the first lunar city with the
    Lunar Settler at Lunar Colonization (new 140, cost_col 101). They simply wait. **Caps**: Nanotech's (40 / 10 / 4;
    the verifier now caps an Information-era space building by Nanotech): Cryocooler 10 commerce / 6 production,
    Cryostore 12 / 5, no happiness or health, no percent, hurry 10000, conquest 66. **Price**: the ruling's price at the
    first-space-city column (3245 / 3385) is built into the generator (`price_col`) but SWITCHED OFF (`WAIT_PRICE =
    False`): the round validator's R11-SPACE R9-C1 refuses any price but the technology's cost_col (98 -> 2985) and
    gave 2 ERRORS with it on. Coordinator decision (below).
  - Therapeutic Hypothermia Unit: moved to Cryopreservation (the medical building; its text tells of cooling in heart
    surgery and the 2002 trials, both after 1949). Health 3 -> 2 (the Cryobank on the same technology has +2).
  - Launch Complex 39 Hydrogen Sphere (World Wonder): DROPPED - a 1960s launch-pad hydrogen tank cannot honestly
    sit on Laser Cooling, five technologies give round(5/2) = 3 World Wonders (one per technology already), and its
    last sentence (a zero-loss demonstration taken up by a new 39B sphere) was the unverified VERIFY item 2.
  - Torpor Ward (orbital): DROPPED - its subject was the dropped technology; nobody has been kept in torpor.
- **Ice Ship**: DROPPED. Ice Trade new 93, Liberty Merchant (and the clone's ObsoleteTech) at Submarine Warfare new
  99: 6 columns < 8. No honest re-timing (no earlier LF technology is the ice trade; keeping a sailing ice ship past
  1914 by a later upgrade or obsolete tech would outlive the trade). The thread has no unit (allowed, decision 10).
  The generator removes the stale unit and unit-art files when `UNITS` is empty.
- **Antarctic station**: stays out (decision 13).
- **Capstone** International Association of Refrigeration: trimmed EXACTLY to the capstone rule of
  `tools\capstone_plan.py` - investment = prerequisite wonders' iCost + own; the prerequisites are ordinary
  buildings, so 1.5 x 1740 x Industrial median 5.63 / 1000 = 14.7. Was 83.6. Now three GlobalBuildingExtraCommerces
  lines (Sorbet House +1 culture, Ice Warehouse +1 gold, Air Separation Plant +1 research) = 14.4 (0.98 x, inside
  the plan tool's 0.97 acceptance); own commerce, food kept, the Sorbet House happiness line, Great Engineer points
  and education went. The verifier's old investment (own + all 7 prerequisite buildings) was not the model's; it now
  also refuses a capstone above 1.10 x. **Map-size scaling**: `bForceNoPrereqScaling 1` directly after
  `PrereqAmountBuildings`, exactly as round 8's CAPSTONE_BELL (`Horizons_CU_CIV4BuildingInfos.xml`) has it, so the
  requirement stays 3 + 2 + 2 on the Giant map. Tradition block on (NA staged).
- **World Wonders** at the final prices (era target x iCost): Ice House of Madras 62.5 -> **41.5** (1.41 x; its
  player-wide "+1 happiness in every Ice Warehouse" removed - empire-wide line with no named precedent, and it held
  the wonder at 2.1 x); Kamerlingh Onnes Laboratory 37.0 (1.26 x); Frozen Zoo 56.7 (1.07 x). Madras' trade route is
  its own city's (`iTradeRoutes`), not empire-wide.
- **Tech effects**: five technologies allow ONE whitelist effect (empty on at least two thirds): Artificial Cold's
  `iHappiness:1` removed, Ice Trade keeps `iHealth:1`.
- No re-homes (unchanged; the author's reasons stand).

## 3-4. Facts and quotations

Sources: helper report `research\factfetch\fetch_027_a74deb2f58.md` (all its findings were already in the texts) and
pages fetched by me with curl (en / nl.wikipedia raw, en.wikisource search).

- VERIFY 1, Thoreau: CONFIRMED verbatim - en.wikisource "Walden (1854) Thoreau/The Pond in Winter": "Thus it appears
  that the sweltering inhabitants of Charleston and New Orleans, of Madras and Bombay and Calcutta, drink at my well."
  Source cell now names the check.
- VERIFY 2, NASA zero-loss hydrogen demonstration: gone with Cryogenic Depots and LC-39 (not confirmed; helper report
  item 13 NOT FOUND).
- VERIFY 3, "seventy years before": replaced by the confirmed facts - Einstein, building on Bose's paper, predicted
  the condensate in 1924-1925; Cornell and Wieman made it on 5 June 1995 at JILA (en.wikipedia "Bose-Einstein
  condensate").
- VERIFY 4, hibernating lemurs: gone with Induced Torpor.
- Kamerlingh Onnes quote: CONFIRMED - nl.wikipedia: inaugural lecture "De beteekenis van het quantitatief onderzoek
  in de natuurkunde" (Leiden, 11 November 1882), "Door meten tot weten, zou ik als zinspreuk boven elk physisch
  laboratorium willen schrijven" (citing van Delft 2005, p. 168). The English line is a translation of the motto.
- Cullen: the pages disagree (1748 Glasgow account vs 1755 pump over ether); the date 1755 was removed, the text
  keeps only the confirmed 1756 public demonstration, now placed at Edinburgh (helper report item 5). GP note likewise.
- Ice Trade: "his neighbours laughed" was not on any page; replaced by the Boston Gazette's notice of 10 February 1806
  ("We hope this will not prove a slippery speculation", en.wikipedia "Frederic Tudor").
- Cryopreservation: "the first vertebrates born in this way" and "semen kept frozen for more than a year" were not on
  the fetched pages (helper item 7: chicks 1950, cattle two years later) - removed.
- Ice House of Madras: "ice houses for his trade also stood at Calcutta and Bombay" not on the pages -> "his ships
  also sold ice at Calcutta and Bombay" (regular exports from 1835, helper item 1). Iyengar's remodelling and Castle
  Kernan confirmed (en.wikipedia "Vivekanandar Illam").
- Frozen Zoo founding: pages disagree (1972 / 1975) - text says "the 1970s"; the GP note of Benirschke now too.
- Other dates and names checked against the helper report: Tudor 1806 / Tuscany 1833 figures, Wyeth 1825, Dewar 1892 /
  1898, Cailletet and Pictet 1877, Wroblewski and Olszewski 1883, Onnes 1908 / 1911 / 1913, IIR 1908 / 1909 / 1920,
  Vivekananda 6-14 February 1897, LCROSS 9 October 2009, laser cooling 1975 / 1978 / 1985 / 1997. All as the texts say.
- Quotations of the five techs: Boyle (book title, epigraph), Thoreau (verified), Onnes (verified), Polge / Smith /
  Parkes (paper title, epigraph), Hansch / Schawlow (paper title, epigraph).

## 5. Text rules

ASCII, no percent sign, word windows (verifier); no text says "leads to" or "grew out of" an arrow neighbour (the
arrows of Ice Trade, Gas Liquefaction, Cryopreservation and Laser Cooling are layout arrows; no text names them); no
text calls its technology by an era name. No living persons, no brands (the International Association of
Refrigeration is the 1909 body, reorganised in 1920 as the International Institute of Refrigeration - historical name
kept). Strategy texts name only this thread's own items.

## 6. Engine sense

Read against live neighbours: Sorbet House needs the live Icehouse / Modern Warehouse or the Hearth's Cold Store
(construction-only OR list with the replacement chain); Air Separation Plant needs a Factory; Cryobank and the
Hypothermia Unit need a Hospital chain member; Atom Trapping Laboratory needs a Laboratory; the Cryostore needs the
live Lunar Base (as FB4_LUNAR_OXYGEN_WORKS). No food or population gifts (iFoodKept on the Ice Warehouse is the
granary-type tag). Space buildings under Nanotech caps (above). Prices: house rule at cost_col (validator R9-C1 and the
verifier agree).

## 7. Art

21 rows; the three dropped buildings' and the Ice Ship's rows are gone. Briefs describe shape, material and setting;
the Cryocooler Plant (radiator-fanned truss) and the Cold Trap Cryostore (half-buried dome in a crater) differ in
silhouette, as do the Earth buildings.

## Open / for the coordinator

1. Waiting space buildings: the ruling's price at the first-space-city column conflicts with the validator's R9-C1.
   Either accept the technology's price (2985, 8-13 percent cheaper; current state) or let R9-C1 accept a
   `price_col` and set `WAIT_PRICE = True` in `gen_lf.py`.
2. Story batch EC named LF technologies: if a story used Cryogenic Depots or Induced Torpor its generator takes its
   own fallback (decision 18) - not checked here.
