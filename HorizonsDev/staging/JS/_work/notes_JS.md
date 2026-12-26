# Batch JS - thread "the Signal Box" (round 14 "Cavalcade", author r14-th6, 2026-12-05)

Generator `_work\gen_js.py` (+ `_work\emit_r14t.py`, the shared writer of r14-th6's three batches). Output:
`Modules\Horizons\Horizons_JS_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JS_CIV4GameText.xml`,
`techs_JS.tsv` (batch root, as the model RK), `_work\art_JS.tsv` (brief). Checks 2026-12-05: `validate_r14.py`
`ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK; `names_r14.py --batch JS` 0 clashes (all 13 names claimed);
the generator's own coverage check (every plan row present with its name and technology, tech set = plan) silent.

## 1. The list

| Type | name | kind | technology | gates | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_SIGNAL_BOX | Signal Box | REG | Block Signalling | a station | +1 prod, +3 gold, +5 pct trade route yield; ReplacementBuildings Power Signal Box (no obsolescence: review, decision 26) |
| BUILDING_HZ_INTERLOCKING_TOWER | Interlocking Tower | REG | Block Signalling | a station | +3 prod, +1 gold; replaced by Relay Interlocking Room (no obsolescence: review, decision 26) |
| BUILDING_HZ_SEMAPHORE_GANTRY | Semaphore Gantry | REG | Block Signalling | a station | +2 commerce, +1 gold |
| BUILDING_HZ_LEVEL_CROSSING_KEEPERS_HOUSE | Level Crossing Keeper's House | REG | Block Signalling | a station | +2 health |
| BUILDING_HZ_SIGNAL_WORKS | Signal Works | REG | Block Signalling | a station | +2 prod, +1 gold, +1 research, 1 Engineer slot, air pollution 1 |
| BUILDING_HZ_SEVERN_BRIDGE_JUNCTION_SIGNAL_BOX | Severn Bridge Junction Signal Box | WW | Block Signalling | pop 8, Signal Box or Power Signal Box | +8 prod, +6 gold, +3 culture, +1 trade route, +15 pct trade route yield, every Signal Box +1 gold, GE 2, tourism 3 |
| BUILDING_HZ_POWER_SIGNAL_BOX | Power Signal Box | REG | Automatic Train Control | power, a station | +2 prod, +4 gold, +10 pct trade route yield, -10 pct maintenance |
| BUILDING_HZ_RELAY_INTERLOCKING_ROOM | Relay Interlocking Room | REG | Automatic Train Control | power, a station | +5 prod, +3 research |
| BUILDING_HZ_TRAIN_CONTROL_CENTRE | Train Control Centre | REG | Automatic Train Control | power, a station | +3 gold, +1 research, +10 pct gold; ReplacementBuildings Convoy Control Centre (no ObsoleteTech) |
| BUILDING_HZ_MARSHALLING_YARD_TOWER | Marshalling Yard Tower | REG | Automatic Train Control | power, a station | +10 pct production, +3 gold, air pollution 1 |
| BUILDING_HZ_VAL_METRO_OF_LILLE | VAL Metro of Lille | WW | Automatic Train Control | power, pop 10, Train Control Centre or Convoy Control Centre | +8 prod, +10 gold, +8 research, +15 pct gold, +2 happy, every Train Control Centre +2 gold, GE 2, nuke immune |
| BUILDING_HZ_CAPSTONE_SIGNAL_BOX | Railway Signalling Works | NW capstone | Automatic Train Control | PrereqAmountBuildings 2 Signal Works + 2 Semaphore Gantries, bForceNoPrereqScaling | every Signal Box / Power Signal Box +1 gold, every Signal Works / Relay Interlocking Room +1 research, GE 1 |
| BUILDING_HZ_CONVOY_CONTROL_CENTRE | Convoy Control Centre | REG | Virtual Coupling | power, a station | +8 gold, +3 research, +15 pct gold, +1 trade route, +15 pct trade route yield |

"A station" = PrereqOrBuildings of the live BUILDING_RAILROAD_STATION, BUILDING_SUBWAY_STATION,
BUILDING_HZ_HIGH_SPEED_RAIL_STATION, BUILDING_MAGLEV_STATION (construction-only). Chains: the old building names its
successor in `ReplacementBuildings` (live pattern of Potter's Workshop / Porcelain Workshop); Signal Box and
Interlocking Tower also obsolete at Virtual Coupling (two eras on) into their successors, as live chains hand the
successor at a much later tech. The Train Control Centre only gets replaced (its successor's own tech would hand a
4,145-hammer building free). Every gate naming a replaced building lists its successor too (Severn Bridge: Signal Box
or Power Signal Box; VAL: Train Control Centre or Convoy Control Centre). The capstone counts buildings that are never
replaced (Signal Works, Semaphore Gantry; PRIMER 4.2: an obsolete prerequisite is waived).

## 2. Numbers

- Prices: `cost_r14.py` at the plan's cost_col: Block Signalling 70 -> 870 / 5,220; Automatic Train Control 84 ->
  1,605 / NW 3,210 / WW 9,630; Virtual Coupling 106 -> 4,145.
- Severn Bridge: value 31.6 vs Industrial target 29.4 (1.07 x). VAL: 59.5 vs Atomic 50.5 (1.18 x).
- Capstone: investment = own 3,210 only (its prerequisites are ordinary buildings; `cost_r14` / capstone_scan count
  wonders only): target 1.5 x 5.24 x 3.21 = 25.2, value 25.6. First draft was 57.2 and was trimmed to the rule.
  Decision 23 / 25 (counting copies: inv 6,690, bar 52.6): ratio 0.49 - left for the ONE capstone pass.
- Empire-wide effects: only `GlobalBuildingExtraCommerces` on the thread's own buildings (wonders and capstone), the
  precedent of round 11's RK (Glass Hut of Benediktbeuern, Industrial; Solar Furnace of Odeillo, Atomic). No food,
  no population.
- Trade route modifiers kept within the live range (Regular buildings mostly 3-12 percent).
- No technology effects (all three `effects` empty).

## 3. Plan rows changed

None of Type / name / technology. Content corrections against the plan's phrases (sources below):
- Plan "Saxby and Farmer 1863": the partnership dates from 1862 (Farmer joined the year after Saxby left the LBSCR in 1861).
- Plan "VAL: the first metro without drivers": Kobe's Port Island Line ran driverless from 1981; Lille (25 April 1983)
  was the first VAL line. The text says so.
- Plan phrases not used as effects (no live tag): "faster rail movement", "railway capacity doubled", "cheaper
  stations", "fewer accidents". The Level Crossing Keeper's House has no gold cost (health only).
- Severn Bridge (1903, Industrial) and VAL (1983, Atomic) sit in their own era: decision 12 re-homing not needed.

## 4. Sources (fetched 2026-12-05; copies in `_work\src`)

| claim | source |
|---|---|
| time-interval working; Cooke's 1842 book; block taken up 1850s-60s; bell codes; 44 pct of British lines 1872, 75 pct end of decade, mandatory 1889 | en.wikipedia.org/wiki/Absolute_block_signalling |
| Armagh 12 June 1889, 80 killed, time-interval line; Act within two months empowering the Board of Trade (block, interlocking, continuous brakes) | en.wikipedia.org/wiki/Armagh_rail_disaster |
| Saxby patent June 1856; 13,000 locking levers on the LNWR by 1873; Prerov 1894 (Siemens); first all-relay interlocking 1929; NX panel Brunswick 1937; power box with relay rooms "like a telephone exchange"; solid-state from late 1980s; points report back before release | en.wikipedia.org/wiki/Interlocking |
| first signal box Bricklayers Arms 1843; "interlocking tower" in North America; power working reach several hundred yards -> several miles | en.wikipedia.org/wiki/Signalling_control |
| Saxby: LBSCR, left 1861, Haywards Heath, Farmer the following year, Kilburn 3,000 workers, Brussels, Creil 1878, George Street traffic signal 1868, Type 5 box 1876-1898, equipment in use most of the 20th century, dominant 1860s-1880s | en.wikipedia.org/wiki/John_Saxby |
| merger 1920 (Westinghouse Brake and Saxby Signal Co.), Chippenham works 35 acres, products incl. rectifiers | en.wikipedia.org/wiki/Westinghouse_Brake_and_Signal_Company |
| semaphore: Gregory about 1842, New Cross, London and Croydon; dominant by 1870; arm colours; 4 ft arms | en.wikipedia.org/wiki/Railway_semaphore_signal |
| level crossings: gatekeepers killed, gates kept livestock out, barriers from second quarter of 20th century | en.wikipedia.org/wiki/Level_crossing |
| hump yards: Leipzig 1858, Saint-Etienne 1863; retarders replaced brake skates; several thousand cars a day | en.wikipedia.org/wiki/Classification_yard |
| Severn Bridge Junction: five lines, GWR + LNWR, built from 1902 to an enlarged LNWR design of 1876, 180 levers, largest since Spencer Street (191) closed 2011, two signallers, 300 movements a day, grade II, renovated 2020-21 | en.wikipedia.org/wiki/Severn_Bridge_Junction |
| GWR ATC Henley branch January 1906, bell / horn, driver kept braking; Shinkansen ATC-1 since 1964, speed limits through the track circuit, automatic braking; BART 1972 computer control | en.wikipedia.org/wiki/Automatic_train_control |
| Hibiya Line ATC with ATO 1961 | same page (ATC-3 WS-ATC) |
| Victoria line opened 1 September 1968 with ATO, doors closed + two start buttons; world's first full-scale automatic railway; faster trains | en.wikipedia.org/wiki/Victoria_line |
| Lille: construction 1978, opened 25 April 1983 Quatre Cantons - Republique, first VAL; Port Island Line two years earlier; line 1 complete 1984; line 2 from 1989, CH Dron 2000; platform doors; 66 s headway | en.wikipedia.org/wiki/Lille_Metro |
| moving block / CBTC IEEE 1474 (1999) | en.wikipedia.org/wiki/Moving_block |
| virtual coupling: "an emerging railroad technology that reduces the distance between trains"; simulated for metro, regional, high-speed | arxiv.org/abs/2507.02383 (2025); also arxiv.org/abs/2606.11858 (2026) |

Quotes (techs_JS.tsv has the full references):
- Block Signalling: Dickens, The Signal-Man (1866) - checked verbatim in Project Gutenberg eBook 1289 (line 1718-1720).
- Automatic Train Control: Capek, R.U.R., Act I, Selver / Playfair version 1923 - verbatim in Gutenberg eBook 59112.
- Virtual Coupling: first sentence of the arXiv 2507.02383 abstract, cited by title (no living person named in game).

## 5. Unsure / for the coordinator

- Signal Box and Interlocking Tower hand their successor free at Virtual Coupling (ObsoletesToBuilding). If the
  coordinator prefers no free buildings inside a thread, drop the two `obsolete=` lines (Replacement stays).
- The Railroad Station needs Coal (continuous `Bonus`): a city without coal and without another station cannot build
  the thread's buildings - intended (railway buildings need a railway).
- No great-people names and no hints file (round 14 has no units, events or Python; PRIMER's `gp_names` / `hints`
  were round-11 extras) - say if they are wanted.
