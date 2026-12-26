# Review of batch RV (the Screen) - round 11, r11-rev-t5, 2026-11-28

Plan FINAL. Generator `gen_rv.py` (pre-review copy `gen_rv.py.pre_review`); `verify_rv.py` unchanged (its capstone
target already used the own-cost form of the model).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rv.py` | no PROVISIONAL line; 14 buildings, 0 units, 70 texts; spares Stereoscopy / Synthetic Media not placed | same counts |
| `names_r11.py --batch RV` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RV` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_rv.py` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |

## 2. The rulings

- **The two orbital buildings** (Earth-Viewing Cupola on Overview Imagery, Atomic x 118; Volumetric Playhouse on
  Volumetric Capture, Information x 137) sat before any space city. Decision 13: "moved to the thread's latest
  technology or made Earth buildings". The latest technology, Volumetric Capture, is itself Information-era, and both
  are orbital by nature (a window on the Earth from orbit; a theatre for light-lagged habitats), so making them Earth
  buildings would be dishonest and would break the thread's two-space-building quota. Done: both on **Volumetric
  Capture** and WAITING for `TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS` (`TechTypes`; live x 139, Nanotech, cost column 100)
  - the technology of the core's first Cislunar city buildings (Cislunar Docking Bay, Inflatable Habitat ...). Priced
  at cost column 100 (REG 3245, was 1685 / 2985) and capped as Nanotech ordinary (commerce 18 of 40, happiness 1 of
  4, 1 of 2 slots, no percent, no food). The technology Strategy texts say "once orbital cities exist".
- **Capstone GPO Film Unit** trimmed EXACTLY to `capstone_plan.py`'s model (own iCost + prerequisite wonders; here
  1740): target 14.69; was 18.44, now **14.72** (1.002): Great Artist points 2 -> 1, education 6 -> 3 (the lines on
  Lantern and Newsreel Theatres and its own culture / espionage stay). `bForceNoPrereqScaling 1` added (see RR's
  review for the round-8 count). Name: the GPO Film Unit (1933-1940) no longer exists.
- **Names kept** (historical names, not the living bodies' names): **EROS Data Center** - the facility opened on
  7 August 1973 as the "Eros Data Center"; the living body is now the Center for Earth Resources Observation and
  Science (EROS Center). **Royal Polytechnic Institution** - the body became the Polytechnic, the Polytechnic of
  Central London and today the University of Westminster; its 1838-1881 name is no longer anyone's name.
- Wonders: Outlook Tower, Royal Polytechnic, EROS, Light Stage all >= 1.0 x their era median (verify table); the Royal
  Polytechnic Institution was 1.98 x the Renaissance median (Magic Lantern moved to the Renaissance) and is trimmed
  to 1.55 x (happiness 2 -> 1, research 4 -> 2); the others are 1.20-1.36 x. No empire-wide line
  (EROS's +10 percent research and Light Stage's +10 percent culture are local).
- No units (author's reasoned choice; allowed). Strategy texts never end on "leads to".

## 3. Facts and quotations (helper report `research\factfetch\fetch_028_a4c4a5e89b.md` + own fetches)

| item | finding | change |
|---|---|---|
| Hoyle 1948 quotation | only a secondary printing (Wikiquote, via an architecture anthology of 2011) | REPLACED by the Apollo 8 onboard transcript: "Oh my God! Look at that picture over there! There's the Earth coming up. Wow, that's pretty." - William Anders, 24 December 1968 (as printed in Wikipedia "Earthrise") |
| Pepys, 19 August 1666, "a lanthorne with pictures in glasse" | confirmed on pepysdiary.com (the helper had a 403) | none |
| Huygens 1622, Grierson (New York Sun 8 February 1926), Paik 1965, Sutherland 1965 | confirmed / already corrected by the author to the helper's wording | none |
| Landsat archive free in 2008, downloads "thousands to millions" | not found on any fetched page | removed (Overview Imagery; EROS: "later opened to all") |
| Frank White named the overview effect "in a book of 1987" | coined in the 1980s, first used 1985, book 1987 | "In the 1980s ... named" |
| Barbaro 1568 (View Painters' Studio) vs 1567 (Camera obscura page) | pages disagree | "In the 1560s" |
| International Charter "since 2000" | confirmed (in operation 1 November 2000) | none |
| EROS opened August 1973, Sioux Falls, site chosen to receive satellites over the conterminous US | confirmed | none |
| Niepce in the 1820s; JPEG title (T.81, September 1992) | confirmed | none |
| Outlook Tower (Short 1835 / 1852 / 1853, Geddes 1892, floors world -> Edinburgh), Royal Polytechnic (1838, Royal 1839, Pepper's ghost 1862, Lumiere February 1896), Nanook 1922, Man with a Movie Camera 1929, Cupola 2010 seven windows, V-2 1946, Earthrise, Blue Marble, Landsat 1, Pale Blue Dot | confirmed by the helper report | none |

Era words: none in any text. Layout arrows (Probability -> Magic Lantern, Upper-Air Soundings -> Videotape, Mega-Events
-> Overview Imagery, Space Weather Forecasting -> Volumetric Capture) are named by no text.

## 4. Engine sense, art

`TechTypes` sits right after `PrereqTech` (schema order). Space buildings: CISLUNAR + SOLAR_SYSTEM, hurry 10000,
ratings 1/1/1/1, conquest 66. Art briefs one line each; the two space buildings differ (a window dome over the planet /
a stage with holographic performers).

## 5. Open

- Coordinator: `bForceNoPrereqScaling` (RR's review).
- Final state on the final files: `validate_r11.py` ERRORS 0 WARNINGS 0; the verifier 0 errors / problems; `names_r11.py` 0 clashes.
