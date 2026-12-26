# Batch BY - Wonders II (round 9 "Firmament"): notes

18 World Wonders of the Transhuman era for orbital cities: 12 structures (10 real proposals, 2 extrapolations)
and 6 institutions / events (4 resting on real history, 2 extrapolations). Everything is written by
`_work\gen_by.py` (one table); `_work\verify_by.py` checks the generated XML against the batch rules;
`_work\table_by.md` is the generated table (Type, technology, column, cost, gates, effect).

Last runs: `verify_by: 18 wonders, 0 problems`; `validate_r9.py staging\BY`: `ERRORS: 0  WARNINGS: 16` (see below).

## What the batch holds

| # | name | kind | technology (x) | cost | one-line effect |
|---|---|---|---|---|---|
| 1 | The Rubble-Pile Cylinder | structure | Deep Space Colonies (138) | 37855 mega | +50 production, +20 culture, +2 happy +2 health, 2 Engineers; deep space, asteroid field in reach |
| 2 | The Barycentric Time Office | institution | Pulsar Navigation (138) | 30330 | +40 gold +80 research, 2 Scientists, +3 percent research empire-wide; needs Pulsar Timing Station |
| 3 | The Voyager Rendezvous | event | Kuiper Belt Exploration (139) | 31530 | +40 research +120 culture, +3 happy, +35 tourism |
| 4 | The Sleepers' Trust | institution | Cryonics (140) | 32730 | +4 health +3 happy, +40 research +60 culture, Great Doctor 2 |
| 5 | Starwisp | structure | Smart Dust (140) | 32730 | +90 research +20 culture, +10 percent research, Great Scientist 3 |
| 6 | The Lightcast Terminal | structure (extrapolated) | Mind Uploading (141) | 33930 | +60 gold +40 research +40 culture, +2 happy, +10 percent great people |
| 7 | The Transit of Earth Expedition | event | Astrogation Constellation (141) | 33930 | +60 research +60 culture, +2 happy, Great Scientist 2, tourism; deep space, inner system in reach |
| 8 | The Callisto Expedition | structure | Abyss Colonization (142) | 35430 | +20 production, +80 research +40 culture, 2 Scientists, education; deep space, Callisto in reach |
| 9 | The Daisyworld Habitat | structure | Gaia Ecology (143) | 36930 | +6 health +3 happy, +30 research +40 culture, -25 air pollution |
| 10 | The Heliogyro Fleet | structure | Photonic Satellites (144) | 38430 | +30 production, +60 gold +40 research, +1 trade route; Lightsail Film Works +5 gold each |
| 11 | The Ice Cloak | structure (extrapolated) | Advanced Shielding (144) | 38430 | +40 defence, +25 bombard defence, +4 health +2 happy, +20 production, +30 research |
| 12 | The Great Fresnel Lens | structure | Beamed Propulsion (145) | 59855 mega | +40 production, +60 gold +80 research; Beamrider Terminals +4/+4 each; outer system, Beamrider Terminal, city > 60 |
| 13 | The Tribunal of Minds | institution (extrapolated) | Value Alignment (145) | 39930 | -15 percent maintenance, +40 research/culture/espionage, Great Statesman 2, -30 crime |
| 14 | The Earth Embassy | institution (extrapolated) | Sentient Earth (146) | 41430 | +80 gold +40 culture +40 espionage, +0.5 culture per citizen, +2 happy, +3 percent gold empire-wide |
| 15 | The Martian Polar Mirror | structure | Planetary Climate Engineering (147) | 53955 mega | +40 gold +60 research +40 culture; Martian colonies +5 gold +5 research each; deep space, inner system |
| 16 | Project Longshot | structure | Interstellar Precursors (147) | 43230 | +100 research +20 culture, 2 Scientists 2 Engineers, Great Engineer 3; needs Interstellar Dust Laboratory |
| 17 | Medusa | structure | Nuclear Pulse Propulsion (149) | 46830 | +60 production +40 research, +15 percent military production, 2 Engineers; outer / trans-Neptunian space, Deep Space Spacecraft Factory |
| 18 | The Mercury Quarry | structure | Mercury Disassembly (149) | 70155 mega | +60 production +80 gold; Mercurian Mass Drivers +5/+5 each; Mercury in reach, Swarm Feedstock Yard, city > 80 |

Counts: 18 World Wonders, all Transhuman; 12 both orbital categories, 6 deep space alone (each with a terrain or
feature gate). One wonder per technology; columns 138-149 used, 137 and 148 empty (see doubts). Per-citizen commerce
on exactly two (Earth Embassy culture 50; the second allowed one is unused). Megastructures above rule_WW (all
ending in 55, at most 1.5 x): Rubble-Pile Cylinder x1.25, Martian Polar Mirror x1.25, Great Fresnel Lens x1.5,
Mercury Quarry x1.5. WW cost ratings 2/0/1/3 as round 8's DS; `bNukeImmune` on all as the live space wonders.
Percent modifiers: at most one per wonder (Starwisp research 10, Lightcast great people 10, Medusa military
production 15; empire-wide: Time Office research 3, Earth Embassy gold 3). Trade routes: one wonder (Heliogyro).

## Sources of every historical claim

1. Rubble-Pile Cylinder: Miklavcic, Siu, Wright, Debrecht, Askari, Quillen, Frank, "Habitat Bennu: Design Concepts
   for Spinning Habitats Constructed From Rubble Pile Near-Earth Asteroids", Frontiers in Astronomy and Space
   Sciences 8 (published 3 January 2022), doi 10.3389/fspas.2021.645363 - University of Rochester; 300 m body to a
   cylinder of up to 3 km radius, carbon nanofibre container, ~2 m regolith shield, hollowed asteroids would not
   survive spin-up (frontiersin.org full text). Bennu a rubble pile: OSIRIS-REx results (general knowledge, widely
   reported; also the paper's subject).
2. Barycentric Time Office: TCB defined by the IAU in 1991 (Recommendation III, XXIst General Assembly), runs ahead
   of Earth-surface clocks by about 1.55e-8, about 0.49 s a year (en.wikipedia.org/wiki/Barycentric_Coordinate_Time).
   First millisecond pulsar 1982 (PSR B1937+21, Backer et al.) - general knowledge, not re-checked online: if a
   reviewer doubts it, drop the year.
3. Voyager Rendezvous: launches 1977; heliopause 25 August 2012 (V1) and 5 November 2018 (V2); RTG output falls about
   4 W a year, instruments switched off over time (search summary citing JPL / NASA releases, sciencealert,
   universetoday). The rendezvous itself is invented; the text says the probe is left on its way unharmed.
4. Sleepers' Trust: James Bedford (1893-1967), retired psychology professor, frozen 12 January 1967, first person
   cryopreserved, still preserved (Wikipedia "James Bedford", Guinness World Records, Berkeley alumni magazine). The
   company that keeps him is NOT named (living company). "Hundreds have followed" - widely reported figure (about
   500 by the 2020s), not checked against one source: soften if a reviewer wants.
5. Starwisp: Forward, "Starwisp: An Ultra-Light Interstellar Probe", Journal of Spacecraft and Rockets 22 (1985)
   345-350; Landis 2000 (AIAA "Microwave Pushed Interstellar Sail: Starwisp Revisited") on absorption/heating
   (en.wikipedia.org/wiki/Starwisp; centauri-dreams.org). Forward at Hughes Aircraft 1956-1987, lived 1932-2002
   (Physics Today obituary; SpaceNews). Speeds in the sources differ (10 to 20 percent of light): the text says "a
   large fraction".
6. Lightcast Terminal: extrapolation, no historical claim.
7. Transit of Earth: transits of Earth seen from Mars on 11 May 1984 and 10 November 2084, the Moon usually seen too
   (en.wikipedia.org/wiki/Transit_of_Earth_from_Mars). Venus transit expeditions of 1761/1769 (Siberia, Hudson Bay,
   Tahiti), Cook at Tahiti on 3 June 1769 - general history (Cook's date also in batch BS's text and live PJ's
   Transit of Venus project).
8. Callisto Expedition: NASA RASC "Human Outer Planet Exploration" (HOPE) study, Troutman (Langley) and Bethke,
   2002-2003, STAIF 2003; Callisto chosen for lower radiation than Europa, launch 2045 or later, round trip under
   five years, three crew on the surface at least 30 days, ISRU propellant plant, teleoperated Europa submarine;
   bimodal NTR, MPD and fusion options (ntrs.nasa.gov 20030063128 and search summary). The submarine detail is in
   the presentation's requirements as summarised; full slides not read.
9. Daisyworld: Watson and Lovelock, "Biological homeostasis of the global environment: the parable of Daisyworld",
   Tellus B (1983) (en.wikipedia.org/wiki/Daisyworld). The habitat is an extrapolation and says so.
10. Heliogyro: MacNeal, "The Heliogyro: An Interplanetary Flying Machine", Astro Research Corporation report for
    NASA, March 1967 (ntrs.nasa.gov 19670018298); JPL's 1977 Halley rendezvous study chose a heliogyro over the
    square sail; solar-electric propulsion was preferred and costs ended the mission (thespacereview.com 1798,
    drewexmachina "missions to comet Halley"). Blade lengths differ between sources (7.5 or 12 km): text says
    "several kilometres".
11. Ice Cloak: extrapolation. Claims inside: the 1975 NASA (Ames/Stanford) summer study shielded its torus with lunar
    slag (Space Settlements: A Design Study, NASA SP-413, 1977 - general knowledge); hydrogen-rich material shields
    better than rock per mass (general radiation-shielding knowledge).
12. Great Fresnel Lens: Forward, "Roundtrip Interstellar Travel Using Laser-Pushed Lightsails", Journal of
    Spacecraft and Rockets 21 (1984) 187-195; 1000 km Fresnel lens of thin film rings at about 15 AU (between
    Saturn and Uranus), solar-powered lasers in the inner system, staged sail for braking and return
    (ar5iv 1506.09214 review; centauri-dreams.org "Beamed Sail Concepts Over Time"). One later account gives 10,000
    km; the text keeps the 1000 km of the reviews.
13. Tribunal of Minds: extrapolation, no historical claim.
14. Earth Embassy: extrapolation, no historical claim.
15. Martian Polar Mirror: Zubrin and McKay, "Technological Requirements for Terraforming Mars", AIAA-93-2005 (1993),
    Martin Marietta / NASA Ames; mirrors "on the order of 100 km radius" to vaporise the south polar CO2, about
    200,000 tonnes of solar-sail material, aluminium refinable from asteroids or Martian moons (read in the paper's
    abstract, marspapers.org/paper/Zubrin_1993_3.pdf).
16. Project Longshot: US Naval Academy with NASA, 1987-1988, report NASA-CR-184718 (Beals et al. 1988); ICF of
    He-3/D pellets, 300 kW fission reactor, 396 t, about a century, orbit at Alpha Centauri B, 250 kW laser
    (en.wikipedia.org/wiki/Project_Longshot). Daedalus (BIS, 1973-1978) a flyby - general knowledge.
17. Medusa: Solem, Los Alamos report LA-12189-MS (October 1991) and "Medusa: Nuclear Explosive Propulsion for
    Interplanetary Travel", JBIS 46 (1993) 21-26; sail ("spinnaker") ahead on cables, charges between ship and sail,
    the ship reels itself in generating electricity, jellyfish comparison (centauri-dreams.org 2024-04-17, fas.org
    copy of the report, Wikipedia "Nuclear pulse propulsion"). Orion contrast: Project Orion page (Wikipedia).
18. Mercury Quarry: Dyson 1960 (Science, "Search for artificial stellar sources of infrared radiation") - general
    knowledge; Armstrong and Sandberg, "Eternity in six hours", Acta Astronautica 89 (2013) 1-13, with Armstrong's
    2012 talk (gizmodo.com 5902205: Mercury, ten-year surges, about four cycles). The FHI preprint could not be
    fetched (host gone), so the "few decades" figure rests on the Gizmodo summary of Armstrong's talk.

## Subjects given up (another round-9 batch staged them first)

My first list (all name-searched free at the time) lost ten subjects when the other batches' files appeared at
19:44-19:54; decision 5 gives a staged subject to its batch, so I replaced them:
Pearson's Lunar Elevator, The Astrochicken Hatchery, The Hypertelescope, The Lost Crews Memorial (Fallen Astronaut)
-> BX; The Receiving Laboratory (Apollo LRL) and The Minor Planet Names Board (IAU naming) -> BS (Orbital Sample
Receiving Facility, Bureau of Planetary Charts); The Grand Tour Liner and The Magsail Fleet -> BE (Office of the
Planetary Tour, Magsail Freight Office); The Gravity Tractor -> BM (Tractor Rescue Station); Project Orion -> BE
(Pulse Freighter Roadstead tells Orion's history). Ehricke's Androcell was dropped earlier: not verifiable at a source.

## For the coordinator (seen while checking, not mine to fix)

* BX and BQ both stage a hypertelescope (BX "The Hypertelescope Flotilla", BQ "The Hypertelescope") and both a KEO
  wonder (BX "KEO", BQ "KEO" - an EXACT display-name clash).
* BS's "Office of the Interplanetary Almanac" (pulsar navigation) is near my Time Office (time standard, TCB); I
  kept mine because the subjects differ (position vs. time) - a reviewer may disagree.

## Validator warnings (all understood)

* R9-W4 (6): Astrogation Constellation, Beamed Propulsion, Interstellar Precursors, Kuiper Belt Exploration,
  Nuclear Pulse Propulsion, Photonic Satellites already carry orbital wonders. Guide 6.9 says "prefer" 0; after
  ten subjects went to other batches these were the honest homes left for the subjects.
* R9-C2 (4): the four megastructures above.
* R9-E13 (4): GlobalBuildingExtraCommerces (+4 to +5 a building on Lightsail Film Works, Beamrider Terminals,
  Martian colonies, Mercurian Mass Drivers) - scale with how many the player owns, as live L5 Colony / OW wonders do.
* R9-W6 (2): gates TERRAIN_CALLISTO (Callisto Expedition) and TERRAIN_MERCURY (Mercury Quarry) are not in guide
  6.7's list; both are used by live orbital buildings (9 and 21 in orbital_buildings_now_r9.tsv; Sailbeam Array
  gates on MERCURY), and `slots_check_r9.py` section 4 lists no BY building as unbuildable.
## Doubts

* Empty columns 137 (Transhuman Lifestyle) and 148 (Lunar Megastructures, Self-Replicating Machines): the leisure
  and lunar subjects I had went to BE and BX. Two columns hold two wonders (138, 140, 141, 144, 145, 147, 149).
* Only one per-citizen commerce is used (Earth Embassy); the batch may carry a second.
* The Callisto Expedition and the Transit of Earth Expedition are gated on terrain near a body (CALLISTO, INNER):
  whether the Sol map puts those plots in a deep-space city's reach is as for live gates (Sailbeam uses MERCURY,
  Daedalus JUPITER); not tested in the game.
* Art: `art_BY.tsv` has an icon and a splash for each of the 18 (36 rows).
