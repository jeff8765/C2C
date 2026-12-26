# Batch LT - texts of the nine technologies of "The Long Voyages" (r15-xml, 2026-12-06)

Frame `_work\gen_lt.py` (tools agent); the author filled only the table TECHS. Output: `techs_LT.tsv`,
`XML\GameText\Modules\Horizons\Horizons_LT_CIV4GameText.xml` (36 texts), `_work\art_LT.tsv` (9 button requests
`hz_tech_<x>`). No TechInfo (the weave writes them, Stage B3). Checks: `gen_lt.py` writes with no problem lines;
`validate_r15.py staging\LT` -> `ERRORS: 0  WARNINGS: 0`; `names_r15.py --batch LT` -> 0 clashes. Names are the
plan's, unchanged (nothing for INTERFACE_CHANGES). Pedias 136-152 words (inside PRIMER 5's 90-160), quotes 96-197
characters, strategies one sentence without digits.

**effects is empty for all nine on purpose** (the frame prints "to fill: effects" because an empty field counts as
unfilled; '' means "none" in its own doc string). The plan gives these technologies no effect, and the buildings
carry the round's yields.

| Type | advisor | flavors | quote (author, work) |
|---|---|---|---|
| MISSION_AUTONOMY | SCIENCE | SCIENCE 5, PRODUCTION 2 | Turing, Computing Machinery and Intelligence, 1950 |
| DELAY_TOLERANT_NETWORKING | SCIENCE | SCIENCE 5, CULTURE 2 | RFC 4838 (primary document, authors living, not named) |
| LOCAL_INTERSTELLAR_MEDIUM | SCIENCE | SCIENCE 6, GROWTH 2 | Edward Stone (died 2024), NASA release 12 Sept 2013 |
| INTERSTELLAR_DUST_SHIELDING | SCIENCE | PRODUCTION 5, SCIENCE 3 | Lucretius, tr. W. E. Leonard (1916), book I |
| ATMOSPHERIC_BIOSIGNATURES | SCIENCE | SCIENCE 5, GROWTH 3 | Sagan and others, Nature 1993 abstract |
| EXOCARTOGRAPHY | SCIENCE | SCIENCE 5, CULTURE 3 | Sagan, Pale Blue Dot, 1994 |
| WAIT_CALCULATION | ECONOMY | PRODUCTION 4, SCIENCE 3, GOLD 2 | sayings of Augustus in Suetonius, tr. Rolfe |
| DEEP_SPACE_PARALLAX | SCIENCE | SCIENCE 6, CULTURE 2 | Copernicus, De revolutionibus I.10 (Rosen's English) |
| RED_DWARF_HABITABILITY | GROWTH | GROWTH 4, SCIENCE 4 | arXiv 1804.02001 abstract (primary document) |

No quote is used elsewhere in the live texts (grep of Assets\XML for each phrase, 2026-12-06).

## Sources (pages in `_work\src`; several shared with LH `_work\src`)

- Mission Autonomy: Wikipedia "Deep Space 1" (Remote Agent, Ames + JPL, three simulated failures handled), Crossref
  record of the 1999 flight report; Wikipedia "Mars 2020" (landed in Jezero 18 February 2021; Terrain Relative
  Navigation). The plan's "17-21 May 1999" is written "in 1999" (month not confirmed).
- Delay-Tolerant Networking: RFC 4838 text (rfc-editor.org); Wikipedia "Interplanetary Internet" (UK-DMC 2008; DINET
  on Deep Impact / EPOXI, October 2008). The plan's "on the space station since 2016" was not confirmed: not used.
  RFC 9171 (2022) not mentioned.
- Local Interstellar Medium: Wikipedia "Voyager 1" (25 August 2012; 80-fold electron density from plasma
  oscillations from 9 April 2013, triggered by a solar outburst of March 2012), Voyager 2 (5 November 2018), IBEX
  (ribbon), "Local Interstellar Cloud" (Sun in the LIC or in the transition to the G cloud - unknown); NASA release
  of 12 September 2013 (quote).
- Interstellar Dust Shielding: Wikipedia "Project Daedalus" (BIS 1973-1978; beryllium disc up to 7 mm and 50 tonnes;
  dust bugs; robot wardens); dust accelerators as in LH notes (Heidelberg 2011, Boulder 2012 papers). "Far more
  energy than any explosive, gram for gram": at 0.1 c a gram carries about 4.5 x 10^11 J, TNT about 4.2 x 10^3 J.
- Atmospheric Biosignatures: Wikipedia "Biosignature" (Lovelock 1965), "James Lovelock" (NASA from 1961; Mars air
  near equilibrium read as no life); Europe PMC abstract of Sagan and others 1993 (December 1990 flyby; oxygen,
  red-edge pigment, methane in disequilibrium); earthshine papers 2002 as in LH notes.
- Exocartography: Wikipedia "HD 189733 b" (first thermal map, Spitzer, 2007), "EPOXI" + arXiv 0905.3742 (seven
  wavebands, one-day observations, continents and oceans); arXiv 1204.3504 abstract for spin-orbit tomography (the
  plan's "2010" paper is cited there as 2011; the text names no year and no person).
- Wait Calculation: Wikipedia "Interstellar travel", wait calculation section (JBIS 2006; 1.4 percent a year; six
  light years in about 635 years; the incentive trap). The author is living: only the journal is named.
- Deep-Space Parallax: Wikipedia "Stellar parallax" (Bessel, 61 Cygni, published 1838); arXiv 2506.21666 (2020 April
  23, 47.1 au, 32.4 and 15.7 arcseconds). The plan's "22-23 April" and "Lauer and others, 2020": the paper (2025)
  gives 23 April; no person named.
- Red Dwarf Habitability: Wikipedia "Red dwarf" (most common; trillions of years), "Habitability of red dwarf
  systems" (Ames 1997, 100 mbar), arXiv 1804.02001 (March 2016, about 68 times), THAI papers (2020-22, four GCMs,
  TRAPPIST-1 e). Authors living: not named.

## Doubts for the reviewer

- Two Sagan quotes in one thread (Biosignatures, Exocartography); swap one if the pack avoids a repeated author.
- The Wait Calculation advisor is ECONOMY and Red Dwarf Habitability GROWTH (the rest SCIENCE) - a reading, no rule.
