# Review of batch FO (round 17 "Mosaic", Information) - reviewer r17-rev4, 2026-12-19

Taken up when `notes_FO.md` existed and the validator gave `ERRORS: 0` (no file of the folder changed for 3 minutes
before I started). All changes through `_work\gen_fo.py` (copy of the author's version before my edits:
scratchpad only). No Type, no art id renamed. Technology pedias read with a copy of FS's dump helper
(`_work\rev_techdump.py` -> `_work\rev_techdump.txt`, read only).

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| gen_fo.py | 0 text/shape fault(s) | 0 text/shape fault(s) |
| names --batch FO | 0 clash(es) | 0 clash(es) |
| validate_r17 | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| cost_r17 check | 0 PRICE / WEAK | 0 PRICE / WEAK |
| value_r17 | 23 buildings, 0 flagged, production 0.88 | the same (no number changed) |
| verify_fo | faults 0 | faults 0 |

## 2. Against the plan

22 rows, need 23, staged 23 (REG 17, NW 1, WW 5; wonders 6 of 23 = 0.26). PrereqTech = the row's technology on every
item, no further TechTypes, no religion / corporation / civic / resource gate; one coast gate (Subsea Vehicle Yard,
`bWater`, a yard for underwater robots - fits). Genesis Biology (need 2, no wonder today) has one ordinary (DNA
Barcoding Laboratory) and one World Wonder (Open Tree of Life); its live pedia defines the technology as
phylogenetics, so both fit exactly.

## 3. Worth, theme, gates

Every item between core median and p75 (ordinary / NW) or median and 1.6 x (WW) of INF; production on 15 of 17
ordinary (the two without are clinics, not workplaces). Military technologies get what stands behind their units
(pilot school, test range, pulsed power works, catapult works, LVC training range) - decision 4.2 exactly. Earth
only, no ObsoleteTech, flat food only on Earth items (Gene Bank, Crop Editing Station, barcoding lab 1).

Judged, not changed:
- Open Tree of Life as a World Wonder (author's doubt): kept. A real collaborative work with a date (draft of 2.3
  million species, September 2015), the defining product of the phylogenetics this technology is; the need-2 row has
  no wonder today (decision 4.3).
- The World Wonders sit at 6.37-6.63 per 1,000 against the 6.70 cap - inside the band; the author's warning about a
  later re-pricing stands as a note.
- Three clinics with a Doctor slot (FO Precision Medicine Clinic, FO Neuroprosthetics Clinic, FS Rehabilitation
  Robotics Centre) share a core shape on different technologies. FO's Neuroprosthetics Clinic made FS's centre
  DOMINATED; settled on the FS side (Great Doctor 1 there, see `..\..\FS\_work\review_FS.md`). Different medicine,
  different columns; left.
- FO Flight Recorder Laboratory's tie to Flash Memory was by theme only; now stated from the source (see 4).

## 4. Facts (author's `_work\src` re-read for every claim)

Confirmed: Whitfield 1960 / Sandia / over 50 billion dollars; STM 1981 Zurich, Nobel 1986, most in UHV near absolute
zero; Kepler 1611, Hilbert 1900, Fejes Toth 1953, 1998, Flyspeck 2014 Isabelle + HOL Light, Forum of Mathematics Pi
2017; Green Belt (1970 satellite pictures, early 1980s Bavaria / Thuringia birds, 300 signatories, 2003 conference,
IUCN, Gorbachev patron); Venice balloons July 1849, Torres Quevedo Telekino 1903, target drones of the 1920s-30s;
Warren 1953 / 1956 / 1958, Hardingham 1958, US 1967, 3,400 g, orange; protein engineering 168 billion by 2017; HBP
(1 Oct 2013 - 2023, 1 billion euros, EPFL, Geneva office, 154-researcher letter July 2015, EBRAINS); Hungarian Grey
(4.9 million 1884, 280,000, 187 + 6, 10,310 in 2012); inkjet (early 1950s, piezo DOD patent 1950, late 1970s, IRIS);
China parcels (7,500 firms 2011, 3.05 billion 2017 +18 percent, 80 billion H1 2024); DEW (Libya Aug 2019 claim, ADS,
untested long-term effects); JSC-1 1994, 2005 three grades; FDA table Feb 2020, warfarin; Sandia 1971, PBFA-II -> Z
1996, flashover; glass fibre in Bakelite 1935, 787 / A350, carbon-carbon brakes, nanoindentation mid-1970s; EMALS
(121 MJ, 6,400 -> 5,205 rpm, 45 s, 134 launches late 2011, Ford); cochlear implant 1957 Djourno / Eyries, 1961, 1977,
FDA 1985, 736,900; DNA barcoding 2003, COI / ITS / RuBisCO, barcoding gap, uses; ToL Web 1995, 300 biologists to
2011; Open Tree June 2012, NSF three-year, ten universities, supertree, Sept 2015 2.3 million; CRISPR 2012, Nobel 2020,
ECJ July 2018, GABA tomato Japan 2020; LVC definitions, NTC Mojave, 11th ACR; POODLE 1953 Rebikoff, CURV 1960s,
SPURV 1957, Titanic, nodules; MARS-500 (2007-2011, IBMP, 3 June 2010 - 4 Nov 2011, six men, 25 minutes, walks
February 2011, condition on exit).

Rewritten:
- Open Tree of Life: "its tree held some 36,000 species" (Tree of Life Web Project) is not in the source - removed.
- Parcel Sorting Hub: the 812 million orders of 11 November 2017 were reported by a logistics network for the whole
  festival, not received by "one carrier" - re-worded.
- European Green Belt: "Today the Green Belt links ..." -> "sets out to link ..." (the source states the aim).
- Flight Recorder Laboratory: added the sourced link to its technology - later recorders keep their data in flash
  memory, which can be erased and reused (Flight recorder page: "magnetic tapes or later flash memory-based
  technology"). The author's doubt in the notes is answered.
- Neuroprosthetics Clinic: "foot drop in partial paralysis" -> "in people paralysed on one side" (hemiplegia).

## 5. Text rules

ASCII, no percent sign, no ':' in a Description, word windows (validator R11-WORDS counted 161 on the edited Flight
Recorder pedia once; trimmed). No living person named: the only names are Whitfield, Warren, Djourno, Eyries,
Rebikoff and Gorbachev, all dead; Hales, Doudna, Charpentier and other living people are described, not named. Product names appear only in texts (Boeing 787, Airbus A350, IRIS printer, USS Gerald R. Ford), never as item
names. Weapons texts (Directed Energy Test Range) in museum-label tone.

## 6. Art requests (`_work\art_FO.tsv`, 29 rows)

23 buttons, 5 WW splashes and one NW splash (National Animal Gene Bank - harmless extra; the author's notes say "no NW
splash"). Every brief names shape, material / colour and setting; no two FO buttons share a silhouette. No change.

## 7. Open

Nothing for FO. Cross-batch: the clinic shape (3) is noted, not a fault.
