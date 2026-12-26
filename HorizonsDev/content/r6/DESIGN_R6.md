# Round 6 "Atlas" - design (coordinator's draft, 2026-11-13; revised as the engine facts and the survey come in)

Status line (keep current): DRAFT 1 - lists below are candidates until `SURVEY_R6.md` and `ENGINE_FACTS_R6.md` exist.

## 1. Wonders of nature, Earth (AN) - 28 candidates

Type `FEATURE_PLATY_HZ_<NAME>`, discovery picture `ART_DEF_MOVIE_HZ_<NAME>` (static .dds), new 3D model each.
Placed on new maps by the existing natural-wonder script. Because 22 + 28 landmarks would crowd small maps, the script
gets a small patch: of the HZ Earth wonders only a random QUOTA is placed (Duel 8, Tiny 12, Small 16, Standard 20,
Large 24, Huge and larger: all). Different games therefore show different landmarks.

| # | name | region | terrain (C2C) | model idea |
|---|---|---|---|---|
| 1 | Grand Canyon | N America | ROCKY BADLAND DESERT SCRUB | canyon cut into a striped plateau |
| 2 | Monument Valley | N America | DESERT SCRUB BADLAND | buttes and mittens on a red plain |
| 3 | Devils Tower | N America | PLAINS GRASSLAND | columnar monolith |
| 4 | Grand Prismatic Spring | N America | TAIGA PLAINS TUNDRA GRASSLAND | rainbow hot spring, steam |
| 5 | Giant Sequoias | N America | GRASSLAND TAIGA LUSH | grove of enormous trunks |
| 6 | Torres del Paine | S America | TUNDRA TAIGA PLAINS | three granite towers (counts as peak) |
| 7 | Salar de Uyuni | S America | SALT_FLATS DESERT | white polygon flat, cactus island |
| 8 | Iguazu Falls | S America | LUSH GRASSLAND MUDDY | wide horseshoe falls (adds fresh water) |
| 9 | Perito Moreno Glacier | S America | TUNDRA PERMAFROST ICE TAIGA | blue ice wall |
| 10 | Galapagos Islands | S America | OCEAN_TROPICAL SEA_TROPICAL (water) | volcanic islets |
| 11 | Matterhorn | Europe | TUNDRA TAIGA PERMAFROST JAGGED ROCKY | pyramidal horn (counts as peak) |
| 12 | Maelstrom (Moskstraumen) | Europe | COAST_POLAR SEA_POLAR COAST (water) | whirlpool |
| 13 | Cappadocia | Anatolia | ROCKY PLAINS BARREN | fairy chimneys |
| 14 | Tsingy de Bemaraha | Africa | SCRUB PLAINS LUSH | grey limestone blades |
| 15 | Richat Structure | Africa | DESERT DUNES | concentric rings, low relief |
| 16 | Dallol | Africa | SALT_FLATS DESERT | yellow-green acid terraces |
| 17 | Sossusvlei | Africa | DUNES DESERT | red star dunes, white pan, dead trees |
| 18 | Avenue of the Baobabs | Africa | SCRUB PLAINS | fat-trunked trees |
| 19 | Zhangjiajie Pillars | Asia | LUSH GRASSLAND MUDDY | sandstone pillar forest |
| 20 | Zhangye Danxia | Asia | ROCKY BADLAND BARREN | rainbow-striped ridges |
| 21 | Mount Kailash | Asia | JAGGED PERMAFROST TUNDRA ROCKY | striated snow pyramid (counts as peak) |
| 22 | Ha Long Bay | Asia | COAST_TROPICAL COAST (water) | karst islets |
| 23 | Chocolate Hills | Asia | GRASSLAND LUSH | many round hills |
| 24 | Heaven Lake (Mount Paektu) | Asia | TAIGA ROCKY TUNDRA | caldera lake (adds fresh water) |
| 25 | Bungle Bungle Range | Oceania | SCRUB PLAINS BARREN | striped beehive domes |
| 26 | Twelve Apostles | Oceania | COAST (water) | limestone sea stacks |
| 27 | Mount Erebus | Antarctica | ICE PERMAFROST | ice volcano, lava lake, steam |
| 28 | Great Blue Hole | Caribbean | COAST_TROPICAL SEA_TROPICAL (water) | dark blue circle in a reef |

## 2. Wonders of the Solar System (AS) - 18 candidates

Same mechanism, restricted by terrain to their body. All are placed (no quota). Only on maps made by a map script
that calls the natural-wonder placement (C2C_Sol does through the shared bonus placement - to be confirmed).

| # | name | body | terrain | model idea |
|---|---|---|---|---|
| 1 | Tycho Crater | Moon | LUNAR_HIGHLAND | rayed crater with central peak |
| 2 | Shackleton Crater | Moon | LUNAR_HIGHLAND LUNAR_REGOLITH | black permanently shadowed bowl, lit rim |
| 3 | Caloris Basin | Mercury | MERCURY | multi-ring impact basin |
| 4 | Maxwell Montes | Venus | VENUS_HIGHLANDS | radar-bright mountain massif |
| 5 | Olympus Mons | Mars | MARTIAN_ROCKY MARTIAN_PLAINS MARTIAN_BARREN | shield volcano with caldera and scarp |
| 6 | Valles Marineris | Mars | MARTIAN_ROCKY MARTIAN_BARREN MARTIAN_DESERT | canyon system |
| 7 | Great Red Spot | Jupiter | JUPITER | red storm oval (flat, alpha) |
| 8 | Loki Patera | Io | IO | black lava lake with glowing rim |
| 9 | Conamara Chaos | Europa | EUROPA | broken ice rafts, red-brown cracks |
| 10 | Valhalla Basin | Callisto | CALLISTO | bright centre, concentric rings |
| 11 | Saturn's Hexagon | Saturn | SATURN | hexagonal cloud pattern (flat, alpha) |
| 12 | Kraken Mare | Titan | TITAN | black hydrocarbon sea with islands |
| 13 | Tiger Stripes | Enceladus | ENCELADUS | blue fractures with ice plumes |
| 14 | Wunda Crater | Umbriel | UMBRIEL | dark crater with a bright ring floor |
| 15 | Great Dark Spot | Neptune | NEPTUNE | dark oval with white companion clouds |
| 16 | Geysers of Triton | Triton | TRITON | dark plumes on pink nitrogen ice |
| 17 | Halley's Comet | far outer system | OUTER_SOLAR_SYSTEM TRANSNEPTUNIAN_SPACE | dark nucleus, faint coma |
| 18 | Arrokoth | Kuiper belt | TRANSNEPTUNIAN_SPACE KUIPER_BELT_OBJECT | red contact binary ("snowman") |

## 3. Landmark buildings (AB)

- Generic line, any natural wonder (the 22 old ones too) in the city's reach: Sacred Landmark (Prehistoric) ->
  Pilgrims' Way (Classical) -> Landscape Painters' Colony (Renaissance) -> National Park (Industrial) -> World
  Heritage Site (Information); for space wonders: Planetary Park (Nanotech / Transhuman). Names subject to the survey.
- One special building per new wonder (46), each tied to that wonder alone, era chosen by its story.

## 4. Voices of the wild (AV): about 20 event stories around natural wonders (plot-picked triggers).

## 5. The Great Survey (AY)

A one-time decision popup for the human player in a game where none of the new wonders is on the map (a game started
before the pack, or a hand-built scenario map): "commission the survey" places them on wild plots (no improvement, no
resource, no city, spacing kept), "leave the maps as they are" never asks again. Needs a few Python functions.

## 6. Peoples (AP): about 12 civilizations and 16 leaders (list after the survey).

## 7. Spirit of the Age (AA)

On entering each era from Ancient to the Stellar era every civilization picks one of three spirits: an event-only
building in the capital with a modest empire-wide effect that lasts for that era and the next. Trigger: weight -1,
the era's gateway tech known, the next era's gateway tech not known (so a late save only gets its current era).

PROVEN 2026-11-13 (`scratchpad\era_gates.py`, closure over And/Or prerequisites of the 824 enabled techs): every era
has ONE gateway tech without which no tech of that era or a later one can be researched, so "knows the gateway" is
exactly "has entered the era":

| era | gateway tech | grid x | iCost |
|---|---|---|---|
| Ancient | TECH_SEDENTARY_LIFESTYLE | 19 | 74 |
| Classical | TECH_CLASSICAL_LIFESTYLE | 32 | 401 |
| Medieval | TECH_MEDIEVAL_LIFESTYLE | 41 | 1,040 |
| Renaissance | TECH_RENAISSANCE_LIFESTYLE | 50 | 2,208 |
| Industrial | TECH_INDUSTRIAL_LIFESTYLE | 61 | 4,925 |
| Atomic | TECH_ATOMIC_LIFESTYLE | 71 | 9,094 |
| Information | TECH_INFORMATION_LIFESTYLE | 86 | 19,246 |
| Nanotech | TECH_NANOTECH_LIFESTYLE | 99 | 35,299 |
| Transhuman | TECH_TRANSHUMAN_LIFESTYLE | 110 | 61,449 |
| Stellar (C2C_ERA_GALACTIC) | TECH_GALACTIC_LIFESTYLE | 123 | 122,420 |

The last playable tech is TECH_KARDASHEV_ASCENSION (x 137). Enabled techs per era: 94 / 59 / 54 / 59 / 67 / 102 / 79 /
85 / 76 / 51.

| era | spirits |
|---|---|
| Ancient | of Bronze / of the Plough / of the Tablet |
| Classical | of Empire / of Philosophy / of the Agora |
| Medieval | of Faith / of Chivalry / of the Guilds |
| Renaissance | of Discovery / of Humanism / of Reason |
| Industrial | of Steam / of Reform / of Capital |
| Atomic | of Mobilization / of the Welfare State / of Big Science |
| Information | of Networks / of Globalization / of Ecology |
| Nanotech | of Abundance / of Longevity / of Automation |
| Transhuman | of Minds / of the Body / of Exodus |
| Stellar | of the Swarm / of the Garden / of the Long View |

## 8. Outbound (AO)

No faster-than-light travel exists in this mod's endgame; the cosmos beyond Sol is reached slowly or by looking.
- about 10 wonders: interstellar probes, great telescopes, beacons (names after the survey);
- six named worldships (world-limited units): one-way action in a big city - citizens leave for another star for
  good, the owner gets a memorial building, later events bring news from the ship;
- about 14 events: probe reports and worldship letters.

## 9. Guide (AG): generated pages "Atlas 1-n", hints, great-people names.
