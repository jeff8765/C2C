# Fact check TB (independent checker r7-fc-3, 2026-11-14)

| text key | what the text says | verdict | correction, as ready-to-use wording | source (URL) |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_PLATE_TECTONICS_PEDIA | "it gave volcanology and earthquake engineering their foundations" | IMPRECISE (both fields are older: the Vesuvius Observatory dates from 1841, seismic building codes from the early 20th century; plate tectonics gave them their explanation, not their foundation) | "Plate tectonics explains mountains, volcanoes, earthquakes, ocean basins and the ores that gather along old plate edges, and it gave volcanology and earthquake engineering a common explanation of why the ground moves where it does." | https://en.wikipedia.org/wiki/Vesuvius_Observatory ; https://en.wikipedia.org/wiki/Earthquake_engineering |

Notes (no finding):
* Beebe quotation checked in the 1906 first edition text (archive.org, birditsformfuncti00beeb): "but when the last
  individual of a race of living beings breathes no more, another heaven and another earth must pass before such a
  one can be again." - "living beings" is right; the shortened clause keeps the sense.
* Other quotations correct: Aristotle, Parts of Animals 645a (Ogle); Sirach 38:4 KJV; Darwin, Autobiography; Hutton
  1788 core clause; Ortelius via Kious and Tilling (USGS); Leopold, Round River; Revelle and Suess 1957.
* Author's UNVERIFIED items resolved as correct: Theophrastus IX.8 (night cutting, three circles round the mandrake
  with a sword); Pliny's dedication AD 77 and death AD 79; Leiden 1590, Chelsea 1673; Cook / Banks / Solander 1768,
  La Perouse 1785, Humboldt and Bonpland 1799-1804, Chimborazo 1802 (and the Naturgemaelde); Linnaeus the Younger
  died 1783; AMS late 1970s, Boltwood 1907, Holmes 1913; Vine and Matthews 1963; IUCN Fontainebleau 1948; Soule 1985
  "crisis discipline"; Sleipner 1996.
* Wonders (Aristotle's Lagoon incl. Darwin's 1882 "mere school-boys to old Aristotle", Padua, Beagle, Linnean Society,
  Lamont, Red List): all dates, names and numbers check out.
* Living person named in passing: Svante Paabo (De-Extinction pedia, Nobel 2022) - a public figure mentioned, not the
  subject; left as is (coordinator may drop the clause if the rule is read strictly).

checked: 8 quotations, 6 wonders (5 WW + 1 NW), 0 events, 21 other texts (8 tech pedias, 10 buildings, 11 great people); findings: 1

## Applied

The finding is applied in `_work\gen_tb.py` (text only; Plate Tectonics pedia now 175 words).

* `python staging\TB\_work\gen_tb.py` -> `no problems`
* `python staging\TB\_work\verify_tb.py` -> `verify_tb: 16 buildings (REG 10, WW 5, NW 1), 8 technologies, 80 text keys, 30 art rows - 0 problems` (as before)
* `python tools\hz_validate.py "<abs>\staging\TB"` -> `ERRORS: 0   WARNINGS: 1` (as before: the RISKY Svalbard re-home)
