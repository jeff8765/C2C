# Review of batch ZU (reviewer r14-rev-w, 2026-12-05)

Author r14-wonder-b. As in ZS / ZT, notes and art table sit at the batch root (`ZU\notes_ZU.md`, `ZU\art_ZU.tsv`).

## 1. Rebuild and re-check
| check | before | after |
|---|---|---|
| `gen_zu.py` | 8 wonders, ratios 1.02-1.27 | same ratios |
| `verify_zu.py` | 9 plan rows, 8 wonders, 0 faults | same |
| `names_r14.py --batch ZU` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 8 ok, 0 PRICE / WEAK | same |

## 2. Rename by DECISIONS_R14 14 (Desertec)
`BUILDING_HZ_DESERTEC` "Desertec (concept)" -> **`BUILDING_HZ_TRANS_MEDITERRANEAN_SOLAR` "Trans-Mediterranean Solar
Interconnection (study)"**, through `gen_zu.py` (ITEMS key and name, T, A, PLACE, PLAN_ROWS - the plan row name
"Desertec (concept)" stays so `verify_zu` still matches it). Text keys and art ids follow the key
(`TXT_KEY_BUILDING_HZ_TRANS_MEDITERRANEAN_SOLAR*`, `ART_DEF_BUILDING_ / ART_DEF_MOVIE_HZ_TRANS_MEDITERRANEAN_SOLAR`).
Claims: new name claimed with `names_r14.py --mine ZU` (free), old claim released with `--release ZU`. No
DESERTEC id is left in the staged XML or `art_ZU.tsv`. The notes table row was updated to point here.
New pedia, sourced from the DLR TRANS-CSP project page (web.archive.org copy of dlr.de/tt/trans-csp, 2007) and its
Executive Summary PDF (web.archive.org copy, 2012): German Aerospace Center study, 2006, commissioned by the German
environment ministry; 30 European countries modelled to 2050; concentrating solar power in MENA sent to Europe by
HVDC as firm power; imports from 60 TWh a year (2020-2025) to 700 TWh in 2050; about 15 percent of European demand
by 2050. From the Wikipedia Desertec page: the 1986 six-hours reckoning of a German physicist (unnamed), later
promotion under other names (no body named), desert solar too costly in the early 2010s, Noor at Ouarzazate. Effects,
tech, gate, art briefs unchanged (they fit the study). Value unchanged (ratio 1.26).

## 3. Against the plan (W6)
7 main rows written; Einstein Telescope not written (decision 10); the reserve written in its place, on the plan's
tech (Photon Thermodynamics, col 145, "loose" - concentrated solar heat; no better live home found, kept). All homes
live, enabled, not bGlobal; Nanotech 139-145, Transhuman 153-154. Gibraltar Tunnel shares TECH_AUTOMATED_TRAFFIC with
the live round-11 Bering Strait Crossing (also a strait link with trade routes); a different real project, plan's
pick, kept - noted only. Map categories: Moon Village + ILRS LUNAR, Mars Ice Home MARTIAN, Nautilus-X orbital;
Dragonfly / Neptune Odyssey Earth-built missions - accepted.

## 4. Facts (re-fetched by me, 2026-12-05)
Confirmed: Gibraltar (14 km shortest crossing set aside, 900 m deep, Fez 16 June 1979 by the two kings, SECEGSA 1981,
SNED, seabed surveys, ~65 km, up to 475 m below sea level at the Camarinal Sill, longest rail and undersea tunnel,
car ferries); Moon Village (Moonbase page: ESA endorsed 2015, international public and private partners, 2017 "an
understanding, not a single facility", first step to Mars, ISS successor, China and NASA interest, Association in
Vienna Nov 2017); ILRS (CNSA + Roscosmos, MoU 9 March 2021, St Petersburg 16 June 2021, from 2031, super-heavy rockets
in development, robotic programmes, Chang'e 8 2028 ISRU, long-term autonomous, surface or orbit, "open to all
interested countries"); Mars Ice Home (space.com and universetoday.com pages fetched by me: NASA Langley 2016
feasibility study with SEArch+ and Clouds AO, inflatable shell of water ice, radiation and structural support, CO2
insulation, robots, filled before the crew, 1 m3 a day, 400 days, water for the crew or rocket fuel; "translucent"
in the art is on the Universe Today page); Nautilus-X (Jan 2011, NASA Technology Applications Assessment Team, name,
1-24 months, six crew, Lagrange point of Moon or Mars, stopover, centrifuge, inflatable modules, water and slush
hydrogen tanks, emergency station and hospital, US$3.7 billion, never past drawings, cancelled for budget); Dragonfly
(largest moon of Saturn, abundant complex carbon chemistry, water ice, interior ocean, liquid hydrocarbons, APL April
2017, 27 June 2019 fourth New Frontiers, eight rotors, radioisotope power, July 2028 / 2034, Ahmakiq Undae SW of Selk,
~3 years, 20-30 sites, 115 km, first aircraft on Titan, prebiotic chemistry); Neptune Odyssey (Voyager 2 25 Aug 1989
only visitor, APL-led concept for NASA, 2033 / 2049, atmospheric probe, retrograde orbit for Triton, captured Kuiper
belt object and ocean world, 2023-2032 Decadal Survey chose the Uranus orbiter for logistics and cost).

Changed through `gen_zu.py`:
- Gibraltar: "their surveys of the seabed have gone on ever since" -> "the two have commissioned surveys of the
  seabed" ("ever since" not on the page). "from Punta Paloma near Tarifa to Cape Malabata near Tangier" -> "crossing
  west of Tarifa in Spain and east of Tangier": the page gives Punta Paloma only for an earlier proposal; the current
  route is described as west of Tarifa and east of Tangier.
- Nautilus-X: "as a stopover for landing missions" -> "as a stopover on long missions" (the page: "a stopover to
  long-term missions for the Moon or Mars").

## 5. Text rules
ASCII, no percent sign, no colon in names; strategies without digits. Each proposal / study / concept is marked in
its name and its pedia ends "In this game ..." so it is not passed off as history. No living persons (the Nautilus-X
engineers, ESA's Director General, the Desertec physicist, Dragonfly's PI unnamed); no living body or trademark as an
item name after the rename.

## 6. Engine sense and balance
Ratios 1.02-1.27 over the medians (Nanotech 1.64, Transhuman 5.50). All effects local. Gibraltar's +2 routes, +25
trade, +50 foreign trade against live Channel Tunnel (2 / 50, col 112), Bering Strait Crossing (3 / 65, col 139),
Feitoria (foreign 50): inside the range. Space items: no food, no percent effects, no trade routes (ROUND9 caps);
the three R11-SPACE notes (LUNAR / MARTIAN named-world categories) are the allowed case. Dragonfly / Neptune Odyssey
reach the high Transhuman median with flat research 65 / 70 - as the round-11 Transhuman wonders do.

## 7. Art requests
16 rows; silhouettes differ (tunnel portal, mixed lunar domes, regolith base with drill rig, ice dome, ring-wheel
ship, mirror field with pylons, eight-rotor lander, dish orbiter at Neptune). No flags, emblems or real faces. No
change (the renamed wonder keeps its desert-mirror briefs).

## Open
Nothing beyond the file-layout note; Gibraltar beside the Bering Strait Crossing on one tech is noted only.
