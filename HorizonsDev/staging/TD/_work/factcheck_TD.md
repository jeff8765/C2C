# Fact check TD (independent checker, 2026-11-14)

Only findings are listed.

| text key | what the text says | verdict | correction (as applied) | source |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_GRAVITATIONAL_LENSING_PEDIA | "in 1919 expeditions led by Arthur Eddington and Frank Dyson" | IMPRECISE | "in 1919 expeditions organised by Frank Dyson and Arthur Eddington measured the shift of stars beside the eclipsed Sun" (Dyson, Astronomer Royal, organised them and stayed in England; Eddington led the Principe party, Crommelin and Davidson the Sobral one) | https://en.wikipedia.org/wiki/Eddington_experiment |

The author's UNVERIFIED list, resolved:
- Einstein quotation "Of course, there is no hope of observing this phenomenon directly." (Science 84, 506, 1936): attributed with this wording to the 1936 paper by the University of St Andrews (2017 release) and the MOA group of the University of Canterbury (https://spcs.canterbury.ac.nz/moa/gravitational_microlensing.html); the paper's other sentence ("there is no great chance of observing this phenomenon...") is confirmed in Renn and Sauer, MPIWG preprint 160 (https://mpiwg-berlin.mpg.de/sites/default/files/migrated/p160.pdf). The paper text itself was not reachable (paywall). Kept; not a finding.
- Great people's life dates: all confirmed - Peale died 14 May 2015 (https://chancellor.ucsb.edu/memos/2015-06-05-sad-news-professor-stan-peale), Eshleman died 22 September 2017 aged 93 (https://news.stanford.edu/stories/2017/10/von-r-eshleman-stanford-electrical-engineer-pioneer-planetary-radio-sciences-dies-93), Birch 25 May 1956 - 4 July 2012 (https://en.wikipedia.org/wiki/Paul_Birch_(writer)), Cleator 1908-1994 (https://pioneersofflight.si.edu/content/philip-ellaby-cleator-0); the others as known. Note: the Smithsonian calls Cleator a young office worker when he founded the BIS; Centauri Dreams calls him an engineer - "engineer and writer" left as is.
- Philberth probe: 1968, Jarl-Joset station, stopped at 1,005 m - "more than 1,000 meters" stands (https://icedrill.org/library/thermal-probe-deep-drilling-method-egig-1968-station-jarl-joset-central-greenland).
- McInnes "halo orbit", Forward patent of 2 February 1993: confirmed (https://en.wikipedia.org/wiki/Statite).
- Enzmann 1964, three million tons, ~600 m, crew 200: confirmed (https://en.wikipedia.org/wiki/Enzmann_starship). Dyson 1970 (Vanuxem Lecture), Moore 1956, NASA 1980 at Santa Clara, chips as vitamins: confirmed (https://en.wikipedia.org/wiki/Self-replicating_machine).
- 550 AU (Einstein's figure 542): "begins about 550" is acceptable rounding. Venus 1.91 x sunlight, Saturn 1/90, Neptune 1/906, CO2 critical 31 C and triple point -56.6 C: arithmetic and data right. Starwisp wire mesh, the 2000 Lightcraft flight at White Sands, Forward 1984 two-sail stop, Ehricke's lunetta / soletta, salt in the Enceladus plumes, von Neumann's constructor / copier / controller: standard and consistent with the sources; not findings.
- Tesla, Kepler (Rosen), von Neumann, Oberth, Commoner, Gold, Forward, Bernal quotations: wording matches the named sources.

checked: 9 quotations, 5 world wonders + 1 national wonder, 0 events, 9 technology + 11 building pedia texts and 12 great-people notes; findings: 1

## Applied

The one finding applied in `_work\gen_td.py` (text only). Nothing for the coordinator.

Note: while I worked, another agent applied the coordinator's re-home decisions to `gen_td.py` and `notes_TD.md`
(17 -> 15 re-homes); my edit is in the current file and I re-ran the generator after theirs.

Last lines of the three tools after the change (same as before it, except 15 re-homes instead of 17 - the coordinator's change, not mine):
- `gen_td.py`: `HZ_MICROLENSING_OBSERVATORY  REG TECH_HZ_GRAVITATIONAL_LENSING  cost 10155  pedia 109 words  strat 17 words`
- `verify_td.py`: `verify_td: 17 buildings (11 ordinary, 5 WW, 1 NW), 9 technologies, 87 texts, 15 re-homes (1 joint), 77 other staged text files read, 0 errors, 1 warnings`
- `hz_validate.py`: `ERRORS: 0   WARNINGS: 1` (the accepted Worldship Yard joint-move warning)
