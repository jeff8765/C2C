# Batch LH - buildings and National Wonders of "The Long Voyages" (r15-xml, 2026-12-06)

Generator `_work\gen_lh.py` (ONE table) + `_work\emit_r15x.py` (writer and checks, identical copy in LW). Output:
`Modules\Horizons\Horizons_LH_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_LH_CIV4GameText.xml`,
`_work\art_LH.tsv` (10 buttons). Checks: `python gen_lh.py` -> own checks 0 failures; `validate_r15.py staging\LH`
-> `ERRORS: 0  WARNINGS: 0`; `cost_r15.py check` -> 0 PRICE / WEAK; `names_r15.py --batch LH` -> 0 clashes (all ten
claimed for LH). Helpers: `_work\neighbours.py LO HI` (live buildings by live column with value per 1,000 hammers,
`nb_168_186.txt`), `fetch.py` (Wikipedia extracts), `lit.py` (arXiv / Crossref / raw pages), pages in `_work\src`.
The two National Wonders carry no MovieDefineTag (emit writes it for World Wonders only; LH asks for buttons only).

## The list (every plan row present; Types, names, technologies as the plan)

| Type | name | kind | tech (col) | where | effect | value / 1,000 |
|---|---|---|---|---|---|---|
| BUILDING_HZ_LV_AUTONOMY_TESTBED | Flight Autonomy Testbed | REG 7,805 | Mission Autonomy (171) | Earth + space | +16 research, +5% research, espionage defence 10, education 6 | 3.96 |
| BUILDING_HZ_LV_CUSTODY_RELAY | Custody Relay Node | REG 7,805 | Delay-Tolerant Networking (172) | Earth + space | +25 culture, +5% culture, +10 research, education 4 | 4.25 |
| BUILDING_HZ_LV_DUST_RANGE | Hypervelocity Dust Range | REG 7,805 | Interstellar Dust Shielding (173) | Earth + space | +8 production, +5% production, +15 research, education 4 | 5.23 |
| BUILDING_HZ_LV_HELIOPAUSE_OBSERVATORY | Heliopause Observatory | REG 7,805 | Local Interstellar Medium (173) | space (CISLUNAR + SOLAR_SYSTEM) | +30 research, +3% research, 1 Scientist slot | 5.09 |
| BUILDING_HZ_LV_EARTHSHINE_OBSERVATORY | Earthshine Observatory | REG 10,955 | Atmospheric Biosignatures (182) | Earth + space | +35 research, +5% research, education 8 | 5.12 |
| BUILDING_HZ_LV_LIGHT_CURVE_WORKS | Light Curve Works | REG 11,355 | Exocartography (183) | Earth + space | +30 research, +15 culture, +5% research, education 8 | 5.29 |
| BUILDING_HZ_LV_PARALLAX_BASELINE | Parallax Baseline Station | REG 11,755 | Deep-Space Parallax (184) | space | +60 research, 1 Scientist slot | 5.57 |
| BUILDING_HZ_LV_TERMINATOR_LAB | Terminator Climate Laboratory | REG 11,755 | Red Dwarf Habitability (184) | Earth + space | +40 research, +2 health, education 8 | 5.87 |
| BUILDING_HZ_LV_LONG_WATCH_RECEIVER | Long Watch Receiver | NW 15,610 | Delay-Tolerant Networking (172) | Earth + space; needs a Custody Relay Node in the city | +30 research, +20 culture, +10% research, 2 Great Scientist points, education 10; Python: bursts x 1.5 | 5.38 |
| BUILDING_HZ_LV_WAIT_BUREAU | Wait Calculation Bureau | NW 23,510 | Wait Calculation (184) | Earth + space | +60 research, +5% research, +5% production, 3 Great Engineer points, education 10 | 5.86 |

"Any city" of the plan = Earth + cislunar + solar system (round 14's EVERYWHERE); "space city" = exactly
CISLUNAR + SOLAR_SYSTEM (PRIMER 4.1). Gates that tie the batch to LW: Project Lyra needs a Testbed, Project Hyperion
a Dust Range, IMAP a Heliopause Observatory, LIFE an Earthshine Observatory, the Exo-Earth Imager a Light Curve
Works in its city (construction-only gates, `PrereqInCityBuildings`). The Long Watch Receiver needs a Custody Relay
Node in its city. No food, no population, no "+N from every X" (R15-EVERY), no `GlobalBuildingExtraCommerces`.

**Python** (PYTHON_SPEC_R15 5): only `BUILDING_HZ_LV_LONG_WATCH_RECEIVER` is read (`CyPlayer.hasBuilding` at the
moment of a burst, x 1.5). Its own XML effects stand without the Python. Its Strategy says the Python effect in
words. The Wait Calculation Bureau has no Python (plan: "Python: nothing").

## Numbers against the live neighbours (value per 1,000 hammers, wonder_rebalance model; `nb_168_186.txt`)

| ours | neighbours on the same or the next column |
|---|---|
| Testbed 3.96 (171) | Optical Clock Network 5.6 (171, +20 research +10%), Theorem Foundry 7.6 (170, +12 research +10% + GP) |
| Custody Relay 4.25 (172) | Habitat Mock-up Hall 3.4, State Data Exchange 3.5, Future Design Council 6.7 (172) |
| Dust Range 5.23 (173) | Transmutation Reactor 5.8, Coral Breeding Station 6.1 (173) |
| Heliopause Obs. 5.09 (173, space) | Regolith Bioreactor 7.4, Low-Gravity Paediatric Clinic 6.3 (173, space) |
| Earthshine Obs. 5.12 (182) | Formation-Flying Mirror Array 4.4 (182), Pulsar Timing Array 5.9 (183, +30 research +10%) |
| Light Curve Works 5.29 (183) | Pulsar Timing Array 5.9, Habitat Archaeology Survey 6.7 (183) |
| Parallax Baseline 5.57 (184, space) | Analogue Gravity Lab 7.4 (184, +65 research + GP), Reversible Computing Lab 5.6 (185) |
| Terminator Lab 5.87 (184) | Analogue Gravity Lab 7.4, Planetary Engineering Bureau 5.6 (184) |
| Long Watch Receiver 5.38 (NW 172) | Academy of Orbital Cookery 8.4 (171), Capstone Reef 15.3 (173) |
| Wait Bureau 5.86 (NW 184) | Bureau of Planetary Charts 6.0, Planetary Gazetteer 8.8 (183) |

None is stronger than the strongest live neighbour. Space buildings inside round 9's caps (ROUND9_GUIDE 5:
Transhuman commerce <= 60, Stellar <= 90, one percent modifier <= 3, specialists <= 2).

## Sources (fetched 2026-12-06; pages in `_work\src`)

- Testbed: Wikipedia "Deep Space 1", section Remote Agent (Ames + JPL; "first artificial-intelligence control
  system to control a spacecraft without human supervision"; planner, executive, diagnosis; the three simulated
  failures and how each was handled). Year 1999: the flight report "Spacecraft autonomy flight experience - The DS1
  Remote Agent Experiment", AIAA Space Technology Conference, 1999 (Crossref 10.2514/6.1999-4512). The month (May)
  was NOT confirmed: the text says only 1999.
- Custody Relay: RFC 4838 (April 2007; text fetched from rfc-editor.org: IRTF DTN research group, grew out of the
  Interplanetary Internet; section 3.10 custody transfer, "custodians"), RFC 5050 (November 2007, Bundle Protocol).
  First tests in space 2008: Wikipedia "Interplanetary Internet" (UK-DMC 2008; DINET on Deep Impact / EPOXI October
  2008). The plan's "space station since 2016" was NOT confirmed and is not used. RFC authors are living: not named.
- Dust Range: Crossref abstracts of Mocker and others, Rev. Sci. Instrum. 82 (2011) 095111 (MPI fuer Kernphysik,
  Heidelberg, 2 MV Van de Graaff, 0.05-5 micrometres, up to 80 km/s, calibrating spacecraft dust instruments) and
  Shu and others, Rev. Sci. Instrum. 83 (2012) 075108 (3 MV accelerator, Colorado Center for Lunar Dust and
  Atmospheric Studies; iron dust to 52 km/s). The plan's "Boulder, 2011" is written "described in 2012".
- Heliopause Observatory: Wikipedia "Voyager 1" (heliopause 25 August 2012 at 121 AU; plasma oscillations from 9
  April 2013, 80-fold electron density), "Voyager 2" (5 November 2018), "Interstellar Boundary Explorer" (launched 19
  October 2008; the unpredicted ribbon).
- Earthshine: arXiv astro-ph/0203465 (2002, earthshine spectrum: ozone, O2, water; red edge "not conclusive") and
  astro-ph/0206314 (2002, signal of 4-10 percent near 700 nm interpreted as the red edge). Authors not named.
- Light Curve Works: Wikipedia "EPOXI" (Earth observed as an exoplanet, 24-hour run, 29 May 2008) and arXiv
  0905.3742 abstract (seven wavebands 300-1000 nm, two one-day observations, 98 percent of the colour changes in two
  eigencolours, longitudinal maps that separate continents and oceans; title "Alien Maps of an Ocean-Bearing World").
- Parallax Baseline: arXiv 2506.21666 (New Horizons and Earth imaged Proxima Centauri and Wolf 359 on 2020 April 23
  at 47.1 au; parallaxes 32.4 and 15.7 arcseconds). NOTE: the paper is of 2025, not "2020" as the plan's anchor says;
  the text gives only the date of the images. Wikipedia "Stellar parallax" (Bessel published 1838).
- Terminator Lab: Wikipedia "Habitability of red dwarf systems" (1997 studies at NASA Ames: 100 millibar is enough
  to carry heat to the night side); Crossref 10.1006/icar.1997.5793 (Icarus, October 1997, the study); arXiv
  2002.10950 (THAI protocol, 2020) and 2109.11457/9/60 (THAI parts I-III: four GCMs, TRAPPIST-1 e); arXiv
  1804.02001 (Proxima superflare, March 2016, about 68 times the optical flux). Authors not named (living).
- Long Watch Receiver: Wikipedia "Voyager 2" (Neptune closest approach 25 August 1989), "Very Large Array" (27
  antennas in use; used in 1989 to receive Voyager 2 at Neptune), "NASA Deep Space Network" (arraying introduced
  for the Neptune encounter, then used for Galileo when its high-gain antenna failed to deploy). "More than four
  hours" of light time: Neptune was about 30 AU from Earth (30 x 8.3 minutes). The plan's "Canberra joined to
  Parkes" was NOT confirmed for Neptune and is not used.
- Wait Bureau: Wikipedia "Interstellar travel", section Wait calculation (2006; departure point that overtakes
  earlier launches and is not overtaken; quotation "an interstellar journey of 6 light years can best be made in
  about 635 years from now if growth continues at about 1.4% per annum"; JBIS 59). The author is living: the text
  names only the journal.

## Doubts for the reviewer

- "Any city" is read as Earth + space; if the coordinator meant Earth only, change `cats` in the table.
- The Testbed's espionage defence is the plan's "a little espionage defence"; the value model counts it lightly.
- The Long Watch Receiver is not gated on a Daughter World (its Python effect simply waits for the first message).
