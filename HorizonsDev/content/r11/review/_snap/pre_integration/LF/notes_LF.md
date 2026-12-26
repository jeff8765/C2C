# Batch LF - the Frost (round 11 "Grandeur", thread of cold)

Author `r11-lf`, 2026-11-28. Generator `_work\gen_lf.py` (one table; every XML / tsv / json file is written from it),
checker `_work\verify_lf.py`, fact check `_work\factcheck_LF.md`. Run from `HZ`:

    python staging\LF\_work\gen_lf.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\LF\_work\verify_lf.py     quotas, prices, values, space caps, unit window, role scan, texts, sources
    python tools\validate_r11.py staging\LF  ERRORS: 0
    python tools\names_r11.py --batch LF     0 clashes

STATUS 2026-11-28 06:45: complete and PROVISIONAL. verify_lf 0 problems; validate_r11 ERRORS: 0 (17 warnings, all
"iCost not checked / only in the draft" for the six technologies the plan does not hold yet); names 0 clashes.

REVIEW 2026-11-28 (r11-rev-t6, on the FINAL plan): see `_workeview_LF.md` - it supersedes this file where they
differ. In short: Cryogenic Depots and Induced Torpor were DROPPED by the plan (their texts and rows are gone); the
Cryocooler Plant and the Cold Trap Cryostore moved to Laser Cooling (they wait for the first space cities), the
Therapeutic Hypothermia Unit to Cryopreservation (+2 health); Launch Complex 39 Hydrogen Sphere, Torpor Ward and the
Ice Ship (6-column window) are DROPPED; the capstone was trimmed to the capstone rule (14.4 against 14.7) and got
`bForceNoPrereqScaling`; Madras lost its player-wide happiness line; Artificial Cold lost its `iHappiness:1`. Now:
5 technologies, 8 ordinary buildings (2 space), 3 World Wonders, 1 capstone, no unit. The table and unit section below
describe the author's version.

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` held ONE LF row when this batch was written: Artificial Cold (RENAISSANCE, new column 70,
cost_col 57, OR Chemistry, required by Thermodynamics). The other six take the draft row and a PROVISIONAL cost_col
(the middle cost_col of the live technologies of the draft era: Industrial 67, Atomic 79, Information 92, Nanotech
105, Transhuman 115). No `spare` row of LF (Ice Houses, Superfluidity) was placed; `weave\plan_by_thread_r11.tsv`
did not exist. When the plan is complete: re-run the generator (prices follow), re-run the verifier (the Ice Ship's
window switches from the draft window 81-84 to the plan column), and read the strategy texts - they name only this
thread's own buildings, never a neighbour technology (thread note 3). If a technology is dropped, the generator stops;
move its buildings to the nearest LF technology and delete its TECHS entry.

## What I made

Two of seven technologies carry a whitelist effect: Artificial Cold `iHappiness:1`, Ice Trade `iHealth:1`.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Sorbet House | BUILDING_HZ_SORBET_HOUSE | REG | Artificial Cold | +1 happiness, +2 gold, +1 culture; Icehouse / Modern Warehouse / Cold Store |
| Ice Warehouse | BUILDING_HZ_ICE_WAREHOUSE | REG | Ice Trade | +1 health, +1 happiness, iFoodKept 8, disease -4 |
| Ice House of Madras | BUILDING_HZ_ICE_HOUSE_OF_MADRAS | WW | Ice Trade | +6 gold, +4 culture (doubles), +3 happiness, +3 health, +1 trade route, every Ice Warehouse +1 happiness, disease -10, Great Merchant 2; pop 8, coast, Ice Warehouse |
| Air Separation Plant | BUILDING_HZ_AIR_SEPARATION_PLANT | REG | Gas Liquefaction | +3 production, +1 health; Factory |
| Kamerlingh Onnes Laboratory | BUILDING_HZ_KAMERLINGH_ONNES_LABORATORY | WW | Gas Liquefaction | +16 research, +10 percent research, +3 culture (doubles), 2 scientists, education +15, Great Scientist 3; pop 10, University, Air Separation Plant |
| International Association of Refrigeration | BUILDING_HZ_CAPSTONE_FROST | NW capstone | Gas Liquefaction | every Sorbet House +1 happiness, every Ice Warehouse +3 gold, every Air Separation Plant +2 gold +3 research; +5/+5/+3 gold/research/culture, iFoodKept 10, education +10, Great Engineer 2, tradition FROST; needs 3 Sorbet Houses, 2 Ice Warehouses, 2 Air Separation Plants |
| Cryobank | BUILDING_HZ_CRYOBANK | REG | Cryopreservation | +2 health, +3 research, disease -6; Hospital chain |
| Frozen Zoo | BUILDING_HZ_FROZEN_ZOO | WW | Cryopreservation | +14 research, +10 percent research, +4 culture (doubles), +2 health, +2 happiness, education +10, Great Scientist 3; pop 12, Cryobank, Zoo |
| Atom Trapping Laboratory | BUILDING_HZ_ATOM_TRAPPING_LABORATORY | REG | Laser Cooling | +8 research, 1 scientist slot, education +5; Laboratory |
| Cryocooler Plant | BUILDING_HZ_CRYOCOOLER_PLANT | REG orbital | Cryogenic Depots | +6 production, +10 research |
| Cold Trap Cryostore | BUILDING_HZ_COLD_TRAP_CRYOSTORE | REG LUNAR | Cryogenic Depots | +5 production, +8 gold, +4 research; Lunar Base |
| Launch Complex 39 Hydrogen Sphere | BUILDING_HZ_LAUNCH_COMPLEX_39_HYDROGEN_SPHERE | WW | Cryogenic Depots | +12 production, +10 gold, +10 research, +3 culture (doubles), +25 percent space production, Great Engineer 3; pop 14, Commercial Spaceport |
| Therapeutic Hypothermia Unit | BUILDING_HZ_THERAPEUTIC_HYPOTHERMIA_UNIT | REG | Induced Torpor | +3 health, +1 happiness, disease -10; Hospital chain |
| Torpor Ward | BUILDING_HZ_TORPOR_WARD | REG orbital | Induced Torpor | +3 health, +2 happiness, +12 gold |
| Ice Ship | UNIT_HZ_ICE_SHIP | unit (merchant ship) | Ice Trade | clone of UNIT_CLIPPER_MERCHANT: iBaseTrade 85 -> 125, Ice Warehouse needed, 3 per player; upgrades to Liberty Merchant |

Counts: ordinary 9 (T + 2: 6 Earth, 2 orbital, 1 lunar), World Wonders 4 (= round(7 / 2), on four different
technologies), National Wonder 1 (the capstone), units 1. By era: Renaissance 1, Industrial 5 + unit, Atomic 2,
Information 1, Nanotech 3, Transhuman 2. Nothing obsoletes (no XR folding needed). Nothing adds population or food.

Values (verify_lf, `wonder_rebalance.value()` against `content\balance\era_targets.tsv`): Ice House of Madras 62.5
(need 26.0), Kamerlingh Onnes Laboratory 37.0 (26.0), Frozen Zoo 56.7 (40.2), LC-39 Hydrogen Sphere 54.1 (39.1),
capstone 83.6 (need 1.5 x median x investment 6,165 = 52.1). The model does not value PropertyManipulators or
`iSpaceProductionModifier`. Madras sits at about 2.4 x the Industrial median, inside the core's upper quartile (17.4
per 1,000 = 80); its trade route is local (`iTradeRoutes` on the wonder's own city), not empire-wide.

Space caps (ROUND9_GUIDE 5, by hand in verify_lf): Cryocooler Plant (Nanotech) commerce 10 / 40, production 6 / 10,
happiness + health 0 / 4, no percent; Cold Trap Cryostore (Nanotech, LUNAR, needs the live Lunar Base as the live
lunar buildings `FB4_LUNAR_OXYGEN_WORKS` and `HZ_POLAR_ICE_MINE` do) 12 / 40, 5 / 10, 0 / 4; Torpor Ward
(Transhuman) 12 / 60, 0 / 15, 5 / 5 (at the cap). No food, no per-citizen tags, hurry 10000, conquest 66.

## The unit

Ice Ship: deep copy of `UNIT_CLIPPER_MERCHANT` (base entry in `U_Sea_CIV4UnitInfos.xml`; the zDepend merges of MB / MC
that add the Packet Ship and the Tramp Steamer to the Clipper are not copied). Edit list: Type, texts (Help added),
PrereqTech Ice Trade, iCost = median unit cost at the cost_col (650 provisional), iBaseTrade 85 -> 125 (the draft
and the scout name an "Ice Clipper"; a cargo of ice sold at a large profit in a hot port, see the Tudor sources), a
PrereqOrBuildings Ice Warehouse (schema position before PrereqTech, after the clone's PrereqAndBuildings Shipwright),
iMaxPlayerInstances 3 kept, ObsoleteTech Submarine Warfare kept, UnitUpgrades Liberty Merchant kept, art define =
the Clipper's model with an own button. Window (decision 10): Ice Trade lies between Food Preservation (new 80) and
Refrigeration (new 85), so 81-84; Liberty Merchant at Submarine Warfare (new 99): 15-18 columns. Gate check
(decision 7.4): the Liberty Merchant needs Iron Wares (BonusType) and Oil (PrereqBonuses), the Ice Ship neither -
in a city without them the Liberty Merchant is not "available" and the Ice Ship stays trainable longer (harmless).
Role scan: DefaultUnitAI EXPLORE_SEA = EXPLORE_SEA, Combat TRADE = TRADE, no property loss, EARTH = EARTH, no lost
UnitAI. Not taken: the Tramp Steamer (MC, new 80) as an upgrade target - it arrives before Ice Trade and would hide
the ship at once. The Ice Ship (125) out-trades the Tramp Steamer (110) of the same years but is capped at three.
`UNIT_HZ_ICE_SHIP` is not in `units\UNITS_PLAN_R11.tsv`; UR holds no icebreaker or ice ship.

## Decisions and doubts

- No re-homes (`rehome_LF.tsv` is empty): the live Icehouse sits at Masonry (column 24, decision 3); Ice Cream
  Parlor, Meat Packing, Ice Rink belong to Refrigeration and stay; Cryonics' own content stays on Cryonics.
- Live neighbours read side by side: Cryonics' pedia is a general text on cryogenics (permanent gases, the Kelvin
  scale, liquid nitrogen); Gas Liquefaction tells the HISTORY of the race to liquefy those gases (Faraday to Onnes),
  so the two complement each other. Refrigeration's pedia is generic (ice machines of the 1850s, home refrigerators,
  air conditioning); Ice Trade ends where machines began (Gorrie, Harrison) without retelling them. The Hearth's Cold
  Chain (Mort, Dunedin, Birdseye) and the Home's Air Conditioning (Carrier) are not touched.
- Existing pack content left alone (names_r11 search): Orbital Propellant Depot (CV), Zero-Boil-Off Depot (BZ),
  Lunar Water Depot (BZ), Polar Crater Ice Mine (RS), Torpor Research Laboratory (BL), Ultracold Atom Laboratory
  (BL), Embryo Cryobank (DV), The Sleepers' Trust (BY), The Lunar Ark (AO), Suspended Animation Team (MD unit),
  Svalbard Global Seed Vault (core). The Frost's space buildings are therefore the cold-KEEPING side: a cryocooler
  plant, a store in a lunar cold trap, a torpor ward.
- The capstone's PrereqAmountBuildings scales with map size (no `bForceNoPrereqScaling`, as RD); on the player's
  Giant map the reviewer may want `bForceNoPrereqScaling 1`.
- Antarctic station (McMurdo type): not taken; it belongs to the Quest thread's spare Antarctic Science (draft row
  RQ) - whoever stages first keeps it; LF does not want it.
- The LC-39 Hydrogen Sphere: capacities were taken OUT of the text (not verifiable today); the NASA ground
  demonstration of zero-loss storage (2010s) and the new sphere at pad 39B using it are from memory: VERIFY.

## For other batches

- Map resources (WM): an Ice resource on frozen lakes / tundra coasts (Ice Trade) and an Industrial Gases resource
  (Gas Liquefaction) - the scout's ideas; the Ice Warehouse / Air Separation Plant could then take them as
  BonusType gates.
- Corporations (JC): a historical ice-trading company named generically ("Ice Trading Company").
- Projects (JB): a cryobank network on Cryopreservation.
- Stories (EA-EC): "Ice for Calcutta" - the Tuscany's voyage of 1833 (180 tons out, 100 tons arrived).
- Promotions: the tradition FROST of NA (+10 percent attack on taiga, tundra, permafrost and ice) fits.

## Sources

Fetched 2026-11-28 (Wikipedia raw wikitext via curl, `action=raw`; the page-fetch helper agents returned no reports
today). Each line: item - claims - source.

- Artificial Cold (technology) - salt makes ice colder noted in the 16th century, sorbets and ice creams made with it
  by the late 17th: en.wikipedia "Ice cream"; Boyle 1665 New Experiments and Observations touching Cold: "Robert
  Boyle" (works list), "Absolute zero", "Low-temperature technology timeline"; Fahrenheit 1724 scale, zero = brine of
  water, ice and ammonium chloride: "Fahrenheit", timeline; Cullen 1755 ether under a pump, 1756 first documented
  public demonstration: "Refrigeration", timeline, "William Cullen" (which gives an account of 1748 and the 1756
  demonstration - the text does not depend on the disputed year beyond the timeline's 1755); Joseph Black, pupil of
  Cullen, latent heat: "Joseph Black". Quote: Boyle's title (epigraph).
- Ice Trade (technology) - Tudor 1806 Martinique (brig Favorite, 10 February 1806), Wyeth's horse-drawn blade, the
  Tuscany (12 May 1833, 180 tons, September 1833, 100 tons), regular exports to Calcutta, Madras, Bombay from 1835:
  "Frederic Tudor"; Norway after 1870 to England and Germany: "Ice trade"; Wyeth 1820s at Fresh Pond: "Nathaniel
  Jarvis Wyeth"; Gorrie patent 6 May 1851, cooling sickrooms, yellow fever: "John Gorrie", timeline; Harrison Geelong
  1854 / patent 1856: "James Harrison (engineer)", timeline. Quote: Thoreau, Walden, "The Pond in Winter" - the
  sentence is quoted in en.wikipedia "Walden Pond" (search snippet "...of Charleston and New Orleans, of Madras and
  Bombay and Calcutta, drink at my well"); its opening words "Thus it appears that the sweltering inhabitants" are
  from memory of the book - VERIFY.
- Gas Liquefaction (technology) - Faraday 1823 chlorine, Andrews 1869 critical point: timeline; 1877 Cailletet and
  Pictet first droplets, 1883 Wroblewski and Olszewski first measurable liquid oxygen: "Liquid oxygen"; Dewar flask
  about 1892, liquid hydrogen 1898: "James Dewar"; Linde liquid air 1895, oxygen / nitrogen by distillation from
  1901, industrial 1902: "Carl von Linde", "Air separation"; Claude system 1902: "Georges Claude"; oxy-acetylene torch
  1903: "Carl von Linde"; Onnes helium 10 July 1908, mercury 1911: "Heike Kamerlingh Onnes". Quote: nl.wikipedia
  "Heike Kamerlingh Onnes" - "Door meten tot weten", inaugural lecture of 11 November 1882.
- Cryopreservation (technology) - Polge, Smith, Parkes, Nature 164 (1949) 666; Polge's chicks 1950 and cattle two
  years later: "Christopher Polge"; first baby from a frozen embryo 1984: "Embryo cryopreservation". Quote: the paper's
  title (epigraph).
- Laser Cooling (technology) - proposals 1975 Hansch and Schawlow, Wineland and Dehmelt; 1978 NIST magnesium ions;
  Chu, Ashkin, Bjorkholm, Bell Labs 1985, six beams, optical molasses about 0.24 mK; 1997 Nobel: "Laser cooling";
  first BEC 5 June 1995 Cornell and Wieman, Boulder, rubidium, Nobel 2001 with Ketterle: "Bose-Einstein condensate".
  Quote: Hansch and Schawlow, "Cooling of gases by laser radiation", Optics Communications 13 (1) 68 (1975), as cited
  in en.wikipedia "Optical molasses" and "Doppler cooling".
- Cryogenic Depots (technology) - boil-off, passive depot = stretched tanks + insulation + sunshield, 2024 propellant
  transfer between tanks in orbit: en.wikipedia "Orbital propellant depot"; the NASA ground demonstration at Kennedy
  (2010s) from memory - VERIFY. Quote: Sloop, "Liquid hydrogen as a propulsion fuel, 1945-1959", NASA History
  Program, as cited in en.wikipedia "Timeline of hydrogen technologies" / "U-1 (semi-trailer)".
- Induced Torpor (technology) - two trials of 2002, about 33 degrees C, newborn cooling: "Targeted temperature
  management"; the quoted title: Bernard et al., NEJM 346 (21 February 2002) 557-563, as cited in "Targeted
  temperature management"; "Torpor Inducing Transfer Habitat for Human Stasis to Mars", NASA Innovative Advanced
  Concepts Phase I award 2013: en.wikipedia "SpaceWorks Enterprises" (the ESA studies named in the draft were left
  out: not verifiable today).
- Sorbet House - 16th-century Paris court cooling wine with ice and snow, ice and salt, late 17th century: "Ice
  cream"; Latini steward to Don Stefano Carillo Salcedo, first minister to the Spanish viceroy of Naples, vol. II 1694
  sorbetti: "Antonio Latini", "Sorbet" ("fine consistency of sugar and snow"); Procopio 1686 ice-cream cafe, 250 Paris
  cafes in 50 years: "Ice cream", "Cafe Procope" (opened 1686 by the Sicilian chef Procopio Cuto).
- Ice Warehouse - sawdust packing: "Frederic Tudor"; ice houses of up to 250,000 tons, two million tons in store in
  1855: "Ice trade"; construction details (double walls, drains, hay) are the general description of ice houses.
- Ice House of Madras - built 1842 by Tudor facing the Bay of Bengal; 1880 business collapsed, sold to Biligiri
  Iyengar, advocate of the Madras High Court, renamed Castle Kernan after a friend and judge; Vivekananda 6-14
  February 1897; maintained by the Ramakrishna Math, exhibition: "Vivekanandar Illam"; three pence a pound: "Ice
  trade".
- Air Separation Plant - Linde 1895 / 1902, Claude 1902: as above; basic oxygen steelmaking commercialised 1952-53:
  "Basic oxygen steelmaking"; argon lamps, nitrogen blanketing: general.
- Kamerlingh Onnes Laboratory - professor at Leiden 1882, helium 10 July 1908, mercury 4.2 K in 1911, Nobel 1913 "for
  his investigations on the properties of matter at low temperatures", instruments in the Boerhaave Museum, the
  helium apparatus in the lobby of the physics department: "Heike Kamerlingh Onnes".
- International Association of Refrigeration - congress 5-10 October 1908, Sorbonne, over 5,000 participants;
  association 25 January 1909, delegates of 35 countries; reorganised 21 June 1920 as the International Institute of
  Refrigeration; congress every four years: "International Institute of Refrigeration".
- Cryobank - liquid nitrogen at minus 196 C; banks of bull semen in the 1950s (Polge); general.
- Frozen Zoo - founded by Kurt Benirschke at the San Diego Zoo (1972 in "Frozen zoo", 1975 in "Kurt Benirschke": the
  text says "the 1970s"); 11,500 samples from over 1,300 species and subspecies; Przewalski's horse clone born 2020
  from the cells of the stallion Kuporovic (died 1998), named Kurt; black-footed ferret: "Frozen zoo".
- Atom Trapping Laboratory - magneto-optical trap 1987 (Raab, Prentiss, Cable, Chu, Pritchard): "Magneto-optical
  trap", "Laser cooling".
- Cryocooler Plant - MIRI of the James Webb Space Telescope cooled by a pulse-tube / Joule-Thomson cryocooler to 7 K:
  "Mid-Infrared Instrument".
- Cold Trap Cryostore - permanently shadowed craters keep water ice for billions of years: "Cabeus (crater)"; LCROSS
  Centaur impact 9 October 2009: "LCROSS"; plume with nearly 5 percent water: "Lunar south pole".
- Launch Complex 39 Hydrogen Sphere - large cryogenic tanks near the pads stored LH2 and LOX for the Saturn V upper
  stages; hydrogen vented to a flare stack during shuttle fuelling: "Kennedy Space Center Launch Complex 39"; the LH2
  tanks are among the structures left from the shuttle era: "...Launch Complex 39B"; minus 253 C = the boiling point
  of hydrogen; the zero-loss demonstration and the new 39B sphere: from memory - VERIFY.
- Therapeutic Hypothermia Unit - two trials 2002, about 33 C, neonatal encephalopathy: "Targeted temperature
  management".
- Torpor Ward - torpor as reduced metabolism: "Torpor"; the NASA NIAC study of 2013: "SpaceWorks Enterprises".
- Ice Ship - Favorite 1806, Tuscany 1833, 180 / 100 tons, three pence a pound, regular sailings from 1835: "Frederic
  Tudor", "Ice trade".
