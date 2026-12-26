# Review of batch ZT (reviewer r14-rev-w, 2026-12-05)

Author r14-wonder-b. As in ZS, notes and art table sit at the batch root (`ZT\notes_ZT.md`, `ZT\art_ZT.tsv`).

## 1. Rebuild and re-check
| check | before | after |
|---|---|---|
| `gen_zt.py` | 10 wonders, ratios 1.06-1.30 | same ratios (texts only changed) |
| `verify_zt.py` | 11 plan rows, 10 wonders, 0 faults | same |
| `names_r14.py --batch ZT` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` (one R11-WORDS warning on Rubin in between, trimmed) |
| `cost_r14.py check` | 10 ok, 0 PRICE / WEAK | same |

## 2. Against the plan (W5)
All 10 main rows on the plan's live technologies (columns 121-136, Information era, none bGlobal / disabled);
reserve Large Binocular Telescope rightly unused. Name "Maunakea Observatories" (the article's own title and the
Hawaiian spelling) accepted. Substitutes for plan effects without a tag accepted: Live Aid health instead of food;
SESAME two Envoy slots for "better relations"; Argo research + water pollution -10 instead of ocean food; Rubin and
DART research / happiness for "warning" and "defence"; Hayabusa production + Engineers for "cheaper asteroid
buildings". All are local effects already used by live wonders.

## 3. Facts (re-fetched by me, en.wikipedia.org article pages, 2026-12-05)
Confirmed: Maunakea (4,207 m, above most water vapour, Kuiper and infrared, the governor's bulldozed road, UH won the
NASA contract for a two-metre telescope, 1967 / 1970, reserve 1968, 13 facilities funded by up to 11 countries in
2012, centrality in Native Hawaiian religion and culture, three or four telescopes to be dismantled); Live Aid (BBC
October 1984, "biblical famine in the 20th century", single December 1984, 13 July 1985 Wembley + JFK Stadium,
other countries, "global jukebox", largest satellite link-ups, 1.9 billion in 150 nations, millions of pounds to
NGOs, impact debated); SESAME (brightest artificial X-ray source, Salam 1983, 1997 BESSY I parts, UNESCO 30 May 2002,
Allan, Jordan's relations with all eight founders, 6 Jan 2003, 16 May 2017, only synchrotron in the Middle East, CERN
example); Argo (OceanObs 1999, ship / Jason, 20-30 kg, 1,000 m parking, every 10 days to 2,000 m, satellite, 3,000
floats Nov 2007, almost 4,000, 30+ nations from all continents, free without restriction, heat content); Guggenheim
(1991 Basque Government, decrepit port once the main source of income, Foundation to manage and rotate its
collection, Nervion, stone / glass / titanium, 33,000 plates, fish scales, design software, 18 Oct 1997, 2010
survey, council's tax estimate, Bilbao effect and gentrification); Rubin (El Penon of Cerro Pachon 2,682 m, 2001 LSST,
1 Aug 2014, NSF + DOE, renamed 2019, 8.4 m, 3.5 degrees, 3.2 gigapixel largest camera, first light June 2025, 40 s,
ten years, millions of supernovae, 5 million asteroids, ~100,000 NEOs, 90 percent of NEOs over 300 m); IceCube (UW-
Madison, South Pole station, hot-water drill, 24-hour summer drilling, 60 modules at 1,450-2,450 m, 86 strings,
completed Dec 2010, July 2018 TXS 0506+056 3.7 billion ly Orion, 2023 galactic plane, upgrade Feb 2026); Rosetta
(2 Mar 2004 Kourou, Earth / Mars flybys, Steins and Lutetia, 6 Aug 2014 first comet orbiter, 30-10 km, Philae 12 Nov
2014, harpoons, two bounces, shadow of a cliff, first soft landing, battery two days, hard landing 30 Sep 2016,
Rosetta Stone and Philae obelisk); Hayabusa (peregrine falcon, JAXA, 9 May 2003, Itokawa, xenon ion engines two
years, Sept 2005, ~30 minutes on the surface Nov 2005, MINERVA failed, leak / power outage / contact lost 8 Dec 2005,
capsule 13 June 2010 near Woomera, ~1,500 grains, first asteroid sample returned); DART (NASA + APL, Dimorphos 160 m,
no threat, 24 Nov 2021, 26 Sep 2022, 23,000 km/h, 10.9 million km, LICIACube, 32 minutes vs 73 s, ejecta recoil,
orbit round the Sun changed - first measurable human effect on a celestial body).

Changed through `gen_zt.py`:
- Maunakea: "its Astronomy Precinct held thirteen observing facilities" -> "the reserve held ..." (the page gives
  the 13 for the Science Reserve).
- Guggenheim: "its galleries clad in 33,000 thin titanium plates" -> "its outer skin made of ..." (the page: the
  exterior skin); "the taxes on their spending soon paid back" -> "more than paid back" (the page's words, no "soon").
- Rubin: "studies of how galaxies rotate opened the search for dark matter" -> "... probed the nature of dark matter"
  (the page's wording; "opened the search" is not on it). "about 100,000 of them near-Earth objects, nine in ten of
  those larger than 300 metres" read as nine in ten of the 100,000 -> "and to find nine in ten of all near-Earth
  objects larger than 300 metres" (the page's claim). "as a project of" -> "for" to stay under 160 words.
- Hayabusa: "two of the wheels that turned it had already failed" by the September 2005 rendezvous -> "one ... had
  already failed and a second soon followed" (X wheel 31 July, Y wheel 2 October 2005).

## 4. Text rules
ASCII, no percent sign, no colon in names; strategies without digits. No living persons named (Live Aid's
organisers, the Bilbao architect and king, the SESAME proposers, IceCube's PI); no brands (Bilbao's software is
unnamed). Maunakea's sacred status stated with respect. "Vera C. Rubin Observatory" with its period is fine.

## 5. Engine sense and balance
- Ratios 1.06-1.30 x median 3.49; all effects local, no empire-wide tag. `iSpaceProductionModifier` Rosetta 15,
  Hayabusa 20, DART 15 against live Spaceport America 15 (col 127), Tanegashima 25 (107), Vehicle Assembly Building
  25 (111), SETI Program 50 (105): accepted.
- Six research wonders, as the plan picked; each has a different gate or second effect. Gates: Maunakea peaks /
  hills, Argo coast, IceCube polar vicinity (as ZS's Antarctic Treaty; both unbuildable on maps without tundra / ice -
  accepted, the same as other terrain-gated core wonders).

## 6. Art requests
20 rows; silhouettes differ (summit domes, concert stage, ring with spokes, yellow float, titanium curves, boxy
observatory, station on stilts with strings, winged spacecraft and comet, capsule under parachute, impactor and
moonlet). No flags, emblems or real faces. No change.

## Open
Nothing beyond the file-layout note.
