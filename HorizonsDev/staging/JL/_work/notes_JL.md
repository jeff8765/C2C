# Batch JL - the Carillon (round 14 "Cavalcade", Part I thread) - author r14-th2, 2026-12-05

Generator `_work\gen_jl.py` (ONE table) + writer `_work\emit_r14t.py` (same file as JT's; prices from
`content\r14\tools\cost_r14.py`). Outputs: `Modules\Horizons\Horizons_JL_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_JL_CIV4GameText.xml`, `techs_JL.tsv`, `_work\art_JL.tsv`.
State: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK; `names_r14.py --batch JL` 0 clashes
(13 names claimed for JL); own check 0 problems.

## 1. The list (every building on its plan technology; no row changed)

| Type | name | kind | tech (col) | iCost | gates | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_BELL_FOUNDRY | Bell Foundry | REG | Bell Founding (61) | 380 | PrereqBonuses copper / tin ore or ingots | +2 prod, +1 culture, +10 percent military production, air poll 1; replaced by Tuning Foundry |
| BUILDING_HZ_CHURCH_BELL_TOWER | Church Bell Tower | REG | Bell Founding | 380 | - | +1 happy, +1 culture, preparedness 2; replaced by Chiming Tower |
| BUILDING_HZ_CURFEW_BELL | Curfew Bell | REG | Bell Founding | 380 | - | +1 gold, flammability -10 (once), crime -3 |
| BUILDING_HZ_BELLFOUNDERS_LOAM_YARD | Bellfounders' Loam Yard | REG | Bell Founding | 380 | - | +1 prod; production +25 percent for Church Bell Tower, Chiming Tower, City Carillon, +10 percent for Belfry of Bruges, Tsar Bell |
| BUILDING_HZ_CHIMING_TOWER | Chiming Tower | REG | Clock Chimes (62) | 380 | - | +2 gold, +2 culture, +1 happy, preparedness 2; replaces Church Bell Tower |
| BUILDING_HZ_CLOCK_JACK_HOUSE | Clock Jack House | REG | Clock Chimes | 380 | - | +1 happy, +1 gold, +1 culture, tourism 2 |
| BUILDING_HZ_BELFRY_OF_BRUGES | Belfry of Bruges | WW | Clock Chimes | 2280 | pop 6, PrereqOr Church Bell Tower / Chiming Tower | +4 gold, +3 culture, +10 percent gold, +2 happy, +1 trade route, Merchant 2, preparedness 5, tourism 3 (17.6 vs 15.3 = 1.15 x) |
| BUILDING_HZ_RINGING_CHAMBER | Ringing Chamber | REG | Change Ringing (79) | 580 | - | +3 culture, +1 happy |
| BUILDING_HZ_RINGERS_SOCIETY | Ringers' Society | REG | Change Ringing | 580 | - | +1 happy, +1 culture, Artist 2, crime -3 |
| BUILDING_HZ_CAPSTONE_CARILLON | Royal Carillon School | NW capstone | Change Ringing | 1160 | PrereqAmountBuildings 2 Clock Jack House + 2 Ringing Chamber, bForceNoPrereqScaling | every Chiming Tower and Ringing Chamber +1 culture (7.2 vs 7.1 = 1.02 x) |
| BUILDING_HZ_TUNING_FOUNDRY | Tuning Foundry | REG | Tuned Carillons (80) | 580 | PrereqBonuses copper / tin | +3 prod, +1 culture, +10 percent culture, +10 percent military production, air poll 1; replaces Bell Foundry |
| BUILDING_HZ_CITY_CARILLON | City Carillon | REG | Tuned Carillons | 580 | PrereqOr Church Bell Tower / Chiming Tower | +4 culture, +2 happy, tourism 2 |
| BUILDING_HZ_TSAR_BELL | Tsar Bell | WW | Tuned Carillons | 3480 | pop 8, PrereqOr Bell Foundry / Tuning Foundry | +8 culture, +10 percent culture, +3 happy, Artist 1, tourism 5, nuke immune (18.6 vs 14.2 = 1.31 x) |

Chains (ReplacementBuildings on the older building): Bell Foundry -> Tuning Foundry; Church Bell Tower -> Chiming
Tower. Gates naming them list the whole line. Capstone prerequisites are never replaced (Clock Jack House, Ringing
Chamber). Decision 12 dates: Belfry of Bruges (c. 1240-1487) Medieval tech; Tsar Bell (1733-37) Renaissance tech - no
re-home. Plan effects adapted: "defence warning (less surprise damage)" -> PROPERTY_HZ_PREPAREDNESS (round 8's
emergency property, live in C? batches); "+stability" -> happiness and crime -3; "bronze guns come cheaper" -> military
production percent; "cheaper bells and statues" -> production percent for this thread's bell buildings and wonders.
The Loam Yard names its own batch's Types only (no cross-batch reference).

Plan text corrected: the Hemony brothers did not tune "on the lathe" at Zutphen - they hollowed ridges from the inner
wall (Hemony page); lathe tuning is the later method (Bellfounding page). Tintinnalogia: the Stedman page gives 1668 in
its lead and "published in 1667" in its body; the text says 1668 as the plan does (minor, open).

## 2. Technologies (`techs_JL.tsv`)

| tech | advisor | flavours | quote |
|---|---|---|---|
| TECH_HZ_BELL_FOUNDING | ECONOMY | PRODUCTION 4, CULTURE 3, MILITARY 2 | Schiller, The Lay of the Bell (1799), Gutenberg 6796 translation (translator unnamed in the file; probably Bulwer-Lytton 1844, UNVERIFIED) |
| TECH_HZ_CLOCK_CHIMES | CULTURE | CULTURE 4, GOLD 3, SCIENCE 2 | prayer on the plaque in the Big Ben clock room (inscription epigraph) |
| TECH_HZ_CHANGE_RINGING | CULTURE | CULTURE 5, SCIENCE 3 | Dorothy L. Sayers, The Nine Tailors (1934) |
| TECH_HZ_TUNED_CARILLONS | CULTURE | CULTURE 6, GOLD 2 | Longfellow, "Carillon" (1845) |

## 3. Sources (fetched 2026-12-05 by this author; quotations checked verbatim)

- Schiller: https://www.gutenberg.org/cache/epub/6796/pg6796.txt ("THE LAY OF THE BELL ... Fast, in its prison-walls of
  earth, / Awaits the mould of baked clay. / Up, comrades, up, and aid the birth / The bell that shall be born to-day!")
- Sayers: https://en.wikiquote.org/wiki/Dorothy_L._Sayers (The Nine Tailors, 1934)
- Longfellow: https://www.gutenberg.org/cache/epub/1365/pg1365.txt ("THE BELFRY OF BRUGES AND OTHER POEMS / CARILLON")
- https://en.wikipedia.org/wiki/Westminster_Quarters : plaque prayer, 1793 Great St Mary's Cambridge, Jowett
- https://en.wikipedia.org/wiki/Belfry_of_Bruges : c. 1240, cloth industry, treasury / archives / fire lookout, fire
  1280, octagon 1483-87, spires burned 1493 and 1741, 83 m, carillon 16th c., carillonneur paid from 1604, 47 bells,
  UNESCO 1999 (belfries of Belgium and France); Longfellow lines
- https://en.wikipedia.org/wiki/Tsar_Bell : 201,924 kg, 6.14 x 6.6 m, Anna Ivanovna, Ivan and Mikhail Motorin 1733,
  cannon experience, 10 m pit, Ivan died Aug 1735, cast 25 Nov 1735, fire 29 May 1737, slab ~10.4-11.5 t, raised by
  Montferrand 1836, never rung
- https://en.wikipedia.org/wiki/Bellfounding : East Asia c. 2000 BC, Europe 4th-5th c., pits in churches, railways
  centralised foundries, gunmaking, 12th-c. method, core / cope, strickle boards, loam with straw and horse manure,
  false bell with wax lettering, iron rings and hemp, 80/20 copper-tin, metal reused, lathe tuning
- https://en.wikipedia.org/wiki/Carillon : 23 bells minimum, batons and pedals, automatic drum, about 50 standard;
  forestrike / voorslag, 3-7 bells by mid-15th c., Oudenaarde 1510; Van Eyck 1633 five overtones; Hemony Zutphen 1644,
  19 bells, 51 carillons; French Revolutionary Wars melted many into cannon; tuning forgotten; Simpson and Taylor
  1904; Denyn; UNESCO 56 belfries and Belgian carillon culture
- https://en.wikipedia.org/wiki/Hemony_brothers : born Levecourt, France; worked to Amsterdam; profile thickened,
  ridges hollowed from the inner wall; Wijnhuistoren Zutphen 1644-46
- https://en.wikipedia.org/wiki/Jef_Denyn : 1862-1941, engineer, 1881 took over, appointed 1887, school 1922, refugee in
  England in WWI
- https://en.wikipedia.org/wiki/Change_ringing : full-circle ringing early 17th c.; ringing chamber, sally; Chatteris
  peal board 1910, 5,040 changes in 2 h 49
- https://en.wikipedia.org/wiki/Fabian_Stedman : Tintinnalogia (1668, Duckworth), Campanalogia 1677, 53 methods, group
  theory, Scholars of Cheapside treasurer 1662, College Youths 1664, Master 1682
- https://en.wikipedia.org/wiki/Ancient_Society_of_College_Youths : founded 1637, City of London
- https://en.wikipedia.org/wiki/Curfew : couvre-feu, William the Conqueror's eight o'clock bell, ember cover, Galway,
  Kilkenny "from curfew to cockcrow"
- https://en.wikipedia.org/wiki/Striking_clock : earliest clocks struck without dials, canonical hours, tower clocks
- https://en.wikipedia.org/wiki/Jacquemart_(bellstriker) : Dijon 1383 Philip (Philippe II) of Burgundy, Zytglogge,
  Moors of Saint Mark's, steeplejacks' jacke, Wimborne Minster and Norwich clocks
- https://en.wikipedia.org/wiki/Church_bell : Angelus thrice a day, passing bell / knell / lych bell, demons

## 4. Art (`_work\art_JL.tsv`): 4 tech icons, 13 building icons, 3 splashes (2 WW + capstone).
