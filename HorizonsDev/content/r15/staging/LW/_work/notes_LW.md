# Batch LW - World Wonders and the team project of "The Long Voyages" (r15-xml, 2026-12-06)

Generator `_work\gen_lw.py` (ONE table) + `_work\emit_r15x.py` (byte-identical to LH's). Output:
`Modules\Horizons\Horizons_LW_CIV4BuildingInfos.xml` (5 World Wonders), `Horizons_LW_CIV4ProjectInfo.xml` (1 team
project), `XML\GameText\Modules\Horizons\Horizons_LW_CIV4GameText.xml` (18 texts), `_work\art_LW.tsv` (5 icons +
5 splashes + 1 project button `hz_proj_lv_atlas`). Checks: own checks 0 failures; `validate_r15.py staging\LW` ->
`ERRORS: 0  WARNINGS: 0`; `cost_r15.py check` -> 0 PRICE / WEAK; `names_r15.py --batch LW` -> 0 clashes (6 claimed).
MovieDefineTag is written for World Wonders only (changed in emit 2026-12-06; LH's two National Wonders now have
none, matching BATCHES: LH buttons only).

## The list

| Type | name | cost | tech (col) | where | gate in city | effect | value / ratio |
|---|---|---|---|---|---|---|---|
| BUILDING_HZ_LV_PROJECT_LYRA | Project Lyra | WW 46,830 | Mission Autonomy (171) | any | Flight Autonomy Testbed | +170 research, +15 culture, +10% research, +3% research global, GS 3, education 10 | 267.7, 1.04 |
| BUILDING_HZ_LV_PROJECT_HYPERION | Project Hyperion | WW 46,830 | Interstellar Dust Shielding (173) | any | Hypervelocity Dust Range | +175 culture, +3 happy, +1 happy global, GE 4, tourism 10 | 264.8, 1.03 |
| BUILDING_HZ_LV_IMAP | Interstellar Mapping and Acceleration Probe | WW 46,830 | Local Interstellar Medium (173) | space | Heliopause Observatory | +160 research, +30 culture, +10% research, +3% research global, 2 Scientist slots, GS 3 | 268.4, 1.04 |
| BUILDING_HZ_LV_LIFE_INTERFEROMETER | Large Interferometer for Exoplanets | WW 65,730 | Atmospheric Biosignatures (182) | space | Earthshine Observatory | +250 research, +40 culture, +15% research, +3% research global, GS 4 | 418.8, 1.04 |
| BUILDING_HZ_LV_EXO_EARTH_IMAGER | Exo-Earth Imager | WW 68,130 | Exocartography (183) | space | Light Curve Works | +210 research, +100 culture, +10% research, +3% research and culture global, 2 Scientist slots, GS 2 | 425.1, 1.01 |
| PROJECT_HZ_LV_ATLAS | Atlas of the Daughter Worlds | team project 90,840 | Exocartography (183) | any | - | +8% culture in every city, +1 happiness in every city | (project x8) |

Ratios are value per 1,000 hammers over the era median (Transhuman 5.50, Galactic 6.15), window 1.0-1.6; all sit
at the low end on purpose (pack World Wonders at these columns: 5.5 / 6.2 per 1,000). Space wonders inside round 9's
World Wonder caps (flat commerce 4 x 60 = 240 Transhuman, 4 x 90 = 360 Stellar; percent 15 local / 3 global;
specialists 2). All wonders bNukeImmune, iConquestProb 100. No GlobalBuildingExtraCommerces anywhere (R15-EVERY).

**Python**: `PROJECT_HZ_LV_ATLAS` is read by `CyTeam.getProjectCount` when the Voyages tab draws (the tab then draws
the planets). Its XML effects (culture percent, global happiness) stand without the Python; the Strategy says the
tab effect in words. No wonder of LW is read by Python.

## Sources (fetched 2026-12-06; pages in `_work\src`)

- Project Lyra: Wikipedia "Project Lyra" (i4is, started 30 October 2017; Jupiter flyby, Solar Oberth, flight times
  over 20 years; later 2I/Borisov and objects not yet found), "Initiative for Interstellar Studies" (UK
  not-for-profit), "1I/'Oumuamua" (found 19 October 2017 with Pan-STARRS at Haleakala, about 40 days after its
  closest pass of 9 September), "2I/Borisov" (found August 2019). The discoverers are living: not named.
- Project Hyperion: Wikipedia "Project Hyperion (interstellar)" (study since December 2011; team moved to i4is;
  competition 2024, results July 2025: first Chrysalis, Italian team) and projecthyperion.org (fetched: 250-year
  journey, 1,000 +- 500 people, rotation gravity, closed life support, knowledge transfer; jury on Chrysalis:
  modular shells, large dome, crew preparation in Antarctica). Founder and team members living: not named.
- IMAP: Wikipedia "Interstellar Mapping and Acceleration Probe" (selected 2018; launched 24 September 2025; Sun-Earth
  L1 about 1.5 million km; spin-stabilised; ten instruments, three ENA imagers with IBEX heritage and more collecting
  power; source of the IBEX ribbon; IDEX dust instrument built at LASP Boulder). The principal investigator is not
  named.
- LIFE: Wikipedia "Large Interferometer For Exoplanets" (started 2017, collaboration led by ETH Zurich; five
  spacecraft, four collectors + one combiner; mid-infrared nulling; CO2, H2O, O3, CH4...; dozens of planets;
  builds on Darwin and TPF-I; a proposed concept). Written as a proposal, not an approved mission.
- Exo-Earth Imager: ESA-ESO Working Group report, arXiv astro-ph/0506163 (PDF fetched, text in `src\pdf`): "a 30-min
  exposure using a hypertelescope comprising 150 3-m diameter mirrors in space with separations up to 150 km, would
  be sufficient to detect green spots similar to the Earth's Amazon basin on a planet at 10 light-years" (Labeyrie
  1999b); NTRS 20080045798 (Luciola proposal) gives the reference "Exo-Earth Imager for exoplanet snapshots with
  resolved detail", Working on the Fringe, Dana Point, May 22-25 1999, and the 1996 hypertelescope paper. Wikipedia
  (the astronomer's page) for the ground prototypes. The astronomer is living: written "a French astronomer". The
  text differs from the live HZ_HYPERTELESCOPE (concept of 1996): this one is the 1999 design.
- The Atlas: invented as a programme (the pedia says so: "No project of this name exists"), no facts beyond the
  round's own sciences; a candidate planet stays a candidate in its words.

## Doubts for the reviewer

- One source (a later slide deck of the astronomer) gives 4-m mirrors and another a 100 km array of 100 x 3 m; the
  text follows the ESA-ESO report's 150 x 3 m over 150 km for the 1999 design.
- Hyperion's +1 global happiness follows the precedents FB10_KESSLER_RECLAMATION (2) and FB10_SHIPWRIGHTS_CROWN (1).
- The Atlas's numbers (8 percent culture, +1 happiness) are under the DV projects' scale on purpose; the coordinator
  may raise them.
