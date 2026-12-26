# Batch ZI - round 14 "Cavalcade", Part II infill F1 (r14-infill-a, 2026-12-05)

16 ordinary Earth buildings on thin LIVE pack technologies, columns 40-60 (Classical end to Renaissance). Plan rows:
`plan\infill_r14.tsv` code F1 (decision 10: F1 = ZI). Files: `Modules\Horizons\Horizons_ZI_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZI_CIV4GameText.xml`, `_work\art_ZI.tsv` - all written by `_work\gen_zi.py`
(writer `_work\emit_infill.py`, identical copy in each of my batches). Checks: `validate_r14.py` ERRORS 0 WARNINGS 0;
`cost_r14.py check` 0 PRICE/WEAK; `names_r14.py --batch ZI` 0 clashes; own verifier `_work\verify_infill.py ZI` 0 FAIL
(every plan row staged, tech = plan tech, live, enabled, not bGlobal, column >= 40, iCost = house price, texts, art).
Helpers (read only, no data): `nb.py` (neighbour printer: live ordinary buildings on a tech / same column, like
`content\r3\showb.py`), `fetch.py` (Wikipedia extracts into `_work\src\`), `ex.py` (sentence excerpts), `names_all.py`.

## 1. The list (all names claimed for ZI with names_r14.py --mine)

| Type | name | tech (live col, price) | gates | effects |
|---|---|---|---|---|
| BUILDING_HZ_ARMILLARY_WORKSHOP | Armillary Workshop | STAR_CATALOGUES (40, 243) | Bronze or Brass Wares | +2 research +1 culture, education 2 |
| BUILDING_HZ_BUREAU_OF_HISTORIOGRAPHY | Bureau of Historiography | HISTORIOGRAPHY (40, 243) | - | +3 culture -1 gold, Great Artist 1, education 2 |
| BUILDING_HZ_ROBING_ROOM | Robing Room | COURT_CEREMONIAL (45, 280) | Palace in city | +1 happy +3 culture, tourism 1 |
| BUILDING_HZ_CLEPSYDRA_TOWER | Clepsydra Tower | AUTOMATA (45, 280) | Market line | +2 gold +1 research, education 1 |
| BUILDING_HZ_FABRI_HALL | Fabri Hall | COLLEGIA (45, 280) | - | +2 production +1 gold, flammability -5 once, crime -2 |
| BUILDING_HZ_BRONZE_MIRROR_FOUNDRY | Bronze Mirror Foundry | CATOPTRICS (45, 280) | Bronze Wares | +2 gold +1 culture, air pollution 1 |
| BUILDING_HZ_FOSSORS_LODGE | Fossors' Lodge | CATACOMB_BURIAL (46, 280) | - | +1 health +1 culture, disease -3 |
| BUILDING_HZ_WAKALA | Wakala | MERCHANT_INNS (52, 332) | Warehouse line | +1 trade route +2 gold, crime 1 |
| BUILDING_HZ_MONASTIC_GRANGE | Monastic Grange | MONASTICISM (52, 332) | - | +2 production, iFoodKept 5 |
| BUILDING_HZ_DIKE_REEVES_COURT | Dike Reeve's Court | DIKES_AND_SLUICES (52, 332) | fresh water | +1 health -1 gold, preparedness 4, crime -2 |
| BUILDING_HZ_SLUICE_HOUSE | Sluice House | DIKES_AND_SLUICES (52, 332) | river + Dike Reeve's Court | +1 food on river tiles |
| BUILDING_HZ_COVERED_SLIPWAY | Covered Slipway | ARSENAL_PRODUCTION (57, 380) | coastal + Shipyard line | +1 production, +15 percent sea units, flammability 5 once |
| BUILDING_HZ_PEST_HOUSE | Pest House | QUARANTINE (57, 380) | - | +1 health -1 gold, disease -8 |
| BUILDING_HZ_REGALIA_TREASURY | Regalia Treasury | CORONATION_RITES (57, 380) | Palace in city | +1 happy +1 gold +2 culture, tourism 2 |
| BUILDING_HZ_WEIR_KEEPERS_HOUSE | Weir Keeper's House | FLASH_LOCKS (59, 380) | river | +1 production +1 gold, +10 percent trade routes |
| BUILDING_HZ_POLDER_MILL | Polder Mill | WINDMILL_DRAINAGE (60, 380) | - | +1 health, marsh tiles +1 food +1 production |

Upgrade / obsolescence: the F1 plan rows name none, and none is added (the live neighbours on these techs - Office of
Ceremonies, Columbarium, Automaton Workshop, Collegium Schola, Chapel Royal - do not obsolete either). No building of
ZI is required by anything; chains used as gates are listed in full: Market (MARKET SUPERMARKET HYPERMARKET, as the live
Court of Piepowder), Warehouse (WAREHOUSE MODERN_WAREHOUSE, as the live Funduq), Shipyard (SHIPYARD DRYDOCK NAVAL_YARD,
as the live State Arsenal). `BUILDING_PALACE` has no ReplacementBuildings (checked with nb.py --type).

## 2. Numbers and neighbours (nb.py, 2026-12-05)

House price = `cost_r14.py` REG at the tech's cost_col (36 -> 243, 40 -> 280, 45 -> 332, 49 -> 380). Weight matched to
the live ordinary buildings on the same tech (each tech had 0-1): Astronomers' Terrace {0 2 1}+edu 3; Annals Office
{0 1 2}+edu 4; Office of Ceremonies happy 1 {1 0 2}; Automaton Workshop prod 1 {0 1 1}+edu 2; Collegium Schola prod 2
{1 0 1}+engineer, crime -3; Mirror Maker's Workshop {1 0 1}+happy w/ silver wares; Columbarium happy 1 {0 0 1}, disease
-5; Funduq foreign trade +10, {1}, merchant; Monastery School {0 3 1}+scientist; State Arsenal prod 2, sea +20,
military +10; Lazaretto {-1}, trade +5, disease -10; Chapel Royal happy 1 culture 3 GP artist. Techs with no ordinary
building (Dikes and Sluices, Flash Locks, Windmill Drainage) were matched to their columns (52: Pageant House happy 1
{1 0 2}; 59: Court of Piepowder {1} trade +10 crime -4, Salvage Wharf {2} prod 1; 60: Price Current Office {3 1}).
No percent modifier above 15 (Covered Slipway sea units +15 vs State Arsenal +20); no empire-wide effect.

Food (THREAD_NOTES_R11 9 / brief: no food gifts): no flat food anywhere. Sluice House = +1 food on RIVER tiles (tile
yield; precedent the core Noria, TECH_WATERWHEELS col 44, `RiverPlotYieldChanges {1}`, and Irrigation Canals);
gated on a river and a Dike Reeve's Court so it cannot be spammed. Polder Mill = TerrainYieldChanges on TERRAIN_MARSH
(precedent: Modern Waterworks' terrain food lines). Monastic Grange's "food" is `iFoodKept 5` (Granary 10, Cellar 2,
Icehouse 4 live). One-time flammability per PRIMER 4.1 (Aqueduct -5 live; State Arsenal +5 live).

## 3. Decisions and doubts

- Wakala vs the live Funduq (same tech, also an urban merchant inn): kept the plan's row but made it a different
  building - an extra trade route and gold (wholesale agency) where Funduq has the foreign-trade modifier and a
  merchant. Coordinator may prefer a different subject.
- "Dike Reeve's Court": the pedia speaks only of the Dutch water boards and their dijkgraaf (sourced). The English
  term "dike reeve" itself could not be fetched (Wikipedia / Wiktionary rate-limited, "Dike reeve" has no Wikipedia
  page): UNVERIFIED as a word; a reviewer can rename to "Dijkgraaf's Court" through the generator if preferred.
- Bureau of Historiography: plan says Great Artist points - kept (UNIT_ARTIST); historians are writers.
- Fabri Hall: the fire-fighting role of the collegia fabrum is NOT claimed (no page found); the text tells the sourced
  Nicomedia episode (Pliny, 1911 Britannica) and Augustus' vigiles separately.
- Plan dates not used because unconfirmed: Eratosthenes c. 255 BC (armillary), Tang bureau 629, Cistercian 12th c.
  (page says only "Cistercians founded the first"), 15th-century polder mills (page: "late Middle Ages").

## 4. Sources (fetched 2026-12-05; plain-text copies in `_work\src\`)

- Armillary: en.wikipedia.org/wiki/Armillary_sphere (China 4th c. BC Shi Shen and Gan De per Needham; Greece 3rd c. BC;
  Islamic world, medieval Europe; rings: equinoctial, ecliptic, meridian, horizon).
- Bureau: wiki/Twenty-Four_Histories (Tang onward an official office; legend to Ming), wiki/Book_of_Jin (646-648,
  21 people under Fang Xuanling, Taizong essays), wiki/Shitong and wiki/Liu_Zhiji (699, 708, "first comprehensive work
  on historical criticism in any language").
- Robing Room: wiki/Palace_of_Westminster (south end, State Opening, Imperial State Crown, Arthur theme, five Dyce
  frescoes 1848-1864, Lords sat there after 1941).
- Clepsydra: wiki/Ctesibius (c. 285-222 BC, regulated flow, 1,800 years until Huygens 1656), wiki/Tower_of_the_Winds
  (octagonal Pentelic marble, Roman Agora, by about 50 BC, Andronicus of Cyrrhus, water clock from the Acropolis,
  sundials, wind vane, eight wind reliefs).
- Fabri Hall: en.wiktionary.org/wiki/faber (artisan, smith, carpenter); wiki/Collegium_(ancient_Rome) (guilds, social
  clubs, burial societies); wiki/History_of_firefighting (Augustus' vigiles AD 6, buckets, pumps, hooks);
  en.wikisource.org/wiki/1911_Encyclopaedia_Britannica/Pliny_the_Younger (Nicomedia fire, volunteer brigade of 150,
  "political club", fire-engine).
- Bronze mirror: wiki/Bronze_mirror (Etruscan Italy to Japan, handle / knob and cord, China from Neolithic times,
  stored sunlight, Roman glass mirrors 1st c. AD, bronze common to the 19th c.).
- Fossors: wiki/Gravedigger section Fossors (fodere; first three centuries; lower clergy; Optatus, Cirta 303,
  Januarius, Heraclius, Fructuosus); wiki/Catacombs_of_Rome (2nd c., tufa, loculi, formae, Domitilla 17 km, San Callisto
  four levels over 20 m).
- Wakala: wiki/Caravanserai section Wikala and Okelle.
- Grange: wiki/Monastic_grange; wiki/Religious_brother (conversi, temporal business, not in choir).
- Dike court: wiki/Water_board_(Netherlands) (12th c., single polder or dike, charters from the counts, 1255 William II
  hoogheemraadschap, chaired by local nobility, 17th c. taxes and justice, oldest democratic institutions);
  wiki/Dijkgraaf (the head of a Dutch water board).
- Sluice: wiki/Sluice (etymology escluse / exclusa; mills, logs); wiki/Polder (drained by opening sluices at low tide).
- Covered Slipway: wiki/Venetian_Arsenal (c. 1104, Arsenale Nuovo c. 1320, 16,000 people, nearly a ship a day, standard
  parts, Dante). The roof's purpose is stated generally, not as an Arsenal fact.
- Pest House: wiki/Pest_house (definition, forced quarantine, cemetery nearby, Richmond Pesthouse Common, Montreal
  Windmill Point 1847, 3 -> 22 sheds 150 ft, troops, 3,500-6,000 dead).
- Regalia: wiki/Jewel_House (Keeper 1207, Tower from the 14th c. after Westminster thefts, vault 1994);
  wiki/Imperial_Treasury,_Vienna (Strada from 1556 for Ferdinand I; Imperial Regalia at Nuremberg 1424 - c. 1800).
- Flash lock: wiki/Flash_lock (paddles and rymers, Thames 1295, China 1st c. BC, mill weirs, a day to refill, millers,
  skill).
- Polder Mill: wiki/Windpump (late Middle Ages, Netherlands and East Anglia, Stevin factor three, patent 1586);
  wiki/Polder (Beemster 1609-1612); wiki/Kinderdijk_windmills (19 mills, 1738 and 1740, Alblasserwaard, UNESCO 1997).

Reviewed 2026-12-05 by r14-rev-f: see review_ZI.md (3 rows dropped as duplicates of live same-tech buildings; Covered Slipway made a State Arsenal add-on; Clepsydra Tower and Pest House retire like their live neighbours; 5 texts changed).

