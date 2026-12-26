# Review of batch BY "Wonders II" (18 World Wonders, Transhuman) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - two wonders replaced (a repeat of BC's calendar subject, and an extrapolated
filler beside a live water shield) by two of the free seeds, which also fill the empty column 148; Medusa's
military-production modifier redirected to ships; three partner-commerce bonuses cut to 5 per copy (decision 12);
six pedia texts corrected after the fact check. All changes in `staging\BY\_work\gen_by.py` (marked `review`).

Runs after the changes:
* `python staging\BY\_work\gen_by.py` -> `BY: 18 World Wonders (13 structures, 5 institutions/events)`
* `python staging\BY\_work\verify_by.py` -> `columns used: 138:1 139:1 140:2 141:2 142:1 143:1 144:1 145:2 146:1
  147:2 148:2 149:2; empty Transhuman columns: 137` / `verify_by: 18 wonders, 0 problems`
* `python content\r9\tools_wip\validate_r9.py staging\BY` -> `ERRORS: 0  WARNINGS: 18` (R9-W4 x6 accepted: a
  preference only; R9-C2 x5 megastructures; R9-E13 x4 partner commerce, all now at most 5 per copy; R9-W6 x3 gates,
  judged below)
* `python content\r9\tools_wip\names_r9.py --batch BY` -> `batch BY: 0 clash(es)`

## What I changed (old -> new)

1. **The Barycentric Time Office (Pulsar Navigation, institution) -> Pearson's Lunar Elevator (Lunar
   Megastructures, structure)**, `BUILDING_HZ_PEARSONS_LUNAR_ELEVATOR`. The Time Office "keeps the common clock and
   calendar of the habitats ... across light-lag": that is BC's staged Keepers of the Calendar ("the reckoning of
   days across light-lag"), and its pulsar half is BS's Office of the Interplanetary Almanac; BC and BS staged first
   (decisions 12, 16). The elevator is a free seed (Pearson 1975/1978), honest on Lunar Megastructures, which had no
   BY wonder. Near-Earth only (`MAPCATEGORY_CISLUNAR` + vicinity gate `TERRAIN_CISLUNAR_SPACE`, R9-M1), needs a
   Lunar Transfer Terminal (live, Nanotech, cislunar). Cost rule_WW at cost_col 121 x 1.25 = 56255 (a cable
   ~56,000 km long is a megastructure). Effects of the same size without the empire-wide research modifier:
   production 40, gold 60, research 40, 2 Engineers. Pearson died in 2021 (Wikipedia; ISEC tribute), so the
   display name carries no living person.
2. **The Ice Cloak (Advanced Shielding, extrapolated) -> The Astrochicken Hatchery (Self-Replicating Machines)**,
   `BUILDING_HZ_ASTROCHICKEN_HATCHERY`. The Ice Cloak was an invented habitat shield close to the live Asteroid
   Water Shield (Shielding, two columns earlier) and gave a World Wonder +40 defence / +25 bombard defence, which
   decision 15 wants kept down. Dyson's Astrochicken (1979) is a free seed and the honest subject of
   Self-Replicating Machines, which had no orbital building at all. Cost rule_WW at cost_col 121 = 45030; effects
   of the same size moved to science: production 30, gold 20, research 70, +2 happiness, Great Scientist 2.
3. **Medusa: `iMilitaryProductionModifier` 15 -> `UnitCombatProdModifiers` UNITCOMBAT_NUCLEAR_SPACESHIP 15**
   (engine reason in `REVIEW_BX.md` item 2: no space warship has `bMilitaryProduction`). Strategy: "Nuclear
   Spaceships are built faster".
4. **Partner commerce (decision 12, at most 5 per copy):** Great Fresnel Lens per Beamrider Terminal 4 gold + 4
   research -> 3 + 2; Martian Polar Mirror per Martian colony 5 + 5 -> 3 + 2; Mercury Quarry per Mercurian Mass
   Driver 5 + 5 -> 3 + 2. Heliogyro Fleet (5 gold per Lightsail Film Works) unchanged. Summaries updated.
5. Texts after the fact check:
   * Rubble-Pile Cylinder: "an asteroid some 300 metres across" -> "a few hundred metres across" (the paper's model
     body has a 300 m radius; the cylinder up to 3 km radius - "kilometres wide" stays).
   * Starwisp: "weighing only grams" -> "weighing almost nothing" (sources give a 1 kg mesh in Landis's version; the
     original figure was not found).
   * Callisto Expedition: "A crew of three" -> "A crew" (crew size differs between sources); "a round trip of under
     five years" removed (not found); "a launch in 2045 or later" -> "a crewed launch in 2045" (NASA report: cargo
     2041, crew 2045).
   * Heliogyro Fleet: "rising costs ended the mission before it flew" -> "the mission never flew" (the sources say
     solar-electric propulsion was preferred; nothing on costs).
   * Project Longshot: "a magnetic chamber" -> "a chamber" (the magnetic chamber is not in the source).

Not changed, judged sound: the four other megastructure costs (Rubble-Pile Cylinder, Great Fresnel Lens 1,000 km,
Martian Polar Mirror ~100 km radius, Mercury Quarry - all real megastructures); the Earth Embassy's per-citizen
culture (the batch's only one; the second allowed one stays unused); the three extrapolations left (Lightcast
Terminal, Tribunal of Minds, Earth Embassy) each follow honestly from their technology and repeat nothing live.

## Gates (the authors' doubt; R9-W6)

Read in `Assets\Modules\Pepper2000\P2K_CIV4TerrainInfos.xml`: TERRAIN_CALLISTO and TERRAIN_MERCURY carry
`MAPCATEGORY_SOLAR_SYSTEM` and `bFound` 1, so a deep-space colony can stand on Callisto or Mercury itself and work
those plots (`CvCity::isValidTerrainForBuildings`, CvCity.cpp 20190: any owned plot of the city's `plots()` with
that terrain). Live precedent: Sailbeam Array and 20 other orbital buildings gate on MERCURY. TERRAIN_INNER_SOLAR_
SYSTEM (Transit of Earth, Martian Mirror) and OUTER / TRANSNEPTUNIAN (Fresnel Lens, Medusa) are open-space terrains a
deep-space city stands on. All reachable; the player's own map is a game test.

## Repeats and links (step 2-3)

* Replaced: Time Office, Ice Cloak (above).
* Kept, with my judgement: **The Sleepers' Trust** on Cryonics beside the live Cislunar Cryonic Body Storage and
  Triton Cryostasis Vaults (same technology) - the Trust is the custodian institution that takes over sleepers whose
  keepers failed, the live ones are storage; plainly different angle (decision 12), but it is the closest call of
  the batch. **The Heliogyro Fleet** on Photonic Satellites beside the live Great Lightsail Regatta (a race): a
  freight fleet, different. **Project Longshot** beside the live TAU Mission / Precursor Probe Program and Project
  Daedalus: a different, real design. **Medusa** beside BE's Pulse Freighter Roadstead (Orion): different design.
* BS's Office of the Interplanetary Almanac no longer has a neighbour here.

## Numbers (step 5)

Live comparisons (`showb.py`): the Great Lightsail Regatta (+2 happiness everywhere, +10 percent happiness per
citizen, +60 culture), the Lagrange Concord (-15 percent maintenance empire-wide, +3 happiness everywhere). Both
outclass any BY wonder in a megacity - a property of guide 5, not a batch outlier. Inside BY: flat commerce 90-160,
production at most 60, one percent modifier each; Starwisp (research 90 + 10 percent, GS 3) and the Mercury Quarry
(production 60, gold 80, partner bonus, gated at 80 citizens) are the strongest, none must-build; no pointless one.
No culture percent modifier in BY, so decision 13 changes nothing here.

## Fact checks (claim - source - verdict)

| wonder | claim | source | verdict |
|---|---|---|---|
| Pearson's Lunar Elevator (new) | Pearson independently, Acta Astronautica 1975; Moon 1978 (AIAA 78-1427); through L1 (~56,315 km from the near-side surface) or L2 with counterweight; Kevlar-class fibres enough, no taper; NIAC 2005 "technically feasible"; Pearson died 27 Jan 2021 | Wikipedia "Lunar space elevator", "Jerome Pearson"; ISEC newsletter March 2021 | true |
| Astrochicken Hatchery (new) | Dyson, Disturbing the Universe 1979; name from a remark in Adelaide; 1 kg; biology + AI + microelectronics; grown, grows a solar collector powering an ion drive; feeds on moons and rings; idea traced to von Neumann 1948; Dyson died 2020 | Wikipedia "Astrochicken" (Dyson's death: common record) | true |
| Rubble-Pile Cylinder | Miklavcic, Frank et al., U. of Rochester, Frontiers 3 Jan 2022; 300 m radius body, cylinder up to 3 km radius; carbon nanofibre; ~2 m regolith; hollowed body would not survive spin-up; Bennu a rubble pile | frontiersin.org 10.3389/fspas.2021.645363 | true; size wording corrected |
| Voyager Rendezvous | launches 1977; V1 heliopause 25 Aug 2012, V2 5 Nov 2018; about 4 W less a year; instruments switched off | Wikipedia "Voyager 1"; NASA blog and press via search | true |
| Sleepers' Trust | Bedford frozen 12 Jan 1967, 73, psychology professor, first cryopreserved, still kept (Alcor) | Wikipedia "James Bedford" | true |
| Sleepers' Trust | "hundreds have followed" | search: Alcor 234, Cryonics Institute 263 patients (2024) | true |
| Starwisp | Forward, J. Spacecraft and Rockets 22, 1985; microwave beam and lens; large fraction of light speed within days; Landis 2000 overheating | Wikipedia "Starwisp"; search summary | true; mass wording softened |
| Transit of Earth Expedition | transits 11 May 1984, 10 Nov 2084, Moon almost always seen too; 1761/1769 expeditions to Siberia, Hudson Bay, Tahiti; Cook at Tahiti June 1769 | Wikipedia "Transit of Earth from Mars", "Transit of Venus" | true |
| Callisto Expedition | HOPE, Langley/RASC 2002-03, STAIF 2003; Callisto outside the radiation; ~30-day surface stay; propellant plant; teleoperated Europa submarine; crewed launch 2045 | NTRS 20030063128 and slides via search | true; crew size and trip time removed |
| Daisyworld Habitat | Watson and Lovelock, Tellus B 1983; black and white daisies; brightening star; Gaia | Wikipedia "Daisyworld" | true |
| Heliogyro Fleet | MacNeal, Astro Research Corp., 1967; JPL replaced the square sail by a heliogyro in early 1977 for Halley; blades kilometres long; SEP preferred; never flown | thespacereview.com 1798, drewexmachina (search) | true; costs clause removed |
| Great Fresnel Lens | Forward, J. Spacecraft and Rockets 21 (1984) 187-195; 1,000 km Fresnel lens of film rings between Saturn and Uranus (~15 AU); solar-pumped lasers; staged sail | arXiv 1506.09214, centauri-dreams (search) | true |
| Martian Polar Mirror | Zubrin (Martin Marietta) and McKay (NASA Ames), AIAA-93-2005, 1993; mirrors ~100 km radius for the south cap; ~200,000 t as sail material; aluminium from asteroids or Martian moons | fermatslibrary.com copy of the paper | true |
| Project Longshot | USNA with NASA 1987-88; 300 kW reactor; laser-ignited He-3/D pellets; 396 t; ~100 years; orbit Alpha Centauri B; 250 kW laser; Daedalus a flyby | Wikipedia "Project Longshot" | true |
| Medusa | Solem; JBIS 1993; sail ahead on cables; charges between ship and sail; winch generates electricity, ship reels in | Wikipedia "Nuclear pulse propulsion" | true; Los Alamos report 1991, "spinnaker" and jellyfish rest on the author's sources (fas.org report, centauri-dreams) |
| Mercury Quarry | Armstrong and Sandberg, Acta Astronautica 89 (2013) 1-13; Mercury; doubling cycles; a few decades | search (paper record); Gizmodo summary of the 2012 talk; the FHI preprint host is gone | plausible, rests on the summary; kept as "they estimated" |

Living persons named: none newly; Lovelock (d. 2022), Forward (d. 2002), Dyson (d. 2020), Pearson (d. 2021) are
dead; Zubrin, McKay, Frank, Armstrong, Sandberg, Landis are named for their published work.

## For the coordinator

* The batch is now 13 structures / 5 institutions (guide: about two thirds / one third of 18 = 12 / 6): accepted -
  both replaced subjects had to go and the free seeds are structures.
* Column 137 (Transhuman Lifestyle) stays empty; 148 now holds two.
* `notes_BY.md` (the author's) still lists the Time Office and the Ice Cloak; this review supersedes it.

## To see in the game later

* Pearson's Lunar Elevator in a near-Earth habitat with a Lunar Transfer Terminal; Medusa's 15 percent on a Nuclear
  Spaceship; the Callisto / Mercury gates on the player's map; the per-copy commerce of the three partner wonders.

* 2026-11-15 late, decision 23: nothing to undo - BY never had a culture percent modifier (sum 0 -> 0); gen / verify_by (0 problems) / validate_r9 (ERRORS: 0, WARNINGS: 18) re-run.
