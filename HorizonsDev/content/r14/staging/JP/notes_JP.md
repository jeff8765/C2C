# Batch JP - "the Pass" (round 14 thread: mountain roads and passes) - notes

Author `r14-th3`, 2026-12-05. Generator `_work\gen_jp.py` (ONE table; writes through `_work\emit_r14t.py`, shared form
with JI; never hand-edit the XML). Own checker `_work\verify_r14t.py JP`. Source pages (fetched 2026-12-05) in
`_work\src\` (`_work\fetch2.py`).

## 1. The list

Technologies (texts only; rows are the plan's): TECH_HZ_PASS_ROADS (Classical, col 46, cost_col 40),
TECH_HZ_ALPINE_HOSPICES (Medieval, col 55, cost_col 47), TECH_HZ_CARRIAGE_PASSES (Renaissance, col 80, cost_col 60),
TECH_HZ_ALPINE_TUNNELS (Industrial, col 99, cost_col 70), TECH_HZ_LOW_ENERGY_TRANSFERS (Stellar, col 179, cost_col 128).
No tech effects.

| Type | name | kind | tech | iCost | gates | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_ROAD_CUTTING_GANG | Road Cutting Gang | REG | Pass Roads | 280 | hills / peaks nearby | +2 production; obsolete at Carriage Passes into the Mountain Road Depot |
| BUILDING_HZ_SUMMIT_SHRINE | Summit Shrine | REG | Pass Roads | 280 | hills / peaks | +1 gold, +2 culture, tourism 1; obsolete at Alpine Hospices into the Pass Hospice |
| BUILDING_HZ_MANSIO_OF_THE_PASS | Mansio of the Pass | REG | Pass Roads | 280 | hills / peaks; Roads / Paved / Asphalt Roads | +1 gold, +10 percent trade route yield; obsolete at Carriage Passes into the Coaching Inn |
| BUILDING_HZ_PASS_HOSPICE | Pass Hospice | REG | Alpine Hospices | 356 | hills / peaks | +1 gold, +1 health, heal +5 (HEALS_AS_PEOPLE), tourism 1 |
| BUILDING_HZ_MULETEERS_GUILD | Muleteers' Guild | REG | Alpine Hospices | 356 | Donkeys or Horses | +1 production, +2 gold, +5 percent trade route yield; obsolete at Carriage Passes into the Mountain Road Depot |
| BUILDING_HZ_RESCUE_DOG_KENNEL | Rescue Dog Kennel | REG | Alpine Hospices | 356 | Pass Hospice | +1 health, +1 happiness |
| BUILDING_HZ_GREAT_ST_BERNARD_HOSPICE | Great St Bernard Hospice | WW | Alpine Hospices | 2136 | pop 5; Pass Hospice | +2 gold, +3 culture, +2 happy, +2 health, heal +10, every Pass Hospice +1 gold, GP Prophet 1, tourism 3 |
| BUILDING_HZ_COACHING_INN_OF_THE_PASS | Coaching Inn of the Pass | REG | Carriage Passes | 580 | hills / peaks | +3 gold, +10 percent trade route yield, tourism 3 |
| BUILDING_HZ_MOUNTAIN_ROAD_DEPOT | Mountain Road Depot | REG | Carriage Passes | 580 | hills / peaks | +2 production, +1 trade route |
| BUILDING_HZ_CAPSTONE_PASS | Pass Road Administration | NW (capstone) | Carriage Passes | 1160 | 2 Pass Hospices + 2 Mountain Road Depots, bForceNoPrereqScaling | every Mountain Road Depot +1 gold; +2 gold, +1 research |
| BUILDING_HZ_TUNNEL_PORTAL_WORKS | Tunnel Portal Works | REG | Alpine Tunnels | 870 | hills / peaks | +3 production, +2 gold, +10 percent trade route yield, air pollution 1 |
| BUILDING_HZ_SEMMERING_RAILWAY | Semmering Railway | WW | Alpine Tunnels | 5220 | pop 10; Tunnel Portal Works | +8 production, +6 gold, +4 culture, +2 trade routes, every Tunnel Portal Works +1 gold, GP Engineer 3, tourism 4 |
| BUILDING_HZ_TRANSFER_PLANNING_OFFICE | Transfer Planning Office | REG, space (CISLUNAR + SOLAR_SYSTEM) | Low-Energy Transfers | 9805 | - | +6 production, +18 gold, +4 research |

All 13 names claimed for JP (13 free, 0 clashes).

## 2. Numbers and decisions

- `cost_r14.py check`: 13 ok, 0 PRICE / WEAK. Great St Bernard Hospice 18.8 against 14.3 (1.31 x), Semmering Railway
  38.0 against 29.4 (1.29 x); capstone 7.4 against 7.1 (rule within 4 percent; ordinary prerequisites that never
  obsolete). Validator `ERRORS: 0  WARNINGS: 0` (the space building passes R11-SPACE / round 9's Stellar caps).
- Chains inside the thread (ObsoleteTech = the successor's technology, ObsoletesToBuilding + ReplacementBuildings =
  the successor): Road Cutting Gang and Muleteers' Guild -> Mountain Road Depot; Summit Shrine -> Pass Hospice; Mansio
  of the Pass -> Coaching Inn of the Pass. The live Mansio (BUILDING_HZ_MANSIO, Geography) is NOT chained in: it
  already retires into Paved Roads; the Mansio of the Pass needs the same live road line in `PrereqOrBuildings`
  (Roads, Paved Roads, Asphalt Roads - the form of the live Mansio and Pilgrim Hospice).
- Mountain gate = `PrereqOrTerrain` hills or peaks (vicinity, construction only; the core Observatory's form). The
  emitter writes it after PrereqBonuses: the tag is used by 450 live buildings but is not in the BuildingInfo list of
  the schema file (the loader reads it by name).
- Plan phrases changed for cause: "cheaper roads on hills" (Road Cutting Gang) - the only road-speed tag,
  `iWorkerSpeedModifier`, is player-wide (PRIMER 4.1), so production instead; "+food brought in" (Muleteers) - no food
  gifts (brief), so production and trade instead; "movement on peaks" (Depot) - no such building tag, so a trade
  route; "fewer losses to cold" (Kennel) - health and happiness; healing = `HealUnitCombatTypes`
  UNITCOMBAT_HEALS_AS_PEOPLE as the core Hospital (5 for the hospice, 10 for the wonder; the Hospital gives 7).
- Transfer Planning Office is a space building (the thread's last technology is Stellar, where cities are in space);
  "-cost of interplanetary supply" has no tag, so gold, production and research. Pedia 90 words (space window).
- Plan facts corrected by the fetched pages: Brenner carriage road 1777 (Maria Theresa), not 1772; Col de Tende 1788
  could not be confirmed (the page has nothing on its carriage road) and is not used; the Great St Bernard hospice
  "c. 1050" (founded 1049 per the pass page) kept as "around 1050".
- Wonder dates against decision 12: Great St Bernard c. 1050 at a Medieval tech; Semmering 1848-54 at an Industrial
  tech - both on their thread technologies.
- Living persons named in the Low-Energy Transfers text as the scientists of record (public, not private): Edward
  Belbruno, James Miller, Martin Lo, Shane Ross, Richard McGehee. No company names.

## 3. Coordinator

- Nothing to decide.

## 4. Sources (fetched 2026-12-05; files in `_work\src`)

- TECH_HZ_PASS_ROADS: Wikipedia "Via Claudia Augusta" (15 BC Drusus, AD 46-47 Claudius, route, posting stations,
  Brenner 2nd century), "Great St Bernard Pass" (Bronze Age, 390 BC, AD 43 road with mansio and temple of Jupiter),
  "Roman roads" (gradients 15-20 percent in mountains, Via delle Gallie cut in rock). Quote: Strabo 4.6.6, Loeb
  trans., LacusCurtius (`src\strabo_geography_4_6_lacuscurtius.html`).
- TECH_HZ_ALPINE_HOSPICES: "Great St Bernard Hospice" (Bourg-Saint-Pierre 9th c., Saracens c. 940, Bernard of Menthon
  c. 1050, canons regular, 2,469 m, dogs 1660s-70s, 1690 paintings), "Simplon Pass" (hospice owned by the canons).
  Quote: The Percy Anecdotes (1823) as quoted on the "Great St Bernard Hospice" page.
- TECH_HZ_CARRIAGE_PASSES: "Brenner Pass" (carriage road 1777, Maria Theresa; lowest altitude), "Simplon Pass"
  (Simplon road 1801-1805, Nicolas Ceard, Napoleon). Quote: W. W. Hyde, Roman Alpine Routes (1935) p. 194, quoted in
  the notes of the "Brenner Pass" page.
- TECH_HZ_ALPINE_TUNNELS: "Semmering railway" (1848-54, Ghega, 14 tunnels, 16 viaducts), "Frejus Rail Tunnel" (1857,
  Sommeiller, twice the length, ten drills in a frame, compressed air from stream-driven compressors, opened 17
  September 1871; the Michigan Argus quote), "Gotthard Rail Tunnel" (15 km, 1871, Louis Favre, first large-scale
  dynamite, breakthrough 29 February 1880, 1882; deaths).
- TECH_HZ_LOW_ENERGY_TRANSFERS: "Interplanetary Transport Network" (Poincare 1890s, Conley and McGehee 1968, Hiten,
  Lo and Ross from 1997, Genesis), "Low-energy transfer", "Hiten (spacecraft)" (1990 launch, Hagoromo failure,
  Belbruno and Miller ballistic capture), "Genesis (spacecraft)". Quote: en.wikiquote.org "Henri Poincare"
  (Chenciner's translation, chap. XXXIII sect. 397).
- BUILDING_HZ_ROAD_CUTTING_GANG: "Roman roads" (Via delle Gallie cut into the rock slope).
- BUILDING_HZ_SUMMIT_SHRINE: "Great St Bernard Pass" (temple of Jupiter Poeninus, Pennine name, coins and votive
  tablets, cross on the Plan de Jupiter).
- BUILDING_HZ_MANSIO_OF_THE_PASS: "Mansio" (official stopping place, passport, growth of settlements), "Great St
  Bernard Pass" (mansio at the top under Claudius).
- BUILDING_HZ_PASS_HOSPICE: "Great St Bernard Hospice", "Simplon Pass" (general description of a hospice).
- BUILDING_HZ_MULETEERS_GUILD: "Muleteer" (pack animals, etymology from French muletier / mulet, arriero), "Mule
  train".
- BUILDING_HZ_RESCUE_DOG_KENNEL: "Great St Bernard Hospice", "St. Bernard (dog)" (1707 first record, learning from
  older dogs, Barry forty lives in twelve years, body in the Natural History Museum of Bern).
- BUILDING_HZ_GREAT_ST_BERNARD_HOSPICE: "Great St Bernard Hospice" (2,469 m, Bernard of Menthon, St Nicholas, 1125),
  "Great St Bernard Pass" (Martigny - Aosta, buildings of 1560 and 1898, Napoleon 1800).
- BUILDING_HZ_COACHING_INN_OF_THE_PASS: "Semmering railway" (tourism of the pass region), general description.
- BUILDING_HZ_MOUNTAIN_ROAD_DEPOT: "Simplon Pass" (avalanche galleries), "Avalanche" (snow sheds), general.
- BUILDING_HZ_CAPSTONE_PASS: "Simplon Pass" (passes closed October to late April; 1950 cantonal plan with avalanche
  galleries for year-round opening).
- BUILDING_HZ_TUNNEL_PORTAL_WORKS: "Frejus Rail Tunnel" (compressors driven by streams, compressed air in iron pipes),
  "Gotthard Rail Tunnel" (dynamite).
- BUILDING_HZ_SEMMERING_RAILWAY: "Semmering railway" (Gloggnitz - Muerzzuschlag, 1848-54, 20,000 workers, Ghega, 41
  km, 460 m, 14 tunnels incl. 1,431 m summit tunnel, 16 viaducts, 100+ arch bridges, new surveying and locomotives,
  tourism, UNESCO 1998), "Carl von Ghega".
- BUILDING_HZ_TRANSFER_PLANNING_OFFICE: "Interplanetary Transport Network", "Low-energy transfer" (sober
  extrapolation of real trajectory design).
