ACCEPTED (after fixes, 2026-11-15) - findings 1-3 fixed by r8-xa and re-checked

(First verdict: ACCEPTED WITH FIXES (r8-rev-world, 2026-11-15) - no BLOCKER, 3 FIX (one number, two sentences), notes.)

# Review of batch XA ("the Almanac": 30 buildings, 10 World Wonders)

Reviewer: r8-rev-world. Read: `notes_XA.md`, `_work\gen_xa.py` (the whole table and the emitter), the staged building
and text files, `art_XA.tsv`. My scripts (`content\r8\review\_work\r8-rev-world\`): `xa_peers.py` (live ordinary
buildings of nearby cost columns with commerce / yield / trade-route modifiers), `xa_replaced.py` (every prerequisite
building XA names, and which live buildings replace it), `subject_scan.py` (the subjects in all staged round-8 texts).

Runs (2026-11-15): `hz_validate.py staging\XA` -> `ERRORS: 0 WARNINGS: 0`; `validate_r8.py staging\XA` -> `ERRORS: 0
WARNINGS: 0`; `verify_xa.py` -> 0 problems, 4 notes (the era outliers); `names_r8.py --batch XA` -> 0 clashes.

## The coordinator's three points

* **Four buildings one era outside their theme's span: accepted.** Anatomy Theatre on Anatomy (the live Anatomy Lab,
  which it requires, is on the same technology; Padua 1595 is the subject's own date); Venture Capital Firm (1946),
  Startup Incubator (1959), Garage Workshop (1938-39 and the 1970s) in the Atomic era, where that history happened.
* **Venture Capital Firm: too high** - finding 1.
* **The overlap list: right.** The near-hits named in the notes exist and are built next to, not repeated; the
  replacement chains the notes promise are complete (finding 4). The live Dentist (Medicine) takes over exactly when
  the Bow-Drill Tooth Healer obsoletes (Medicine) - a clean hand-off. No staged round-8 batch builds any XA subject:
  the only hits are NV's Itinerancy promotion text naming Bede and WC's Paracas Healers naming trepanation (Andean,
  a unit) - different things. The calendar split with JA holds (JA has the Julian reform; XA's Priests' House cites
  the Babylonian diaries in one line of context).

## Findings

1. **FIX - play: Venture Capital Firm.** +5 percent gold and +5 percent research on an ordinary building at Applied
   Economics (column 75). Live ordinary buildings of columns 68-84 with commerce modifiers give 1 or 2 percent: the
   Credit Union - same technology, same Bank prerequisite - 1 gold; Telephone Network 1/1/1; Computer Network 1/1;
   Aluminium Co. R&D 2 research; Zuse Computer 2 research; the hotels and casinos 1. Set it to **+2 gold, +2 research
   percent** (the top of its neighbours) and keep the Merchant slot; if it then looks thin, add a flat +3 gold. (The
   other XA modifiers are in line: production +5 percent where live buildings give 5-25, food +5 where the Family
   Farm gives 10, trade routes +5 / +10 where the bridges give 6-11.)

2. **FIX - text, Birch Tar Healer.** "Neanderthals made it some 200,000 years ago ... at sites such as Konigsaue in
   Germany and Campitello in Italy" dates both sites to 200,000 years; only Campitello is that old - the Konigsaue
   pieces are some 45,000 years old (more than 40,000). Write: "Neanderthals were already making it some 200,000 years
   ago, as finds at Campitello in Italy show, and later at Konigsaue in Germany, to fix stone tools into handles".

3. **FIX - text, Trade School.** "became part of the New York City College of Technology in the 1970s": in 1971 the
   Voorhees Technical Institute merged into New York City Community College, which only took the name New York City
   College of Technology in 2002. Write "merged in 1971 into the college that is today the New York City College of
   Technology". ("Voorhees" is the right spelling - Enders M. Voorhees.)

4. **NOTE - engine, all sound.** Tag paths are live (both validators); GreatPeopleUnitType values are the live
   great-person units (UNIT_DOCTOR 15 live uses, UNIT_GREAT_STATESMAN 4, ...). Wonders use only construction-time
   gates (population, buildings), no bonus gate. Player-wide effects (GlobalBuildingExtraCommerces) sit only on the six
   wonders. Replacement chains (`xa_replaced.py`): every OR list that names a live building which a later one
   replaces also names the replacements (healers -> Megacomplex, beads -> Manufacturing District, forge ->
   Megacomplex, printers -> Manufacturing District, harbor -> Ocean Administration, String Instrument Maker -> Music
   Factory); the AND prerequisites (Library, University, Bank, Factory, Anatomy Lab) are replaced by nothing. The
   Calendar Priests' House obsoletes at Astronomy (column 52), ten columns after The Reckoning of Time (Theology, 42)
   starts rewarding it - a real window; the calendar wonders' use of it as a prerequisite rests on the obsolete-
   prerequisite waiver, as the notes say.
5. **NOTE - play.** Costs = the table at the frozen cost column (x1 / x6); wonders' effects (10 percent research at
   Printing Press for Vesalius, 10 / 10 percent at Virtual Society for the Halle Freyssinet, a cheap Shanidar Cave at
   column 9) sit inside the live wonder envelope. Only two small penalties (-1 gold on the Splint Binder and the
   Priests' House), both on buildings the player's Transhuman game can no longer build. No new upkeep, no popups
   beyond a built wonder's own splash.
6. **NOTE - history checked** (Wikipedia unless named): Chankillo (third century BC / 250 BC, 300 m, a day or two,
   Ghezzi and Ruggles 2007, UNESCO July 2021), ARDC (1946, Doriot / Flanders / Compton, 70,000 dollars for 70 percent
   of DEC in 1957, 355 million by 1971), the Winchester organ (400 pipes, two players, 70 blowers) and Halberstadt 1361
   (twenty bellows, ten men, fist keys, first chromatic layout), gamelan (present form under Majapahit, Borobudur 8th
   century, Guntur Sari and Guntur Madu as the Sekaten sets, UNESCO 15 December 2021 - leaving out the 1566 date was
   right), birch tar (Otzi's hafting, Kierikki chewed tar with tooth marks, antiseptic phenols, Vishnevsky) - right
   except finding 2. From my own knowledge, consistent with the notes' sources: Elliot Smith's splints (BMJ 1908),
   Mehrgarh dentistry (Coppa et al., Nature 2006), Ensisheim trepanation, Shanidar (Solecki, Shanidar 1 and 4, 2014-
   work), the 19-year cycle from about 499 BC, Meton 432 BC, Gutenberg's 1457 almanac, the 1603 English Stock and
   Carnan 1775, Franklin 1732-1758, Bede in the 720s and Dionysius 525, Ruckers 1579, Broadwood and Beethoven 1817,
   Amati's Charles IX set and Stradivari (1737, about 650 surviving), Cristofori (1700 inventory, Maffei 1711, three
   pianos 1720 / 1722 / 1726), Padua 1595, Susini and the Josephinum, the Anatomy Act 1832, the Fabrica June 1543,
   Ibn Battuta and the akhis, Ahi Evran 1261, the Edinburgh School of Arts 16 October 1821, Gregoire 10 October 1794
   and the 1819 chairs, Rochdale (28 founders, 24 October / 21 December 1844, 31 Toad Lane, ICA 1937), Hjedding
   10 June 1882, the 1934 waterfront strike (83 days), Max Havelaar 15 November 1988, Horta's Maison du Peuple
   (1899 - 1965), Batavia 1959, 367 Addison Avenue and Fantasia, Station F (June 2017) - right. No quotations; no
   living private person named; firms only inside history texts. ASCII, no forbidden characters.

## What the author must do

Findings 1-3 in `gen_xa.py`, re-run gen, `verify_xa.py`, `validate_r8.py`, `names_r8.py --batch XA`; tell me
(`r8-rev-world`).

## Re-check (2026-11-15)

Read in the staged files: Venture Capital Firm CommerceModifiers 2 / 2 + flat 3 gold + Merchant slot; the Birch Tar
sentence dates only Campitello to 200,000 years ("and later at Konigsaue"); the Trade School "merged in 1971 into the
college that is today the New York City College of Technology". `verify_xa.py` 0 problems; `validate_r8.py` 0 / 0.
