# Review of batch BQ "Wonders III" (21 World Wonders, Stellar) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - one wonder replaced (a repeat of a live round-8 building on the same
technology), the culture-percent trim of decision 13 applied, one pedia rewritten because it inverted its source
(Venus Spin Works), four more corrected. All changes in `staging\BQ\_work\gen_bq.py` (marked `review`).

Runs after the changes:
* `python staging\BQ\_work\gen_bq.py` -> `written: 21 World Wonders (15 built things, 6 institutions), 63 text
  entries, 42 art rows`
* `python staging\BQ\_work\verify_bq.py` -> `BQ CHECK: 0 errors, 5 warnings` (four technologies with an orbital
  wonder already, accepted as a preference; the 15 / 6 split)
* `python content\r9\tools_wip\validate_r9.py staging\BQ` -> `ERRORS: 0  WARNINGS: 18` (R9-W4, R9-C2 x6
  megastructures, R9-W6 gates - judged below)
* `python content\r9\tools_wip\names_r9.py --batch BQ` -> `batch BQ: 0 clash(es)`

## What I changed (old -> new)

1. **The Thousand-Year Endowment (Millennial Institutions) -> The Hypertelescope (Planet Scouting)**,
   `BUILDING_HZ_HYPERTELESCOPE`. The Endowment repeated the live Perpetual Trust House (round 8, batch DK) on the
   SAME technology, which tells the same story of Franklin's 1789 bequest to Boston and Philadelphia. Labeyrie's
   hypertelescope is a free seed (decision 16 gave it to BY, which had dropped it). Link: Planet Scouting - an
   instrument that shows the surfaces of planets of other stars. Not on Planet Scanning, where the live Cislunar
   Interferometry Baseline (two stations, aimed inside the Solar System) stands; the hypertelescope is a different
   design (thousands of mirrors, densified pupil) for another purpose. Cost rule_WW at cost_col 130 = 63330; effects
   of the Endowment's size moved to science: research 160, culture 40, espionage 20, +10 percent research.
2. **Culture percent halved (decision 13):** the batch summed 20 (Atomic Library 10, Folded City 10) -> 10
   (5 + 5). Summaries updated; the strategy texts ("culture above all") stay true.
3. **The Venus Spin Works - pedia rewritten.** The text said Birch "showed" that Venus could be spun up by
   off-centre impacts of ice moons and asteroids. The abstract of Birch, "How To Spin A Planet", JBIS 46 (1993)
   311-313 (BIS shop) says the opposite: those were EARLIER proposals, and he found that impacts would not easily
   reach a 24-hour day, would use up many asteroids and far more ice than the oceans need, and could cause serious
   loss of atmosphere. The new text says so and makes the wonder a patient alternative (streams of small pellets
   from orbital mass drivers grazing the equator) - an extrapolation, not attributed to Birch. Icon and splash
   requests changed from an icy-moon impact to pellet streams. Effects unchanged.
4. Texts after the fact check:
   * Supramundane Shell (the author's doubt): "with more surface than a hundred Earths" (framed as Birch's) -> "Simple
     arithmetic shows the scale: over Jupiter, at the height where its pull matches the Earth's, such a shell would
     have some three hundred times the surface of the Earth" (checked: Jupiter's surface gravity 24.79 m/s2, radius
     71,492 km -> 1 g at 1.59 Jupiter radii = 113,700 km; 4 pi r2 = 1.62e17 m2 = 318 Earths).
   * Caplan Thruster: "The machine's gravity tows the Sun along behind it" -> "uses the rest to hold its station
     against the Sun's pull, so that star and engine travel together" (Wikipedia's account of Caplan's engine speaks
     of jets that push the star; towing by gravity is how it describes the Svoronos tug - the new wording is true of
     both readings).
   * Atomic Library: "about a thousand times denser than the best hard disks" -> "hundreds of times denser" (the
     paper says three orders of magnitude, TU Delft's release 500 times).
   * Asilomar Compact: "Led by Paul Berg" -> "Called together by Paul Berg and colleagues" (organised by Berg,
     Maxine Singer and others).

Not changed, judged sound: the six megastructure costs (Earth Shepherds, Psyche Works, Caplan Thruster, Venus Spin
Works, Kuiper Lantern x1.25; Supramundane Shell, Shkadov Thruster x1.5 - all planet- or star-scale works); the two
per-citizen wonders (Fifteen-Hour Week culture, Supramundane Shell gold, 50 each).

## The author's doubts

* **Venus gate (coordinator's question): reachable - proven by reading, kept.** `PrivateMaps\C2C_Sol.py`: Venus is
  a disc of TERRAIN_VENUS / _LOWLANDS / _HIGHLANDS (`VENUS_MIX`, lines 756-759, 821-823) placed in the inner system
  (`INNER_BODIES`, minimum radius 1.8 plots) whose surrounding plots are kind K_INNER and get
  TERRAIN_INNER_SOLAR_SYSTEM (`BACKGROUND`). That terrain has `MAPCATEGORY_SOLAR_SYSTEM` and `bFound` 1
  (`P2K_CIV4TerrainInfos.xml`), so a deep-space colony can be founded on a plot touching the Venus disc;
  `CvCity::isValidTerrainForBuildings` (CvCity.cpp 20190) accepts any plot of the city's `plots()` owned by its team
  with the terrain - the map category of that plot is not asked. The building's own category is tested on the city
  plot (SOLAR_SYSTEM). Caveat: if a Venus colony of another player owns the plots in reach, the gate fails there.
* **"Interstellar Shkadov Thruster" (live Pepper2000, Stellar Engine, MILKY_WAY / PLASMA categories, never
  buildable on the Sol map) beside BQ's "Shkadov Thruster": kept.** Not an exact clash (decision 4); the prefix
  separates them in the Pedia, a Sol player can only ever build BQ's, and "Shkadov thruster" is the real name of the
  1987 concept.
* Polar Statite's cislunar gate: always met by a near-Earth habitat; fine (R9-M1 asks for it).
* BE's "Office of the Planetary Tour" date (Flandro 1965 vs 1964) - not my batch; passed on below.

## Repeats and links (step 2-3)

* Replaced: the Endowment (above).
* Kept, with my judgement: **The Snow Line Aqueduct** on Volatile Import beside the live Comet Steering Station (DG,
  same technology: tugs push comets inward) - the closest call of the batch. The Aqueduct is a scheduled
  mass-driver freight line of ice quarried from the outer asteroid belt, the Station charts and steers whole comets;
  I judge the angle plainly different but the coordinator may disagree. **The Fifteen-Hour Week** beside the live
  Post-Scarcity Commons (same technology): a leisure law vs a free-goods economy - different. **The Capital Hull**
  beside the live Habitat League Chamber (same technology, a congress that moves from member to member) and the
  Lagrange Concord (neutral ground at a libration point): a fixed federal district - different, but the BQ set of
  governance institutions (Chamber of Hulls, Capital Hull, Tribunal of the Commons) is dense. **The Great Whipple
  Shield** beside the live Whipple Ice Harbor (Fred Whipple's comet model, a harbour): different things, two
  Whipple names in the game.
* Every subject follows from its technology in one sentence.

## Numbers (step 5)

Live comparisons (`showb.py`): Monument to the First Billion (+1.5 culture per citizen, +1 happiness everywhere), the
Great Star Lift (+3 production per citizen, +2 happiness everywhere, 4 free resources), the Heliocentric Power Grid
(+1 production per citizen, partner commerce of 20 per copy). In a megacity they outclass every BQ wonder - a
property of guide 5's flat caps, not a batch outlier. Inside BQ: flat commerce 100-240, production at most 100, one
percent modifier each; the Shkadov Thruster (production 100 + 15 percent, research 100, gated: near the Sun, Sunward
Habitat Shell, 250 citizens) and the Great Assembler (production 80 + 10 percent, -15 percent maintenance, no gate)
are the strongest; the Assembler is the one I would watch, but it is inside the caps and costs rule_WW at column 129.
No pointless wonder.

## Fact checks (claim - source - verdict)

| wonder | claim | source | verdict |
|---|---|---|---|
| Hypertelescope (new) | Labeyrie 1996, A&AS 118, 517-524, "Resolved imaging of extra-solar planets with future 10-100 km optical interferometric arrays"; densified pupil; features on Earth-like exoplanets; ground prototypes with suspended focal camera, southern French Alps | Wikipedia "Hypertelescope" | true |
| Fifteen-Hour Week | Keynes 1930, The Nation and Athenaeum; three-hour shifts or a fifteen-hour week in a hundred years; hours did not fall | Quote Investigator, NPR 2015, openculture (search) | true |
| Snow Line Aqueduct | frost line ~2.7 AU; inner belt dry, outer icy | Wikipedia "Frost line (astrophysics)" | true |
| Chamber of Hulls | 16 Jul 1787, 5-4 (Massachusetts divided); Roger Sherman; House by population, Senate equal | Wikipedia "Connecticut Compromise" | true |
| Earth Shepherds | Korycansky, Laughlin, Adams, Ap&SS 275 (2001) 349-366; ~1e9 years; one encounter per ~6,000 years; KBO or main-belt body; energy from Jupiter | arXiv astro-ph/0102126 abstract | true |
| Polar Statite | US patent 5,183,225, 2 Feb 1993, Forward and a co-inventor; McInnes independently; fixed above the poles | Wikipedia "Statite" | true |
| Asilomar Compact | Feb 1975, Asilomar, ~140 mostly biologists plus lawyers and physicians; Berg and Singer; containment matched to risk; some experiments banned | Wikipedia "Asilomar Conference on Recombinant DNA" | true; "led by" reworded |
| Atomic Library | Eigler and Schweizer, 35 xenon atoms, Nature 1990; Kalff et al. 2016 TU Delft kilobyte, chlorine on copper; density vs hard disks | arXiv 1604.02265, ScienceDaily 2016 (search) | true; "a thousand times" -> "hundreds of times" |
| Last Mine | Kellingley, North Yorkshire; first coal April 1965; closed 18 Dec 2015; end of deep coal mining in Britain; 450 redundant | Wikipedia "Kellingley Colliery" | true |
| Solar Postal Union | Treaty of Bern 9 Oct 1874, 21 countries; von Stephan; General Postal Union; flat rate, equal treatment, each keeps its postage; renamed 1878 | Wikipedia "Universal Postal Union" | true |
| Capital Hull | Residence Act signed 16 Jul 1790; at most ten miles square; Potomac; Philadelphia temporary capital | Wikipedia "Residence Act" | true |
| Great Whipple Shield | Whipple 1947; bumper breaks up the particle; Stardust; ISS > 100 configurations; up to 1 cm | Wikipedia "Whipple shield" | true |
| Great Assembler | Feynman 29 Dec 1959, APS at Caltech; two 1,000-dollar prizes; McLellan motor 1960, 1/64-inch cube; Newman, Stanford, 1985, Tale of Two Cities at 1/25,000 | Wikipedia "There's Plenty of Room at the Bottom" | true |
| Tribunal of the Commons | Thursdays at noon, Apostles' Door of Valencia Cathedral; eight trustees of the canals; no lawyers; UNESCO 2009 | visitvalencia, comunitatvalenciana, tribunaldelasaguas.org (search) | true ("a thousand years" given as tradition) |
| Psyche Works | de Gasparis, Naples, 17 Mar 1852; ~222 km; metal-rich, core idea doubted since 2020; launch 13 Oct 2023, arrival 2029 | Wikipedia "16 Psyche" | true |
| Folded City | Miura fold opens in one motion; Space Flyer Unit 2D Array; Japanese satellite arrays Miura-folded | Wikipedia "Miura fold" | true (SFU dates from the author's source) |
| Caplan Thruster | Caplan, Illinois State, Acta Astronautica 165 (2019); mirrors heat the surface, collected wind, fusion jet; ~200 km/s in 5 Myr | Wikipedia "Stellar engine" | true; towing sentence reworded |
| Venus Spin Works | Birch, "How To Spin A Planet", JBIS 46 (1993) 311-313: Venus 243 days retrograde; earlier impact proposals would not easily reach 24 h, waste asteroids and ice, lose atmosphere; Birch British, d. 2012; Venus sunshade (Terraforming Venus Quickly, JBIS 1991) | BIS shop abstract; Wikipedia "Paul Birch (writer)" | text inverted the source - rewritten |
| Supramundane Shell | Birch, "Supramundane Planets", JBIS 44 (1991); orbital rings JBIS 1982 | Wikipedia "Paul Birch (writer)" | true; "hundred Earths" replaced by checked arithmetic (about 300) |
| Kuiper Lantern | NIF 5 Dec 2022, 3.15 MJ from 2.05 MJ; 1/1,600 of Earth's sunlight at 40 AU | Wikipedia "National Ignition Facility"; inverse-square law | true |
| Shkadov Thruster | Shkadov 1987, 38th IAF Congress, Brighton; half the output reflected: ~20 m/s in 1 Myr, ~20 km/s in 1 Gyr; Badescu and Cathcart Class A | Wikipedia "Stellar engine" | true |

## For the coordinator

* BE's Office of the Planetary Tour dates Flandro's Grand Tour discovery to 1965; Wikipedia ("Grand Tour program")
  gives 1964 - the BQ author's note, passed on to BE's reviewer.
* BQ is now 15 built things / 6 institutions (guide: 14 / 7) - accepted, the replaced repeat was an institution.
* `notes_BQ.md` (the author's) still lists the Endowment; this review supersedes it.

## To see in the game later

* The Venus Spin Works in a deep-space colony founded beside the Venus disc (proof by reading only); the
  Supramundane Shell's and Shkadov Thruster's gates on the player's map; the Great Assembler in a real megacity.

* 2026-11-15 late, decision 23: culture-percent halving undone - Atomic Library and Folded City back to +10 percent culture each (batch sum 10 -> 20); nothing given in exchange, no checker limit changed; gen / verify_bq (0 errors) / validate_r9 (ERRORS: 0, WARNINGS: 18) re-run.
