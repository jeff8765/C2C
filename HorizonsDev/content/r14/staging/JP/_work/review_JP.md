# Review of batch JP (the Pass) - r14-rev-t3, 2026-12-05

## Checks, before -> after
- Before: gen ok; names 0 clashes; validator `ERRORS: 0  WARNINGS: 0`; cost check 13 ok, 0 PRICE / WEAK, 1 CAPSTONE-LOW;
  `verify_r14t.py JP` `ERRORS 0  WARNINGS 0`.
- After: the same lines. CAPSTONE-LOW (Pass Road Administration, inclusive bar 12.8, value 7.4, ratio 0.58) is left to
  the decision-23 capstone pass.

## Against the plan
- 5 technologies = the 5 JP rows of `plan\techs_r14.tsv`, Types unchanged; homes at columns 46-179, none bGlobal.
  10 ordinary (one space), 2 WW, capstone: all present.
- Wonder dates (decision 12): Great St Bernard Hospice about 1050 on a Medieval tech, Semmering 1848-54 on an
  Industrial tech - both stay. Capstone (decision 17): a generic pass office of the carriage-road age (splash about
  1830) on Carriage Passes (Renaissance, col 80) - stays.

## Facts (pages in `_work\src`, read by me; plus pages I fetched)
- Confirmed: Strabo 4.6.6 wording (LacusCurtius = Loeb, Jones 1923); Great St Bernard (2,469 m, a few hundred metres
  from the Italian border, St Nicholas, church first named 1125, canons regular); Brenner carriage road 1777 under
  Maria Theresa; Simplon road 1801-05 by Ceard, closed October to late April, 1950 plan with avalanche shelters;
  Semmering (1848-54, some 20,000 workers, Ghega, 41 km, 460 m, 14 tunnels incl. 1,431 m, 16 viaducts, 100+ arch
  bridges); Hiten / Hagoromo 1990, JPL ballistic capture; ITN (Conley 1968, papers from 1997, Genesis).
- Quotes: four of five were second-hand (decision 20). Results:
  - Alpine Hospices (Percy Anecdotes): checked in the 1868 verbatim reprint (archive.org percyanecdotesco01perc): the
    original reads "for the space of twelve years" - wording corrected; the year 1823 dropped from the shown line
    (the series appeared 1820-23; the source column says 1820s).
  - Carriage Passes (Hyde 1935, from a Wikipedia footnote): could not be checked in a printing - REPLACED by Goethe,
    Italian Journey, September 1786 (the night drive down from the Brenner), translator A. J. W. Morrison, checked in
    the 1881 Bell edition (Project Gutenberg 53205): "The postilion fell asleep, and the horses set off at a quick trot
    down-hill, always taking the well-known route."
  - Alpine Tunnels (Michigan Argus): checked in the Ann Arbor District Library scan of 22 September 1871
    (aadl.org/node/289011): Wikipedia's wording ("if not the greatest") is wrong; the paper says "...is one of the
    greatest, perhaps the greatest engineering feat of the age". Corrected.
  - Low-Energy Transfers (Poincare): the French original is in Les Methodes nouvelles de la mecanique celeste vol. III
    (1899), sect. 397 - checked in archive.org lesmthodesnouv03poin; wikiquote's "1889 / three-body memoir" is wrong.
    Attribution corrected to "New Methods of Celestial Mechanics, 1899"; the English is A. Chenciner's 2013 translation
    as wikiquote prints it (the translator is named in the source column; the phrase matches "une sorte de treillis,
    de tissu, de reseau a mailles infiniment serrees" closely). Translator's own printing not seen: say so if the
    coordinator wants only fully primary English.

## Changes (all through `gen_jp.py`)
1. Decision 19: the Low-Energy Transfers pedia named five living scientists (Belbruno, Miller, Lo, Ross, McGehee).
   Rewritten: "In 1968 the mathematician Charles Conley (d. 1984) and a colleague", "two scientists of the Jet
   Propulsion Laboratory", "In a series of papers from 1997 on, trajectory designers". Notes section 2's last bullet is
   superseded.
2. The four quote fixes above (texts and `techs_JP.tsv` source column).
3. Art: three buttons shared a silhouette with a sibling - Alpine Hospices tech icon (stone hospice in snow, like the
   Pass Hospice and the wonder) -> lantern on a staff in snow; Alpine Tunnels tech icon (tunnel mouth, like the Tunnel
   Portal Works) -> drilling carriage at a rock face; Coaching Inn (coach on a zigzag road, like the Carriage Passes
   icon) -> inn front with sign and stable doors.

## Engine sense and balance
- `PrereqOrTerrain` (decision 19): the emitted block is `PrereqOrTerrain > PrereqTerrain > TerrainType +
  bPrereqTerrain`, TERRAIN_HILL / TERRAIN_PEAK, placed after PrereqTech / ObsoleteTech and before `iCost` - identical in
  shape and position to the live installed `BUILDING_HZ_QANAT_CHANNEL` (Horizons_TA) and the same shape as core
  BUILDING_PLANTATION_AGAVE / BUILDING_ANT_CATCHER (core places it variously, so order is not enforced); TERRAIN_HILL /
  PEAK are used 18 times in core Regular buildings. The bench still has to load it (as decision 19 says).
- Heal: `HealUnitCombatTypes` UNITCOMBAT_HEALS_AS_PEOPLE has the core Hospital's exact shape (5 / 10 against its 7).
- Space building (Transfer Planning Office): MapCategoryTypes exactly CISLUNAR + SOLAR_SYSTEM, cost ratings 1/1/1/1,
  iHurryCostModifier 10000, no food, no percent effects, iCost 9805 by the house rule at cost_col 128; R11-SPACE passes.
  Against live space harbours (Magsail Freight Office 3805: +3 production, +20 gold, +1 trade route; Spacefarers' Rest
  4145: +25 gold, +1 route) its +6 production, +18 gold, +4 research at more than twice the price is modest - fine.
- Chains: Road Cutting Gang + Muleteers' Guild -> Mountain Road Depot, Summit Shrine -> Pass Hospice, Mansio of the
  Pass -> Coaching Inn (ObsoletesToBuilding + ReplacementBuildings). Wonders and capstone gate only on buildings that
  never obsolete (Pass Hospice, Tunnel Portal Works, Mountain Road Depot). The Mansio of the Pass lists the live road
  line in `PrereqOrBuildings` as the live Mansio does. No lock-out found.
- Food (decision 22): Muleteers' "food brought in" became production and trade; allowed either way, left.
- Wonders above target, kept with reasons:
  - Great St Bernard Hospice 18.8 against 14.3 (1.31 x): its gate (pop 5, a Pass Hospice, so hills or peaks) keeps it
    out of most cities; a quarter of the model's value is the per-Pass-Hospice gold, which also needs hill cities.
    A player pays 2,136 hammers in the Medieval era for health, happiness, healing and a slow trickle of Prophet
    points - acceptable.
  - Semmering Railway 38.0 against 29.4 (1.29 x): pop 10 and a Tunnel Portal Works (hills) in the city; +8 production
    and +2 trade routes are the core of an Industrial production wonder of 5,220 hammers; the model's 6 points for the
    per-Portal-Works gold assume ten hill cities, which few empires have. Acceptable; trimming to 1.0 x would make it
    weaker than its own gate deserves.

## Open
- Capstone 0.58 of the inclusive bar: the decision-23 pass.
- Poincare English wording rests on wikiquote's copy of the named translator (see above).
