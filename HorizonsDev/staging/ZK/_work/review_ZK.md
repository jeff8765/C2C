# Review of batch ZK (round 14, infill F3 late Industrial) - reviewer r14-rev-f, 2026-12-05

Method as in `..\..\ZL\_work\review_ZL.md`; live texts by `..\..\ZJ\_work\rev_live.py`, fact extracts
`_work\rev_facts_zk.out` (checks `rev_checks_zk.txt`, `rev_checks_zk2.txt`); verifier `..\..\ZI\_work\verify_infill.py ZK`.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zk.py` | 15 buildings | 15 buildings |
| `names_r14.py --batch ZK` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 1` (R11-F4, Film Archive -> ZL's Television Archive) | the same |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_infill.py ZK` | 0 FAIL, 2 NOTE (same edge) | 0 FAIL, 2 NOTE |

## 2. Duplicates of live buildings (functions grepped, wonders included)

No same-function duplicate found. Overlaps checked and kept: X-Ray Tube Works (maker) vs Radiology Clinic (user);
Transformer Works (factory) vs Substation (grid); Tank Farm vs core Oil Refinery; Diver Training School vs Winchester
Diving Works (one diver's feat); Chilled Water Plant vs Cooling Centre (public cooled shelter) and the core Heating and
Cooling District (Information era, needs Metropolitan Administration - noted; emit_infill has no replacement-only field
and an ObsoleteTech would strand the plant in cities that cannot build the district); Railhead Stockyards vs core Meat
Packing Plant (holding pens vs packing); Carbon Electrode Works vs Arc Light Station; Film Archive vs Sound Archive
(its gate) and the Paris Film Archive wonder; Seed Testing Station vs Plant Breeding Station; Cryogenic Laboratory vs
Air Separation Plant (research vs industry); Children's Aid Society vs Juvenile Court and the child-relief capstone;
Canal Colony / Headworks (no live barrage or colony building).

Texts that retold a live wonder of the same tech were changed: Canal Pilot Station (the Kiel Canal paragraph - the
Kiel Canal wonder's own text - replaced by the work of canal pilots in general); Swing Bridge (the Barton swing
aqueduct of the Manchester Ship Canal wonder's text removed; Tyne and El Ferdan kept).

## 3. Strength and food

- Transformer Works: +5 percent production unconditionally where the same-tech Substation gives +5 only with power -
  `bPrereqPower` added (summary / strategy say so).
- Children's Aid Society and Canal Colony: `iPopulationgrowthratepercentage -5` removed (the author asked; the brief
  allows no food or population gifts; finding homes for children is no growth). Summaries and strategies updated.
- Headworks river-tile food and Seed Testing iFoodKept stand (precedents Noria, Granary). Others at or below the
  author's neighbour table.

## 4. Obsolescence

Film Archive -> Television Archive (ZL, kept by the ZL review) at Videotape col 115: ZK and ZL must be installed and
removed together (coordinator, decision 15). Nothing else obsoletes; no gate is replaced before its user's column.

## 5. Facts

Checked in the saved pages: Roentgen 8 November 1895, Crookes / Coolidge 1913; transformer (Gaulard and Gibbs 1882,
Turin 1884, ZBD 1884-1885); pilots (Greece and Rome, pilot boats, Panama full charge; Kiel pilots and helmsmen); swing
bridges (pivot, gate type, Tyne 85.7 m, El Ferdan 340 m); oil terminal (Shukhov 1883, Branobel); diving dress (Deane
1820s, Whitstable 1829, Royal George 1834, 28 cannon); Paris cooling 1991 / 2006 / 44 + 13 MW; Abilene 1867 / McCoy;
Union Stock Yards Christmas 1865; arc lamp; film preservation; FIAF Paris 1938; ISTA 1924 / Nobbe 1869; Kamerlingh
Onnes 1882 / 1904 / 10 July 1908 / 1911 / 1913; Children's Aid 1853 / Brace / orphan trains 1854-1929 / 250,000;
Punjab canal colonies (nine, 1885-1940, Sidhnai, Lyallpur, chak); Delta Barrage 1833-1862. No change needed beyond
section 2. Living persons: none.

## 6. Text rules and art

ASCII, no percent sign, no ':' in names. 15 art rows, silhouettes differ. Nothing to fix.

## 7. Open (coordinator)

- Tie ZK and ZL at install / removal (Film Archive -> Television Archive), or strip the edge as notes_ZK section 2 says.
- Growth-rate lines: removed here; say if the house wants them back (author's question in notes_ZK section 4).
