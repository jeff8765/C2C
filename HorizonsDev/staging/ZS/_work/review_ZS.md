# Review of batch ZS (reviewer r14-rev-w, 2026-12-05)

Author r14-wonder-b. Note on layout: the author's notes and art table sit at the batch root (`ZS\notes_ZS.md`,
`ZS\art_ZS.tsv`), not in `_work` as PRIMER 1 / the model batches have them; the generator writes `art_ZS.tsv` there.
Harmless for the validator; the art build of stage B must look there (or the generator be pointed at `_work`).

## 1. Rebuild and re-check
| check | before | after |
|---|---|---|
| `gen_zs.py` | 10 wonders, ratios 1.03-1.24 | same ratios (texts and art only changed) |
| `verify_zs.py` | 11 plan rows, 10 wonders, 0 faults | same |
| `names_r14.py --batch ZS` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 10 ok, 0 PRICE / WEAK | same |

## 2. Against the plan (W4)
All 10 main rows written on the plan's live technologies (columns 98-114, Atomic, none bGlobal / disabled);
reserve Ostankino Tower rightly unused. Kariba vs round 11's Akosombo (author's doubt): KEPT - two real, different
dams; Kariba differs in effects (Engineers, cleaner air) and story (Operation Noah, the Tonga resettlement); the
game already holds several dams per era.

## 3. Facts (re-fetched by me, en.wikipedia.org article pages, 2026-12-05)
Confirmed on the pages: Sydney (Bradfield chief engineer, 24 March 1924 Dorman Long of Middlesbrough, arch met
19 Aug 1930, 504 m, 134 m, six million rivets, 52,800 t, sixteen deaths, 19 March 1932 de Groot of the New Guard
before Premier Lang, Coathanger, widest long-span until Port Mann 2012); Chicago Pile-1 (west stands of Stagg Field,
unused for football since 1939, team of about 30, 45,000 graphite blocks, uranium metal and oxide, cadmium control
rods, no shielding or cooling, 2 Dec 1942, 49 present, 15:25, 4.5 minutes at 0.5 W, Compton's telephone code to
Conant - genuine wording on the page, moved 1943 and rebuilt as CP-2, NHL); ENIAC (Aug 1942 proposal, BRL firing
tables, Eckert, Moore School, Project PX, secret work from 1943, first programmable electronic general-purpose
digital computer, 30 m / 27 t / 150 kW / 18,000 tubes, the six programmers by name, 15 Feb 1946, "Giant Brain",
Aberdeen, retired 2 Oct 1955); Kariba (double-curvature arch, Federation of Rhodesia and Nyasaland, 1955-1959,
128 x 579 m, 86 deaths, Queen Mother 17 May 1960, 280 km, 185 km3, a station on each bank, Copperbelt, 57,000
Tonga, Operation Noah 1958-1961 ~6,000 animals); Nuremberg (four powers, Palace of Justice relatively intact with
attached prison, 20 Nov 1945 - 1 Oct 1946, 22 defendants, six organisations, three charges, twelve death sentences,
first simultaneous interpretation, Holocaust a major focus, ILC 1950, "true beginning of international criminal
law"); Maracana (2 Aug 1948, 24 June 1950 unfinished, overtook Hampden Park, 16 July 1950 2-1, 199,854 official,
Maracanazo, Mario Filho 1966, 2014 final, 2016 ceremonies, 73,139); Parkes (20 km north, 64 m, 1961, Taffy Bowen,
CSIRO Radiophysics, war radar, Carnegie + Rockefeller half, 1962 3C 273 occultations -> first quasar, Apollo 11 TV,
more than half the pulsars, FRBs found in its 2001 archive data, DSN copied it, Murriyang / Biyaami); Vostok 1
(12 April 1961, Baikonur, Poyekhali, one orbit, apogee 327 km, ejected at 7 km, south-west of Engels, Saratov,
Korolev, 12 of 24 launches had failed, Cosmonautics Day); Hiroshima (8:15, 6 Aug 1945, 600 m / 150 m, Czech architect
Letzel, 1915, everyone inside killed, kept as a ruin, "as many as 140,000" (park page), Tange, cenotaph aligned to
frame the Dome, Peace Flame 1964, Sadako Sasaki's cranes, WHS 1996); Antarctic Treaty (IGY 1957-58, 12 countries,
55+ stations, Eisenhower convened, Washington, 1 Dec 1959, 23 June 1961, south of 60 S incl. ice shelves, bans,
inspections, first Cold War arms-control agreement, 58 parties).

Changed through `gen_zs.py` (a claim not on the page, or a figure the sources dispute, removed):
- Sydney: "for generations the way across was by ferry" - not on the page - dropped.
- ENIAC: "proposed ... to the United States Army" -> "proposed ... to compute artillery firing tables for the United
  States Army" (the page has the purpose, not that the proposal went to the Army).
- Nuremberg: "Critics said it judged acts that had not been crimes when they were done" -> "Critics objected that it
  made aggressive war a crime after the fact" (the page: "retroactive criminalization of aggression").
- Maracana: "the silence of that afternoon is remembered as the Maracanazo" -> "the defeat is remembered as ..."
  (the page names the defeat so).
- Vostok 1: "lasted 108 minutes" -> "lasted less than two hours": the page cites a source that it was 106 minutes,
  "not 108 minutes, the duration that was reported for 50 years" - disputed figure avoided.
- Antarctic Treaty: "some on land that others claimed" and "the sharing of its results" - not on the page -
  dropped; "To keep the peace there" -> "To keep the Cold War from spreading there" (the page's reason).

## 4. Text rules
ASCII, no percent sign, no colon in names; strategies without digits. Hiroshima, Nuremberg and Chicago Pile-1 in
museum tone. Chicago Pile-1's code phrase is quoted as the page prints it. Treaty and trial as World Wonder
buildings: decision 9 / 13 (a deed or campaign may be a building).

## 5. Engine sense and balance
- Shape as PA (same writer pattern as ZP); tags pass the validator. Ratios 1.03-1.24 x median 5.24.
- Empire-wide lines and their live precedents, all checked by scan: Hiroshima `iGlobalWarWearinessModifier` -10 =
  Coventry Cathedral -10 (104), World News Network -10 (103), Nobel Foundation -10 (83); larger ones exist (Mt
  Rushmore -25, CN Tower -75). Nuremberg `iEnemyWarWearinessModifier` 25 = Peace Palace 25 (86).
  `iSpaceProductionModifier` (Parkes 15, Vostok 25; city-local) against SETI Program 50 (105), Tanegashima 25 (107),
  Tsiolkovsky House 25 (92). Accepted.
- No food (Kariba's planned fish food rightly dropped), no population. Kariba `bPower` as Akosombo; Antarctic polar
  vicinity gate kept (the plan's polar identity; it does not change the value).

## 6. Art requests
Changed: Nuremberg icon and splash asked for "a row of flags" / "four flags" - the flags of France, the Soviet
Union, the UK and the US (living states) - replaced by plain draped curtains, "no flags", and the dock figures made
anonymous (the defendants were real persons). Antarctic icon / splash "a ring of different flags" -> a ring of bare
flagpoles, "no national flags". Others fine; silhouettes differ (steel arch, graphite pile, cabinet wall, arch dam,
courtroom, oval bowl, dish, rocket and capsule, ruined dome, polar huts).

## Open
Nothing for the coordinator beyond the file-layout note above.
