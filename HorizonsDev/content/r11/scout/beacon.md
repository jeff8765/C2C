# Domain `beacon` - the Beacon (artificial light)

Scout `r11-scout-matter`, 2026-11-28. Rows: `scout\candidates_r11-scout-matter.tsv` (domain `beacon`, 11 rows).
Sources: the LIVE tech files (core + `Horizons_TX`), names registry `r9\names_existing_r9.tsv`, tech pedias in the
game texts. Tools: `scout\r11-scout-matter\tt.py` (search / detail / pedia), `cands.py` (validates every row:
techs exist and are enabled, a free column after the cut-off and inside the era, type and name unused, ASCII).
Cut-off: decision 3 (column 24); all rows also pass the provisional column 30 (`CUT=24 python cands.py`: 0 errors).

## What exists (enabled; column)

Torches (bldg, Fire Making) - Oil Lamps 25 - Candle Making 28 - Lighthouse (bldg, Masonry), The Great Lighthouse
(Seafaring 31), Bell Rock Lighthouse (bldg, Sextant 66) - Signaling (11; its pedia already holds beacon chains:
Aeschylus, Han towers, Polybius) - Semaphore Lines 68 - Gas Lighting 73 - Electricity 76 - Incandescent Lighting 77 -
Laser 96 (hangs from Atomic Timekeeping only) - Photolithography 104 - Fiber Optics 106 - Organic Photonics 115
(OLED Lamps) - Adaptive Optics 117 - Weaponized Lasers 119 - Holographics 126 - Amplified Wavelengths 130 - Photon
Thermodynamics 130 - Photonic Satellites 144 (Statite Mirror Swarm) - Beamed Propulsion / Directed-Energy Deflection
145 - Interstellar Laser Links 153 - Artificial Stars 161. The Lens thread (Catoptrics, Achromatic Lenses,
Spectroscopy, Adaptive Optics, Exo-Earth Imaging) is about seeing, the Engine about power.

Searched: lamp, light, candle, lantern, laser, lumin, beacon, lighthouse, illumin, photon, LED, neon, fluoresc, arc,
Fresnel, maser, kerosene, lightsail, searchlight (names, types, pedia full text, all content kinds).

## Candidates in historical order

1. **Street Lighting** (Ren, A) - Paris lanterns 1667 (La Reynie), Amsterdam 1669, London 1680s; to Gas Lighting and
   Modern Policing. The city at night becomes public space.
2. **Argand Lamp** (Ren, B) - Argand 1784, Carcel 1800; reflector lighthouses (Bell Rock 1811); to Gas Lighting.
3. **Lighthouse Optics** (Ind, A) - Fresnel lens 1822/Cordouan 1823, lighthouse boards; to Coast Guard (US
   Lighthouse Service merged into it 1939). Gives the lighthouse buildings a home and the Coast Guard an ancestor.
4. **Arc Lighting** (Ind, A) - Davy c. 1808-10, South Foreland 1858, Paris 1878, Cleveland 1879; to Incandescent
   Lighting (Edison "subdivided" the arc) and Motion Pictures (arc projectors).
5. **Gas-Discharge Lamps** (Atom, A) - neon 1910, sodium 1932, fluorescent 1938; to Laser (He-Ne laser is a discharge
   tube; ruby laser pumped by a flash lamp). Gives Laser its first ancestor in lighting.
6. **Laser Ranging** (Atom, B) - Apollo 11 reflector 1969, LAGEOS 1976, lidar; to Satellite Navigation, Autonomous
   Vehicles.
7. **Laser Machining** (Atom, A) - CO2 laser 1964, laser cutting 1965-67, laser sintering 1986; to 3D Printing,
   Rapid Prototyping.
8. **Solid-State Lighting** (Info, A) - red LED 1962, blue LED 1989-93 (Nobel 2014); to Vertical Farming (LED plant
   factories).
9. **Inertial Confinement Fusion** (Info, B) - Nuckolls 1972, NIF ignition 5 Dec 2022; to Fusion.
10. **Circadian Lighting** (Nano, B) - melanopsin cells 2002, ISS day-cycle LEDs from 2016; to Deep Space Colonies.
11. **Orbital Reflectors** (Trans, B) - Oberth 1923, Ehricke's Soletta, Znamya 2 1993, Mars pole mirrors (1993
    proposal); to Planetary Terraforming.

## The thread I would pick (8)

Street Lighting - Lighthouse Optics - Arc Lighting - Gas-Discharge Lamps - Laser Machining - Solid-State Lighting -
Circadian Lighting - Orbital Reflectors. Six eras, Renaissance to Transhuman; each step is a new way to make light do
work in a city (public night, the coast, the first electric light, the discharge tube that became the laser, light as
a tool, the lamp that grows food, light that keeps bodies in time, sunlight steered onto a world). Arc Lighting and
Gas-Discharge Lamps repair odd spots: the bulb gets its forerunner and Laser stops hanging from a clock tech alone.
Argand Lamp, Laser Ranging and Inertial Confinement Fusion are good spares (ICF only if the Engine has no fusion step).

## What the thread gives a city in SPACE

An orbital megacity has no night sky, no dawn and no weather; light is infrastructure there. Late Beacon content:
circadian daylight grids (health and happiness per citizen), LED farm decks (food), orbital reflectors and the moved
Martian Orbital Mirror Array (food / production for planetary colonies), laser machining yards (production).

## Besides buildings

- **Units:** Lamplighter (cheap worker that adds a night-safety building effect), Lightship and Lighthouse Tender
  (naval workers / vision), Lidar Survey Aircraft (recon), Searchlight Battery as a defensive unit.
- **Civics / projects:** a "Lighting Ordinance" in the city-services or WELFARE category (crime down, upkeep up);
  project "Night Lights of the World" (all cities lit: culture); project Znamya-type orbital mirror test.
- **Promotions / quest:** "Lighthouse Pilot" naval promotion (coast movement); quest "Light the Coast" (Fresnel lens
  in N coastal cities -> Lighthouse Board NW). Resource: none needed (rare earths phosphors exist under Rare Earth
  Processing).

## Doubts

- Signaling (prehistoric, column 11) already holds beacon chains, so the thread cannot start in the Classical era
  without a duplicate; it starts in the Renaissance.
- Street Lighting's `to` Modern Policing is defensible (same 1667 office) but softer than Gas Lighting.
- National Ignition Facility already sits under Controlled Plasma; ICF would mostly move content - rank B for that.
- Laser Machining and Laser Ranging both hang from Laser (96); the weave may want to spread their columns.
