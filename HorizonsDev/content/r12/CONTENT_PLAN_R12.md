# Round 12 "Worldwright" - Act I "Earthworks": content plan (agent r12-design, 2026-12-01)

Papers and tables only: nothing under `Assets` was touched, the game was not started. Frame: `content\ROUND12_GUIDE.md`
version 1 and `DECISIONS_R12.md` 1-9 (cut-off column 26: nothing of this plan sits at column 26 or earlier, and no
technology at 26 or earlier gets a new prerequisite). Every number has its live comparison in the table beside it.

| table (`content\r12\plan\`) | rows | what |
|---|---|---|
| `works.tsv` | 8 | the map works: carrier, technology, builders, time and gold with live comparisons, rules, yields before / after, variants, AI, marker |
| `techs.tsv` | 22 | the Earthworks thread: 14 Earth + 8 Sol technologies, column, a free cell of that column today, true predecessors, the weave, unlocks, history, pedia and quotation idea |
| `wonders.tsv` | 30 | 24 World Wonders + 6 National Wonders: technology, cost by the house rule (checked against the live wonders of the column), marker, effects, target value, one line of true history, model flag |
| `markers.tsv`, `feeds.tsv` | 17, 40 | the hidden marker buildings and their thresholds; the live wonders that count as works |
| `sol.tsv` | 23 | nine stages on three bodies, six new world projects, three hand builds, four rules |
| `units.tsv` | 2 (+1 note) | two optional gap-fillers; every work is carried by live units |
| `stories.tsv` | 30 | true stories of earth and water, column 27 to the present |

Sources and tools are in `plan\_work\` (`src_*.psv` are the hand-written sources; `build_plan.py` turns them into the
tables and checks them: 0 problems - every Type named is live or defined here, no technology at or before column 26,
no display-name clash against all 37,648 short live texts, wonder cost = house rule, ASCII only). `dump.py`,
`waterblds.py`, `costs.py`, `namecheck.py`, `grepnames.py`, `greptext.py` are the read-only lookups behind the numbers;
`wiki1-3.txt` are the encyclopedia pages fetched today for dates and figures.

**Counts.** 8 works (7 builds that change the map + 1 canal upgrade; the guide's six plus the Ship Canal variant and
one I added, Green the Desert); 2 real improvements (Barge Canal, Ship Canal) and 6 placeholders; 22 technologies;
24 World Wonders, 6 National Wonders, 17 hidden markers; 7 stage features (no new terrain), 6 world projects,
3 hand builds on live space workers; 2 optional units; 30 stories. No ordinary per-city building.

---------------------------------------------------------------------------------------------------------------

## A. The works

Build time in the game = `iTime` x 6 (Snail) x 1.4 (a Prehistoric-start game; `CvPlot::getBuildTime`, c2cbuild14
`CvPlot.cpp` 3559-3610) / the unit's work rate. A Farm (500) takes a Worker (rate 150) 28 Snail turns. That is the
yardstick below.

| work | technology (col) | built by (live units) | time / gold | = Snail turns | live comparison | changes |
|---|---|---|---|---|---|---|
| **Dig Channel** | Irrigation (27) | every land worker from Worker (19) | 1500 / 30 | 84 Worker, 42 Hydraulic Engineers | Farm 500 / 5, Fort 1000 / 50 | one river edge |
| **Flood Reservoir** | Earthen Dams (34, new) | the same | 3000 / 100 | 168 Worker, 84 Hydr. Eng. | Fort 1000 / 50, Watermill 800 / 30 | riverside flat land -> fresh lake |
| **Cut Barge Canal** | Canal Systems (41) | land workers | 2400 / 80 | 67 Hydr. Eng. | Fort 1000 / 50 (the live one-tile canal) | canal tile, flat land, chains |
| **Empolder** | Dikes and Sluices (52, new) | SEA workers from Workboat (Middle Ages) (49) | 2000 / 60 | 84 | Town 1000 / 150, live Polder 1200 / 60 | shallow water -> Marsh |
| **Land Fill** | Steam Dredging (81, new) | Workboat (Modern) (80), Bucket Dredger (85) | 1500 / 120 | 42 / 36 | Shellfish Parks 1200 / 60 | shallow water -> Plains |
| **Cut Ship Canal** | Ship Canals (86, new) | land workers | 3000 / 200 | 84 Industrial Era Worker, 63 Bulldozer | Tunnel 1000 / 250 | canal tile, also through hills |
| **Cut and Fill** | Soil Mechanics (98, new) | Bulldozer (87), Steam Shovel Crew (91) ... | 2500 / 150 | 65 / 53 | Tunnel 1000 / 250, Modern Mine 1200 / 40 | hills -> flat |
| **Green the Desert** | Desert Reclamation (108, new) | Modern Era Worker (101) ... | 3000 / 200 | 72 | live Terraform into Scrub 3000 / 700 (161) | watered Desert / Dunes -> Scrub |

Names: "Reclaim Land" (a live build that only removes features), Polder, Qanat, Terraces, Village Tank, Hydro Dam,
Reservoir, Levee, Seawalls, Landfill (a live building) and Baray are taken; "Empolder", "Land Fill" (two words),
"Flood Reservoir", "Dig Channel", "Barge Canal", "Ship Canal", "Cut and Fill", "Green the Desert" are free (checked).

### A.1 Rules in play terms (full text per work in `works.tsv`)

- **Dig Channel.** The worker stands on its own land (not a city plot, not a peak) that has no river on any of its
  four sides; the engine picks the side (EARTH A.5). The new edge must touch **fresh** water: a river, a lake, a
  reservoir. *My choice where the engine paper leaves it open:* no channel from the sea (the engine would treat it as a
  river and irrigate farms with salt water). A channel may run up to a city plot's side or corner: the city then
  stands on a river.
- **Flood Reservoir.** Flat land with a river side, no city, no resource, not next to salt water, never cutting a land
  area in two, never taking the river from a neighbouring city plot, Watermill or Hydro Dam (decision 8). The plot and
  everything on it is lost; it becomes Lake Shore (3/0/1, fresh). *My choice:* the lake may not exceed **3 plots**.
- **Cut Barge Canal / Cut Ship Canal.** A primary improvement on land that touches water or another canal tile
  (north, south, east or west): the chain grows inland from the coast. Barge Canal: flat land only. Ship Canal: also
  through hills - the variant is pure XML (`bHillsMakesValid` against `bRequiresFlatlands`). Ships of the owner, of
  open-border partners and of vassals pass; enemy ships do not. The tile earns 0/0/2 (Barge) or 0/1/4 (Ship): strategy,
  not income (a Village is 0/3/8 at column 38). "Larger ships only through the Ship Canal" is NOT in engine item E6;
  it needs about 12 more lines (E6b in `works.tsv`) - decision 2 below.
- **Empolder / Land Fill.** A sea worker on shallow water (Coast, polar and tropical Coast, Lake Shore) that touches
  land; refused on a resource plot (fish would be destroyed), on the last water plot beside any city, and wherever it
  would join two land masses or close a strait. The boat moves to the next water plot (engine E1). Empolder makes Marsh
  (decision 8), Land Fill makes Plains.
- **Cut and Fill.** A hills plot (not a city plot, not a peak, not a plot whose resource needs hills) becomes flat.
- **Green the Desert.** Desert or Dunes with fresh water or irrigation becomes Scrub - the live `TerrainChange` tag,
  no engine work. Water first, then green: it is what channels are for in dry country.
- All new works are OFF for the player's automated workers by default (decision 8).
- Rule 14: the builds are merged onto units the player already has (Worker, 19), but each build asks for its own
  technology at column 27 or later, so nothing appears before Irrigation is researched.

### A.2 What a plot yields before and after (live terrain numbers, `terrains_r12.tsv`)

| work | before | after | then |
|---|---|---|---|
| Dig Channel | grassland farm 4/0/0 (2 terrain + 2 farm) | 5/0/1: +1 commerce for the river (`iRiverChange`), +1 food irrigated | Watermill layer +2/3/1 (44), Hydro Dam layer +0/9/4 (85); building bonuses per river plot, A.3 |
| Flood Reservoir | riverside farm 5/0/1 | Lake Shore 3/0/1 | +1 food with the live Lighthouse; the gain is around it (A.3) |
| Empolder | Coast 2/0/1 | Marsh 1/1/0 | live Polder 3/0/1 on it = 4/1/1 (needs the re-home, decision 1); a Farm there needs fresh water it usually has not |
| Land Fill | Coast 2/0/1 | Plains 1/1/0 | any flat improvement: Town 0/4/10 = 1/5/10 before technology yields |
| Cut and Fill | grassland hill 1/1/0 | grassland 2/0/0 | the 28 live improvements that need flat land |
| Green the Desert | Desert 0/0/0 (no farm possible) | Scrub (yield sum 1) | Farm, Village Tank, Qanat are legal on Scrub |

### A.3 Expected value

**A riverless city, 6 channel segments** led in from a river outside its radius, the last one touching the city plot.
Six segments make 12 river plots (two per edge). Work: 9,000 build time = 504 Snail turns of one Worker, 126 turns for
four, half that with Hydraulic Engineers (41); 180 gold.

| when | what the 12 river plots and the city gain | source (live) |
|---|---|---|
| at once (27) | +12 commerce; farms irrigated or newly possible (about +1 food each); the city: +1 health (`FRESH_WATER_HEALTH_CHANGE` 1) and the right to 110 river buildings (32 of them at column 34 or earlier) | `CIV4YieldInfos`, census 5 |
| with River Port (13) and Irrigation Canals (27) | +12 commerce, +12 food more | "river plots +1" each |
| with River Authority (37) | +24 commerce more | "river plots +2 commerce" |
| with Noria (44) and the Watermill layer (44) on, say, 9 flat river sides | +12 food; +18 food, +27 production, +9 commerce | Noria; improvement 2/3/1, second layer since round 10 |
| **sum at column 44** | **about +42 food, +27 production, +57 commerce, +1 health, +1 trade route (Stone Bridge)** | |
| later | Levee +1 production (79), Steamboat Port +3 commerce (79), Hydro Dam layer 0/9/4 (85), Ferry Terminal +4 commerce (99), River Administration +3/2/5 (132) - all per river plot | |

Twelve plain grassland farms give 48 food: by the Classical era the channel roughly doubles what those plots are
worth. It is exactly what a natural river city already has; the work buys parity, not more.

**A reservoir beside an inland river city** (one plot, 3,000 time, 100 gold, the plot lost): the 8 neighbours get
fresh water; the city gets +1 health, the 32 fresh-water buildings, and - because a lake shore counts as coast
(`CvPlot::isCoastalLand`, census 5) - **431 of the 503 coastal buildings**. By column 38 that is the Fisherman's Hut,
Lighthouse, Pier, Harbor, Harbormaster's Office and Port: about +1 trade route, +20 percent trade-route yield, +7
gold, +2 food, +2 health, +1 happiness. By column 56 the Commercial Port adds +2 trade routes and +40 percent. And 108
coastal World Wonders become possible there.

**The five strongest unlocks:** (1) the Watermill layer (44, +2/3/1) and Hydro Dam layer (85, +0/9/4) on every dug river
side; (2) River Authority (37): +2 commerce on every river plot of the city; (3) Port (38) and Commercial Port (56)
for a city on a reservoir: +3 trade routes, +55 percent trade-route yield; (4) Irrigation Canals (27) and Noria (44):
+2 food per river plot; (5) the 45 river and 108 coastal World Wonders opened to cities that could never have built
them (Hoover Dam +25 production, Fondaco dei Tedeschi +3 trade routes).

### A.4 Is anything too strong? Plainly:

1. **Channels at full density, yes.** Nothing in the engine paper stops a player from giving EVERY plot of a city a
   river side. Late in the game a river plot is worth about +5 food, +3 production, +16 commerce over a dry one in a
   city with all eight live river-plot buildings, before the layers. Held
   by: time (3 farms per segment), gold, and a **cap that needs about 10 engine lines**: no new edge while the 5 x 5
   square round the nearest own city already holds 8 river edges, natural or dug. Eight edges are what a real river
   through a city gives. Without the cap I would raise the time to 2,500.
2. **The pond port, yes, mildly.** A 3,000-time pond turns an inland city into a "coastal" one for trade buildings
   and coastal wonders. Held by the cost, the lost plot, the river requirement and the 3-plot lake cap (which keeps the
   72 buildings that need a 10-plot water body closed). If the coordinator finds that too generous there is no XML
   knob: the engine would have to tell a dug lake from a natural one.
3. **Canals** are a player-only tool (the AI never builds them): a real advantage in naval wars on the right map,
   nothing in the economy. Accepted by decision 8.
4. Empolder, Land Fill, Cut and Fill, Green the Desert: not strong. Empolder is too WEAK before column 116 unless the
   live Polder improvement moves (decision 1).

---------------------------------------------------------------------------------------------------------------

## B. The Earthworks thread: 22 technologies (`techs.tsv`)

All 22 have a **free cell in the proposed column today** (`tech_free_cells.tsv`): no new column is needed. Cells, arrows
and costs are the architect's; the table gives the true predecessors and, per technology, the live technology that
should come to depend on it (the player's standing preference). Where the true successor is more than 3 columns away
it becomes an AND icon (weave rule).

| # | technology | era, col | live technology that will require it | unlocks |
|---|---|---|---|---|
| 1 | Earthen Dams | Ancient 34 | Canal Systems (41) | Flood Reservoir; Marib Dam |
| 2 | Diversion Weirs | Classical 42 | Waterwheels (44) | Zhengguo Canal |
| 3 | Dikes and Sluices | Medieval 52 | Frontier Settlement (58) | Empolder; Polder (re-home); Dike of Nezahualcoyotl; Water Board |
| 4 | Flash Locks | Medieval 54 | Canal Locks (67) | Naviglio Grande; Barge Canal +0/0/1 |
| 5 | Windmill Drainage | Renaissance 65 | Corporation (66) | Beemster Polder; Mud Mill; Polder +1 food |
| 6 | River Hydraulics | Renaissance 69 | Enclosed Docks (75) | Bedford Level |
| 7 | River Regulation | Renaissance 77 | Hydroelectricity (85) | The Upper Rhine Correction |
| 8 | Steam Dredging | Industrial 81 | Civil Engineering (85) | Land Fill; Manchester Ship Canal |
| 9 | Ship Canals | Industrial 86 | Foreign Policy (87) | Ship Canal; Kiel Canal |
| 10 | Perennial Irrigation | Industrial 91 | Nitrogen Fixation (98) | Gezira Scheme |
| 11 | Soil Mechanics | Atomic 98 | Highway Systems (101) | Cut and Fill; Aswan High Dam; Hydraulics Laboratory; Suction Dredger |
| 12 | River Basin Planning | Atomic 102 | Green Revolution (104) | Grand Coulee Dam; River Basin Authority |
| 13 | Desert Reclamation | Atomic 108 | Ecological Engineering (125) | Green the Desert; All-American Canal |
| 14 | Building with Nature | Information 126 | Industrial Ecology (131) | The Sand Motor |
| 15 | Comparative Planetology | Atomic 117 | Planetary Exploration (121) | project Grand Survey of the Inner Planets |
| 16 | Planetary Quarantine | Information 122 | Space Law (131) | project Life Detection Survey (the gate) |
| 17 | Albedo Modification | Nanotech 146 | Solar Geoengineering (147) | project The Coming Martian Spring |
| 18 | Solid-State Greenhouse | Nanotech 150 | Ecopoiesis (160) | hand build Thaw Ground |
| 19 | Super-Greenhouse Gases | Transhuman 160 | Planetary Climate Engineering (162) | Mars stage 1 faster; re-home of The Super-Greenhouse Works (d = -9) |
| 20 | Soil Genesis | Transhuman 163 | Extraterrestrial Agriculture (164) | project The Ecopoiesis Trials; hand build Sow Lichen |
| 21 | Artificial Lunar Atmosphere | Stellar 170 | Lunar Terraforming (171) | project A Sky for the Moon |
| 22 | Atmospheric Freeze-Out | Stellar 172 | Gravity Control (175) | project The Great Freeze-Out |

**Why 22 and not 24, and 8 for Sol instead of 12.** The Sol side is crowded: more than thirty live technologies already carry
terraforming (Artificial Magnetospheres, Closed Ecosystems, Ecopoiesis, Regolith Glass, Planetary Climate
Engineering, Orbital Reflectors, Extremophile Engineering, Paraterraforming, Volatile Import, Planetary Terraforming,
Planetary Sunshades, Guided Succession, Lunar Terraforming, Adaptive Radiation, Ecosynthesis ...). I dropped
candidates that would only rename one of them or a live building: Aerostat Habitats (a live improvement), Lava Tube
Habitats (a live building and unit), Perchlorate Remediation (two live buildings), Shell Worlds (Paraterraforming),
Planetary Hydrology (no unlock of its own). "Planetary Protection" is a live civic, so the technology takes the
older real name, Planetary Quarantine. The Earth side has room: no live technology is about dams, dikes, dredging,
river training or reclamation. Steam Dredging was dropped from round 11's weave for want of a cell; column 81 has one
now. Effects from the whitelist on 3 of 22 (River Regulation and Soil Mechanics: worker speed +5; Ship Canals: foreign
trade +5).

---------------------------------------------------------------------------------------------------------------

## C. Great works of the land (`wonders.tsv`, `markers.tsv`, `feeds.tsv`)

**Markers.** `HzWorldwright.py` counts per city (works inside its work radius) and per player: CH channel segments,
CN canal tiles, RC reclaimed plots, RS reservoir plots, LV levelled hills. Seventeen hidden buildings (`iCost -1`,
granted and withdrawn by Python, the round-8 marker pattern) carry the thresholds:

| counter | city markers | empire markers (in every city of the player) |
|---|---|---|
| channels | CH3, CH6 (cap 8) | 12, 30 |
| canal tiles | CN2, CN4 | 4, (10 in reserve) |
| reclaimed plots | RC3, RC6 | 8, 20 |
| reservoir plots | RS1, RS2 (lake cap 3) | 3, (8 in reserve) |
| levelled hills | LV2 | - |

**Live wonders count as works** (40 feed lines, never a change of their XML): e.g. Dujiangyan, Grand Anicut and the
Ganges Canal count as 3 channel segments in their city; the Grand Canal, Canal du Midi, Erie, Panama and Suez as 2
canal tiles; Afsluitdijk, Palm Islands and Khazar Islands as 3 reclaimed plots; Dholavira, Baray, Parakrama Samudra,
the Aswan Low Dam, Hoover, Three Gorges, Akosombo, Itaipu as 1 reservoir. Two wonders I had planned turned out to be
live since round 11 and are feeds instead: Grand Anicut and Parakrama Samudra (the census list missed them; "West
Baray" was dropped because Baray is a live wonder).

**Cost class.** World Wonder = 6 x the column base at the technology's cost column, National Wonder = 2 x: for all 24
World Wonders this equals the median cost of the live World Wonders of the same column (`wonders.tsv`, column
`live_cost_same_column`). **Value** = the core median of the era per 1,000 hammers (`balance\era_targets.tsv`) x cost,
x 1.25 for the 14 wonders whose marker is a high one (6 in the city, or an empire marker) - they ask for more map work.
National Wonders at twice the era median (their marker is the investment; the capstone rule's spirit). Effects are
sketched in tags the pack uses (`RiverPlotYieldChanges`, `TerrainYieldChanges` on Marsh / Lake Shore / Coast / Desert,
trade routes, health, `GlobalBuildingExtraCommerces`, `DomainProductionModifiers`, worker speed); the author sizes
them with `tools\wonder_rebalance.py`'s model. They reward MORE map work: river-plot yields grow with channels,
Marsh yields with polders, Lake Shore yields with reservoirs.

| era | World Wonders (technology col; cost; marker) |
|---|---|
| Ancient | **Bahr Yussef** (Irrigation 27; 960; CH3) - **Sennacherib's Canal** (Plumbing 30; 1,104; CH6) - **Marib Dam** (Earthen Dams 34; 1,200; RS1) |
| Classical | **Zhengguo Canal** (Diversion Weirs 42; 1,566; empire CH12) - **Canal of the Pharaohs** (Artificial Harbors 45; 1,680; CN2) |
| Medieval | **Hohokam Canals** (Crop Rotation 50; 1,920; CH6 + desert) - **Dike of Nezahualcoyotl** (Dikes and Sluices 52; 1,992; RC3 or RS1) - **Naviglio Grande** (Flash Locks 54; 2,136; CN2) - **Westfriese Omringdijk** (Frontier Settlement 58; 2,280; RC6) |
| Renaissance | **Beemster Polder** (Windmill Drainage 65; 2,640; RC3 + empire RC8) - **Bedford Level** (River Hydraulics 69; 2,970; CH6 + RC3) - **The Upper Rhine Correction** (River Regulation 77; 3,480; CH6 + empire CH12) |
| Industrial | **Manchester Ship Canal** (Steam Dredging 81; 4,080; CN2) - **Kiel Canal** (Ship Canals 86; 4,800; CN4) - **Gezira Scheme** (Perennial Irrigation 91; 5,220; CH6 + RS1) |
| Atomic | **Aswan High Dam** (Soil Mechanics 98; 5,940; RS2) - **Grand Coulee Dam** (River Basin Planning 102; 6,780; RS2 + CH3) - **All-American Canal** (Desert Reclamation 108; 8,460; CH6 + desert) - **Thames Barrier** (Civil Defense 111; 9,630; RC3 or CH6) - **Flevoland Polders** (New Towns 117; 10,110; RC6 + empire RC20) |
| Information | **MOSE** (Ecological Engineering 125; 12,630; CN2 or RC3) - **The Sand Motor** (Building with Nature 126; 12,630; RC3) - **Chek Lap Kok** (Marine Architecture 134; 17,190; RC6 + LV2) - **Rhine-Main-Danube Canal** (Supply Chains 137; 17,910; CN4 + CH6) |

National Wonders: **Canal Inspectorate** (Writing 29; 352; empire CH12), **Tribunal of Waters** (Common Law 50; 640;
empire CH30), **Water Board** (Dikes and Sluices 52; 664; empire RC8), **Canal Commission** (Canal Locks 67; 950;
empire CN4), **Hydraulics Laboratory** (Soil Mechanics 98; 1,980; works of three kinds), **River Basin Authority**
(River Basin Planning 102; 2,260; empire RS3).

One wonder of this plan per technology. Each row has one line of true history with its date; the dates and figures
of 26 of the 30 rest on what I know of the works; for 23 of them the subject and its main dates were read today in the
encyclopedia (`_work\wiki1.txt`, `wiki2.txt`). Every other figure in the lines (lengths, counts of workers) is for
the batch's own fact check (one open point already: Flevoland's first polder fell dry in 1955 by one source, 1957 by
most).

**Ten with the strongest silhouette for a 3D model** (flag `MODEL` in the table): Sennacherib's Canal (the Jerwan
aqueduct), Marib Dam (sluice towers), Beemster Polder (ring dike and mills), Manchester Ship Canal (the Barton Swing
Aqueduct), Kiel Canal (high bridge over the cut), Aswan High Dam (embankment and lotus monument), Grand Coulee Dam,
Thames Barrier (shell-roofed piers), MOSE (yellow gates), Chek Lap Kok (island platform). Second choices: Naviglio
Grande, the Rhine-Main-Danube lock.

**Flood protection as an event immunity.** The live Hurricane, Cyclone, Tsunami and Monsoon events are gated by Python
functions in the core file `CvRandomEventInterface.py` (`canTriggerHurricaneCity` ...), not by XML. An immunity for
the Thames Barrier city is one fenced line in each - a core-file patch with `--undo` like `tools\flu_gate.py`.
Optional; the wonder is at its target value without it.

---------------------------------------------------------------------------------------------------------------

## D. New worlds (`sol.tsv`)

**The finding that shapes this part:** almost every real terraforming proposal is already a live BUILDING or project
that changes nothing on the map - Martian Albedo Reduction, Martian CFC Generator, Martian CO2 Sublimation, Martian
Orbital Mirror Array, Martian Ammonia Bombardment, Martian Ecopoiesis Reactor, Martian Biotic Sea, the wonders
Martian Polar Mirror, Martian Magnetic Shield, Super-Greenhouse Works, Venus Sunshade, Hellas Lake District, the
Garden destiny's projects L1 Dipole Shield, Kuiper Ice Convoys and The First Sowing, FutureBuildings' Selene
Terraforming Directorate. So the plan does not add a second mirror or shield. It adds **the thing they were missing: a
visible effect**. The live content becomes the engine of the process (seeds and accelerators), and only six new world
projects fill the roles nobody holds.

| body | stage 1 (feature) | stage 2 (feature) | stage 3 |
|---|---|---|---|
| **Mars** (plot 0/0/2) | **Thaw Fields** 0/0/3 - starts with project *The Coming Martian Spring* (146) | **Lichen Fields** 1/0/2 - project *The Ecopoiesis Trials* (163) | the live **Green Mars** terrain 1/0/2 + round 8's 9 improvements - starts with the live wonder *Terraformed Mars* or the live project *The First Sowing* |
| **Moon** (0/0/2) | **Roofed Vales** 0/0/3 - project *The Lunar Worldhouse* (Paraterraforming 168) | **Lunar Heath** 1/0/2 - project *A Sky for the Moon* (170) | the live **Green Moon** terrain - *Terraformed Luna* or *The First Sowing* |
| **Venus** (0/0/2) | **Cooling Crust** 0/1/2 - the live wonder *Venus Sunshade* | **Carbon Snowfields** 0/2/2 - project *The Great Freeze-Out* (172) | **Temperate Basins** 1/2/3 (a feature; Venus gets no terrain change) - *Terraformed Venus* |

- **The gate:** no stage starts on any body before someone has built the world project *Life Detection Survey*
  (Planetary Quarantine, 122): a world is searched before it is changed.
- **Pace** (Snail; scaled by game speed): stage 1 spreads 1 plot per turn, stage 2 1 per 2 turns, stage 3 1 per 3
  turns, each x (1 + bonuses from the live wonders and buildings, capped at 2.5). The bodies are small on the Sol map
  (radius 0.067 / 0.064 / 0.055 of half the map: about 95-140, 85-130, 65-95 plots), so a body takes about 360 turns
  for its third stage at base rate and about half with the live wonders: "a few hundred turns". Worst case, all nine
  stages at the cap: 11 feature and 2 terrain changes per turn - far inside the budget of 50 and 20.
- **Order:** rings round the SEED cities (cities with a live building of that stage, e.g. a Martian CFC Generator for
  the thaw), then round every city of the body, then the rest; ties by plot index (no random numbers). City plots,
  natural wonders and the Martian ice caps are skipped. The cities that invested see their land change first.
- **Yields are monotone and small** on purpose: a stage-2 plot equals the live green terrain (1/0/2), so the switch
  to green never lowers a plot; what the green terrain adds is round 8's improvements (2/0/3 up to 21/3/5), the 11
  live buildings that want green land in the vicinity, and the Garden victory's count.
- **By hand:** three builds on the live Martian Worker, Lunar Worker and Telerobotic Rover (the live `FeatureChange`
  tag): Thaw Ground (Solid-State Greenhouse, 150), Sow Lichen (Soil Genesis, 163), Roof a Vale (Paraterraforming,
  168), 1500-2000 time against the live Terraform towards Green Mars at 2500. The player can run ahead of the
  planet-wide front near their own cities; the live terraform builds finish the plot as today.
- **Milestones:** the P2K wonders Terraformed Mars / Luna / Venus keep every effect and become the triggers of the
  third stage: the wonder that used to claim a terraformed world now starts the visible greening.
- **The AI:** every new project has an effect the AI's project value counts (happiness, health, maintenance - the
  live pattern of more than a dozen such projects); AI cities on a body receive the stage yields as the player's do; no AI worker job
  is added (EARTHAI 2.3.3).
- **No new terrain** (the round-8 save trap); seven new FEATURES with `iAppearance -1`, no `_PLATY_`, no
  `bNoImprovement`, growth 0. The Moon's Rille and Mare and all three Venus terrains stay, because live buildings need
  them.
- **Costs** of the six projects = 8 x the column base, equal to the live project of the same column in every case
  (13,480 at 117 ... 78,440 at 172).

---------------------------------------------------------------------------------------------------------------

## E. Units (`units.tsv`)

**No work needs a new unit.** Each is carried, at the column where it unlocks, by live units through merge entries
(which must restate `FormationType`): the land workers from Worker (19) for channels, reservoirs and canals -
round 11's Hydraulic Engineers (41, rate 300) and Navvies (67) are exactly the right crews; the sea workers from
Workboat (Middle Ages) (49) for Empolder; Workboat (Modern) (80) and round 11's Bucket Dredger (85) for Land Fill;
Bulldozer and Steam Shovel Crew for Cut and Fill.

Two optional gap-fillers in the work-boat line, both with NO incoming upgrade edge (so the upgrade-hiding rule cannot
hide a live unit) and one target at a later column:

| unit | technology (col) | cost / rate / moves | between (live) | upgrades to |
|---|---|---|---|---|
| **Mud Mill** | Windmill Drainage (65) | 400 / 275 / 3 | Herring Buss 340 / 250 (58) and Workboat (Modern) 492 / 300 (80) | Workboat (Modern) |
| **Suction Dredger** | Soil Mechanics (98) | 900 / 375 / 4 | Bucket Dredger 650 / 350 (85) and Platform Supply Vessel 1100 / 400 (115) | Platform Supply Vessel |

A "terraforming rig" is not proposed: the Sol process is Python and its hand builds ride on live space workers.

---------------------------------------------------------------------------------------------------------------

## F. Stories (`stories.tsv`)

Thirty, each with a date, a place, what happened, two free choices and a small effect (production, gold, culture or
great-people points in the city, by the era table; never food, never a property). Trigger technology at column 27 or
later; era code from the technology. Ancient 4, Classical 4, Medieval 4, Renaissance 5, Industrial 5, Atomic 6,
Information 2. Batch code KE, paced by round 11's story pacer.

The dam at Sadd el-Kafara that never held; Hammurabi's law of the dike; the height of the Nile flood; the tunnel of
Eupalinos dug from both ends; Xerxes' canal at Athos; Zheng Guo, the spy who built a canal; Claudius and the Fucine
Lake; the last breach at Marib; Charlemagne's ditch; the water temples of Bali; the salt canal of Luebeck; St.
Elizabeth's flood; Leonardo's mitre gate; Pan Jixun and the Yellow River; the Adventurers and the Fen Tigers;
Riquet's reservoir; the Duke of Bridgewater's canal; the Haarlemmermeer pumped dry; the post at Holme Fen; the
filling of the Back Bay; South Fork and Johnstown; the Chicago River turned round; the Colorado River Compact; the
Mississippi in 1927; the St. Francis Dam; the North Sea flood of 1953; Operation Noah and the Tonga; Vajont; the Aral
Sea; Room for the River.

Tone: museum label. Nine are disasters or removals of people (Marib, 1421, Johnstown, 1927, St. Francis, 1953,
Kariba, Vajont, the Aral Sea): told with respect - the cause is named, the dead are counted from the record and not
dwelt on, the people moved are in the text beside the famous rescue. No existing event text mentions any of the 30
subjects (`greptext.py` over all live texts). Eighteen were checked against the encyclopedia today (`wiki1-3.txt`);
the others carry their source. In both cases only the subject, the date and the main figure were read: every
detail in the texts goes through the batch's fact check.

---------------------------------------------------------------------------------------------------------------

## G. What the player will notice first

The player's team knows columns 1-20 and part of 21-24, with 16 cities in the Ancient era; breadth-first, the next
100 turns bring columns 25-27 (SAVE_FRONTIER 3). In order of arrival:

1. **At install, before any technology:** the one-time repair after load (irrigation chains, river trade
   connections and fresh-water health left stale by the river edit of 2026-11-18): farms away from the new rivers
   become irrigated and river cities connect - a visible gain on turn one, with nothing researched.
2. **Irrigation (27):** the worker's new button **Dig Channel**. For a 16-city empire with, say, 6 riverless cities:
   36 segments, about 3,000 Worker turns (12 workers for 250 turns - a real programme, not a click). Each such city
   gains about +12 commerce at once, +12 food with the Irrigation Canals building, and its river buildings; **Bahr Yussef** (960 hammers) in the first
   city with 3 segments; two stories here, a third at Writing.
3. **Writing (29):** **Canal Inspectorate** (352 hammers) once the empire has 12 segments: workers 10 percent faster.
4. **Plumbing (30):** **Sennacherib's Canal** in a city with 6 segments.
5. **Earthen Dams (34):** **Flood Reservoir** and the **Marib Dam**; inland river cities can become lake cities
   (Harbor at 31, Port at 38).
6. **River Authority (37, live):** +2 commerce on every river plot - the moment the channels pay off.
7. **Canal Systems (41):** the **Barge Canal**; the live Hydraulic Engineers halve every digging time.

Columns 34-41 are several hundred Snail turns away for this player; the first hundred turns are about channels.

## Numbers I am least sure of

1. **The channel's time (1500) and the cap (8 edges per city square).** The value table assumes a city builds the
   river buildings; a player who does not gets only +12 commerce for 500 Worker turns. Too slow early, too good late:
   the cap is what makes "late" acceptable. If the engineer cannot do the cap, time 2500.
2. **Wonder marker thresholds**, above all the empire ones (30 channel segments, 20 reclaimed plots): right for 16
   cities, steep for a 6-city AI. AIs dig only where the valuation hook says, so several of the 30 wonders will be
   the player's alone in practice.
3. **The pace of the Sol stages** rests on body sizes computed from the map script, not counted on the player's map,
   and on 600 percent for Snail.
4. **The Garden victory gets easier**: step 3 wants a quarter of Mars's land plots green and owned (about 30). By hand
   that is 42 Snail turns of a Martian Worker per plot; the process gives the whole planet 1 green plot per 3 turns
   (30 in 90 turns, shared among owners) once Terraformed Mars or The First Sowing stands. I think that is right for a
   victory called Garden; the knob is the stage-3 rate.
5. **The reservoir's worth** depends on which coastal buildings a given game has open; my "+1 trade route, +20
   percent" by column 38 is read from the XML tags, not played.
6. **Polder yields after a re-home** (3/0/1 at column 52, +1 food at 65 and 79): on a level with the Farm of the
   same column on paper (4/1/1 against about 4-5/0/0); not modelled with building bonuses.
7. **Empire markers in every city** (8 hidden buildings x all cities): cheap by round 8's experience, not measured.

## Decisions wanted (my recommendation first)

1. **Re-home the live Polder improvement and its build from Coastal Engineering (116) to Dikes and Sluices (52).**
   Yes. It is the pack's own round-11 content, the player owns neither technology, polders are medieval in history,
   and without it Empolder makes marsh that nothing can use for 64 columns. It breaks round 8's acceptance band for
   re-homes (-15 .. +9 columns): the coordinator's case. If no: Empolder should make Plains from the start and Land
   Fill only be faster.
2. **Two caps and one optional rule in the engine:** the channel cap (8 river edges per city square, about 10 lines),
   the reservoir lake cap (3 plots, 3 lines), and E6b (Barge Canals admit only ships of Renaissance technology or
   earlier, about 12 lines). Yes to the two caps; E6b only if the engineer has room - hills are variant enough.
3. **Sol: the third stage is triggered by the live P2K wonders / The First Sowing, and the Garden victory gets
   easier** (numbers 4 above). Yes to both.
4. Smaller: 22 technologies instead of 24 (section B: yes); the seventh work Green the Desert (yes: no engine work);
   the Thames Barrier's event immunity as a core Python patch (no - not worth a core patch); re-home of The
   Super-Greenhouse Works from 169 to Super-Greenhouse Gases at 160 (yes, inside the band); fresh water only for
   channel sources (yes).
