# Watch list: our strong buildings (2026-12-13) - NOT changed

The user's decision (2026-12-13): "buff the weak buildings and keep an eye on the strong ones but not change them absent
a compelling reason". The building raise (`README.md` here) touched only weak buildings. This list is the "keep an eye
on" half: every building of ours that the balance audit (`content\audit\balance\BALANCE_AUDIT.md`) flags OVERPOWERED,
i.e. above the 95th percentile of core C2C buildings of its class and era in modelled value per 1,000 iCost. Numbers
from `content\audit\balance\building_values.tsv` after the raise (the raise moved none of them; it created no new
OVERPOWERED building). "x p95" = value per 1000 / peer p95.

Nothing here is a compelling reason by itself: the model has known blind spots for exactly these groups (below).

## 1. Megacity / space content - by design
Round 3's colony cores and orbital wonders (OH / OW), round 6's outbound wonders (AO), FutureBuildings7's body
megaworks and the space-only FB10 wonders. They are valued at 300 citizens (round 9's rule for space-only content), so
per-citizen and percent tags read huge; round 3 sized them for 300-450-citizen habitats on purpose.

| building | batch | x p95 | main parts |
|---|---|---|---|
| Tsiolkovsky's Greenhouse | r03 OW | 8.2 | per-citizen food (YieldPerPopChanges), global health |
| Sunward Habitat Shell | r03 OH | 4.1 | colony core: flat yields + TechYieldChanges, per-citizen happiness |
| Habitat Belt / Habitat Constellation | r03 OH | 2.8 / 2.4 | colony cores |
| Zero-G Assembly Halls, Swarm Fabrication Commons, Cylinder Archipelago, Spindle Workshops, Ring Colleges, Freefall Institutes, Ring Bazaar, Swarm Academy, Swarm Bourse, Inter-Habitat Exchange | r03 OH | 1.0-2.1 | per-citizen yields / commerce |
| Lunar Ark, Starshade Flotilla, Sailbeam Array, Project Daedalus | r06 AO | 1.6-2.4 | per-citizen + empire-wide commerce |
| Great Lightsail Regatta, Noordung's Wheel, Kalpana One, Droplet Curtain | r03 OW | 1.2-2.0 | per-citizen happiness / health / commerce |
| FB7 megaworks (Habitat Swarm, Closed-Carbon, Freefall Alloy, Crustal Extraction, Deep Atmosphere, High-Pressure Forge; and the Transhuman rung) | FutureBuildings | 1.2-1.4 | +300 % / +130 % production chains (Aug 2026 lever, accepted then) |

Playtest: a space city's real output against an Earth city of the same era (the Aug 2026 target was parity, not
domination); whether a 300-citizen habitat is reached at all before these unlock.

## 2. Late wonders against a thin core baseline
Nanotech / Transhuman / Galactic World Wonders of ours sit above a core baseline of only 20-33 wonders once Pepper2000's
under-costed space wonders are left out (TRA p95 = 8.9 per 1000). Several are space-only wonders whose EMPIRE-WIDE
effects the model also values at 300 citizens per city - an overstatement, because the other cities are Earth cities.

| building | batch | x p95 | reading |
|---|---|---|---|
| **The Free-Fall Olympiad** | FutureBuildings (FB10) | **3.8** | **the one to check.** +10 % great-people rate in every city, +3 happiness everywhere, +4 here, +60 culture, 2 celebrity slots, +15 tourism, at 29,255. Two thirds of its modelled value is the global GP modifier and global happiness valued at 300-citizen cities (model artefact); the rest is still a strong Transhuman wonder. |
| Registry of Sol-Born Nations, Trojan Deep-Time Vault | FB10 (NW) | 1.8 / 1.6 | same pattern: +10-15 % global GP rate valued at 300 citizens |
| Clarke Ring, Lagrange Concord, Kessler Reclamation, Skyhook Terminus, Interplanetary Clearing House | FB10 | 1.0-1.7 | global happiness / trade routes |
| Vernadsky Biosphere, Enceladus Abyssal Observatory, Universal Constructor | r07 TD | 1.0-2.0 | per-citizen / global commerce, FreeBuilding |
| Great Orbital Exposition, Fallen Astronaut Memorial | r09 BX | 1.3-1.4 | |
| TAU Mission, 100 Days Mission, Common Heritage Fund, Great Restoration | r08 DV / r02 FW / r11 PH / r08 DG | 1.0-1.1 | |

Playtest: the Olympiad's great-people output and happiness in a real empire against the Transhuman core wonders;
whether the AI builds it (it is limited, see the AI audit: limited wonders rarely get a value line).

## 3. Legacy national wonders (batch HL) - capstone reward the user asked for
On 2026-11-18 the user asked to make the capstone wonders "worth quite a bit" (Valley of the Kings / Las Vegas Strip
style); the Legacy wonders are that reward and were raised to 1.5 x their unlock investment (`content\balance\capstones`).

| building | era | x p95 |
|---|---|---|
| Pioneers of Computing | ATO | 3.0 |
| Museum of Flight | ATO | 2.7 |
| House of Tablets | ANC | 2.4 |
| Legacy of the Roman Engineers | CLA | 1.9 |
| Megalithic Heritage Trail | ANC | 1.5 |
| Frontiers of Physics (a free tech), Ironmasters' Institute | INF / IND | 1.1 |

Also capstone-like: Beveridge Committee (r11 RA, 1.4). Playtest: they should feel like a reward, not decide the game;
compare the turn the first Legacy wonder is built with the turn its unlock wonders were finished.

## 4. Crime / disease buildings - on par with core's best individually, watch the stack
Rounds 7 (TJ justice, TM medicine), 8 (CH, CN, XA), 11 (RY, RD) and 14 (NP) add ordinary buildings that each remove
15-20 crime or disease a turn (steady state about 175-280 points), plus happiness or health. Each one is priced by the
model like a core Police Station / Hospital, which are themselves at the top of core (98th-100th percentile), so they
read OVERPOWERED (x1.0-1.7 of p95): Settlement Upgrading Office 1.7, Legal Aid Office 1.7, Union Hiring Hall 1.6, Assize
Court 1.4, Grand Boulevard 1.3, Police Radio Room 1.3, Child Guidance Clinic, Board of Health, Vaccination Station,
Special Branch Office 1.2, Coroner's Office 1.1, Disarmament Depot 1.1, Infirmary, Judge Advocate's Office, Juvenile
Court, Isolation Hospital 1.0.

The stack: summed over all buildable ordinary Earth buildings, ours add 1,262 points of crime + disease reduction per
turn to core's 4,860 (+26 % over all eras), but it is concentrated: Medieval +67 %, Renaissance +36 %, Industrial
+53 %, Atomic +57 % (Medieval to Atomic together +52 %), Transhuman only +6 % (by building era; counted from
`building_values.tsv` and the loaded XML; the coordinator's ~40 % sits between the two readings). Crime and disease are C2C's main brake on large cities, and the
ladder model prices the FIRST points of reduction the highest; with every building of both packs a city may sit at
zero crime / disease for most of the game.

Playtest: crime and disease levels of a large Industrial-Atomic city with all available buildings; whether the
crime / disease threshold buildings (BUILDING_CRIME_*, BUILDING_DISEASE_*) ever appear; whether police / health
specialists still matter.

## 5. Others
Gutenberg's Press (r01 HR, 1.5) and Tower of the Winds (r01 HC, 1.1): FreeBuilding in every city (a free copy of an
ordinary building), Cafe Procope (r07 TH, 1.2): +1 happiness from every coffee house, Divje Babe Flute (r01 HP, 1.3):
prehistoric FreeBuilding. These follow core precedents (Stonehenge, Great Library); watch only if a free building
turns out to be one that would otherwise be skipped.

## What a playtest should look at (summary)
1. One space colony city against one Earth city of the same era: output, growth to 300 citizens.
2. The Free-Fall Olympiad's real effect against the core Transhuman wonders.
3. The turn the Legacy wonders arrive and how much they swing the game.
4. Crime / disease of a big Industrial-Atomic city with every building built.
5. AI side: whether AIs build the raised buildings now (the raise filled production where it fit, the AI's decisive
   build call sees production first).
