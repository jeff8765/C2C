# Domain `harbor` - the Harbor (ports and coastal works)

Scout: `r11-scout-work`, 2026-11-28. Rows: `scout\candidates_r11-scout-work.tsv` (domain `harbor`, 10 rows). Method,
grid and cut-off as in `guild.md`. Kept apart from the Keel (ships): here the shore, the port and works at sea. The
Venetian Arsenal (shipyard) is proposed in the Guild domain instead.

## What exists (enabled; column)

| tech | era | col | what it holds (port content) |
|---|---|---|---|
| Boat Building / Masonry / Sailing / Seafaring | Preh.-Anc. | 13-31 | River Port, Lighthouse; **Harbor, Harbormaster's Office, Pier, The Great Lighthouse** |
| Ship Building / City Planning / Canal Systems | Classical | 35-40 | Shipyard; Port; Gondola Canals |
| Compass / Full-Rigged Ships (r8) / Navigation | Med.-Ren. | 54-59 | Commercial Port; **Trinity House**; Navigation's pedia begins with "piloting" |
| Canal Locks (r7) / Economics / Sextant / Modern Policing (r7) | Renaissance | 62-69 | Canal du Midi; **Free Port**; Bell Rock Lighthouse; Thames Marine Police Office |
| Steam Power / Steel / Civil Engineering / Foreign Policy | Industrial | 71-79 | Dutch Dike, Steam Crane; **Drydock**; **Panama Canal; Suez Canal** |
| Sea Rescue (r8) / Coast Guard / Plastics | Atomic | 86-88 | Lifeboat Station; Coast Guard Station; **Offshore Platform** |
| Logistics / Containerization (r7) | Atomic | 90-91 | International Port; Container Terminal, Port of Rotterdam |
| Marine Architecture | Information | 119 | **Seastead, Ocean City, Khazar Islands** (floating cities exist) |
| space ports; (pack) | Atom.-Stellar | 98-160 | Baikonur, Spaceport America, Cislunar / Martian Spaceport; Guild of Harbour Pilots, Free Port Charter, Delta Works |

**Searched**: harbo(u)r, port, dock, pier, quay, wharf, mole, breakwater, lighthouse, beacon, pilot, dredg, canal,
dike, polder, reclam, tide, offshore, float, seastead, spaceport, launch, landing; texts for Caesarea, Portus,
Livorno, Trinity House, Cordouan, Zuiderzee, San Marco. Plenty of port buildings; no port tech between 31 and 91.

## Candidates in historical order

1. **Artificial Harbors** (Classical, A) - Caesarea 22-10 BCE, Portus 42 CE. from Waterproof Concrete (+Ship
   Building); to Famine Relief (Claudius built Portus for Rome's grain).
2. **Pilotage** (Renaissance, B) - Trinity House 1514, seamarks 1566, Waghenaer 1584. from Cartography (+Printing
   Press); to Navigation.
3. **Free Ports** (Renaissance, A) - Livorno's Livornine 1591-93, Marseille 1669, Singapore 1819. from Banking
   (+Full-Rigged Ships); to Toleration, Economics.
4. **Enclosed Docks** (Renaissance, A) - Rotherhithe c. 1700, Liverpool 1715, West India Docks 1802. from Canal
   Locks (+Mercantilism); to Modern Policing (the Marine Police of 1798).
5. **Lighthouse Optics** (Industrial, B) - Eddystone 1759, Bell Rock 1810, Fresnel 1822, South Foreland arc light
   1858. from Sextant (+Physics); to Electricity.
6. **Steam Dredging** (Industrial, A) - the Clyde, Bentham's dredger, Suez 1869, Kiel, Panama. from Steam Power
   (+Canal Locks); to Civil Engineering.
7. **Coastal Engineering** (Atomic, A) - Lorentz's tides, Afsluitdijk 1932, Delta Works, Kansai 1994. from Civil
   Engineering (+Statistics); to Marine Architecture.
8. **Offshore Engineering** (Atomic, B) - Gulf of Mexico 1947, Ekofisk, Troll A, Vindeby 1991. from Oil Drilling
   (+Steel); to Ocean-Floor Mining, Renewable Energy.
9. **Ocean Launch Platforms** (Information, B) - San Marco 1967, sea launches from 1999, booster barges 2016. from
   Astronautics (+Satellites); to Reusable Launchers.
10. **Lunar Landing Fields** (Nanotech, B) - Apollo 12 and Surveyor 3 (1969), robot-built pad in Hawaii (2015).
    from Lunar Bases (+Reusable Launchers); to Lunar Colonization, Lunar Tourism.

## The thread I would pick (8)

Artificial Harbors - Free Ports - Enclosed Docks - Lighthouse Optics - Steam Dredging - Coastal Engineering -
Offshore Engineering - Lunar Landing Fields (Ocean Launch Platforms as the 9th). Six eras. Why: the port is the
pack's most-built and least-researched subject; each step moves a famous existing building or tech forward (Portus
and Rome's grain, the Livornine and toleration, dock theft and the first police, lighthouse arc lights and the
generator, dredgers and the ship canals, the Dutch tide computations and sea-built cities).

**In space:** the harbour becomes the spaceport. Lunar Landing Fields give lunar and orbital cities a Lunar Harbor
Master (more trade routes, cheaper landings, protection from dust-damage events); Ocean Launch Platforms let a
coastal Earth city launch like a spaceport; an "Orbital Free Port" on the existing Lunar Trade suits 300+ habitats.

## Besides buildings

* **Units**: Urinatores (Roman divers: salvage, harbour building), Dockers, Dredger (worker that deepens coast or cuts
  a canal), Lightship, Booster Recovery Barge, Pad Construction Rover.
* **Improvements / civic**: Breakwater, Polder, Seamarks; civic "Free Port" (Foreign category: more foreign routes).
* **Event / project**: "The Great Flood of 1953" storm-surge chain that Coastal Engineering ends; team project "Ship
  Canal" (opens an inter-sea route per map, beside the existing Suez / Panama wonders).

## Doubts

* **Cross-scout duplicates**: `TECH_HZ_LIGHTHOUSE_OPTICS` (scout-matter, `beacon`, to Coast Guard) and
  `TECH_HZ_OFFSHORE_ENGINEERING` (scout-matter, `fathom`, to Marine Architecture, Ocean-Floor Mining) were found
  independently with the same Types; keep one row of each (the `to`s can be merged).
* **Lighthouse Optics -> Electricity** is true (generators first worked in lighthouses) but Electricity is broad.
  **Pilotage** overlaps Navigation's pedia, and Trinity House already sits at Full-Rigged Ships (B).
* Floating cities NOT proposed (Marine Architecture holds Seastead); container ports are Containerization's;
  drydocks dropped (no honest `to`). **Lunar Landing Fields** is close to Lunar Bases / Colonization.
