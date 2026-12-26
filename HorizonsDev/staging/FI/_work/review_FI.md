# Review of batch FI (round 17 "Mosaic", Industrial) - r17-rev3, 2026-12-19

## 1. Rebuild and re-check (before -> after)

| check | before | after |
|---|---|---|
| gen_fi.py | 0 text/shape faults | 0 text/shape faults |
| names --batch FI | 0 clashes | 0 clashes |
| validate_r17.py | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| cost_r17.py check | 0 PRICE / WEAK | 0 PRICE / WEAK |
| value_r17.py | 29 buildings, 0 flagged, production share 0.67 | same (no number changed) |
| verify_fi.py | faults 0 | faults 0 |

## 2. Against the plan

24 plan rows, need 29, staged 29 (REG 21, NW 2, WW 6); every row met; every PrereqTech = its row's technology;
no religion / corporation / civic / bonus gate (counts by decision 1). Wonders 8 of 29 (28 percent).

## 3. Worth building

Every item sits in its band (ordinary / NW median..p75, WW median..1.6 x; table in the value tool output), no flag.
XML read against live neighbours: Great Eastern against Alamo / Arc de Triomphe (same WW shape: iConquestProb 100,
bNukeImmune, movie tag, CommerceChangeDoubleTimes only where culture); Tyre Works against the live Rubber Goods Works
(TG, same technology: bonus-gated, obsoletes at Smart Dust into Materials Conglomerate) - Tyre Works is distinct
(tyres, wheeled-unit production, no bonus gate), not a renamed copy. Production in 14 of 21 ordinary; every
workplace (forge, works, mill, factory) has hammers. Gates (coast x3, area 10 for the Great Eastern, hills/peaks
vicinity for Ben Nevis) can be met in an ordinary city. Need-2 rows with no WW today: Steampunk, Refining,
Combustion, Marxism each got one ordinary + one WW; Polymerization two ordinary works - accepted by decision 8: I
found no true Industrial anchor either (Bakelite and linoleum are products; the round-14 candidate census holds
nothing for plastics). No single filler number (decision 8): the big-number items (Land Mortgage Bank gold 6,
Ben Nevis research 12, Das Kapital research 11, Gertie culture 10) each spread over 3-5 fitting effects.

**Life (decision 4.7).** Nothing in FI obsoletes. Checked against the live game (audit cache, `_work\rev_obs.py`):
live ordinary buildings of live columns 81-99 - core 190 obsolete / 97 do not; Horizons pack 66 / 99 do not; the
round-14 infill model batches obsolete 1-2 items each (ZI 2/13, ZJ 2/13, ZK 1/15, ZL 2/39, ZN 0/16). Where workshops
of this age retire, it is into Nanotech megacomplexes (Metals Megacomplex, Chemicals District, Materials
Conglomerate ...) late in the tree, and for pack buildings through XR (`content\balance\replace\mapping.tsv`, e.g.
Steam Cracker -> Materials Conglomerate at Smart Dust), whose bForceOverwrite targets carry the retired buildings'
effects FOLDED in. Round 17
cannot fold (rule 10: no older round's file edited), so retiring an FI workshop into one of them would only take
its effects away from a city that already has the target. KEPT as the author left it; none replaces another
building, no PrereqOrBuildings.

## 4. Theme

Each item belongs to its technology (pedia read in `neigh_FI.txt`). Steampunk's own Civilopedia calls it a fiction
genre of a steam-powered Victorian setting: its two items are real Victorian works (Nasmyth / Bourdon steam hammer,
Brunel's Great Eastern) - fits, no fiction. Every WW date lies in the Industrial age (1854-1914). Decisions 13/14: no
house of worship anywhere; every NW name is of its age (Steam Users' Association 1855, British Economic Association
1890). Marxism's items are a workers' reading society and the book itself, told plainly.

## 5. Facts (sources = the author's fetched pages in `_work\src`, my own fetches in `_work\src\rev3`)

Checked every date, place, name and number of all 29 pedias against the page text (`_work\rev_facts.py`). Fixed:
- Great Eastern: Brunel did NOT live to her maiden voyage (17 June 1860); the explosion was on her first sea trials
  in 1859, days before his death (the page's own lead is wrong, its body is right). Breaking up took 1889-1890.
- Balloon Factory: Lowe's telegraph ascent was on 16 June 1861 above the Columbian Armory (the 11th was his meeting
  with Lincoln; rev3 fetch of Thaddeus_S._C._Lowe) - now "In June 1861 ... above the Columbian Armory".
- Salvage Corps Station: the page gives both January and March 1866 for the start - now "early in 1866".
- Gas Engine Works: the medal engine was the atmospheric engine of 1864; the medal came at Paris 1867 - reworded.
- Workers' Educational Society: Fein's educational circles were in Switzerland, not Paris; Schapper joined (did not
  lead) the League of the Just; the 1839 rising has no month in the source; "tailors, shoemakers and printers" not
  in the source - all reworded.
- Women's College: "students could read for honours in ..." not supported - now "From 1873 its students sat the
  Tripos examinations unofficially" (page: the Pioneers, Lent term 1873).
- Jewel Bearing Works: "need no oil" - the page says they CAN run unlubricated but most are oiled - reworded.
- Research Trawler Base: Murray's 1909 offer (the cruise itself was later) - no year now; Michael Sars tied to the
  institute, not to 1900; added The Depths of the Ocean (1912).
- Land Mortgage Bank: Hubbe "helped" Torrens (rev3 fetch Ulrich_Hubbe: "his part in framing the Real Property Act";
  Torrens the originator) instead of "on ideas of".
- Ben Nevis: fog "almost 80 percent of the time between November and January" - text now says exactly that span.
- Das Kapital summary line said Great Statesman 3; the XML gives 4 (summary only, not shipped) - fixed.
Confirmed as written (sample): Ruthwell 1810 and Goettingen 1801; Mounted Police Act May 1873, Cypress Hills June
1873; Hythe June 1853, 1,000 pounds, 200 instructors 1855; Freedmen's Bureau 3 March 1865, 5 million dollars,
90,000 pupils, Hampton 1868; Watt 28 April 1784, Nasmyth sketch 24 Nov 1839, Le Creusot 1840; MSUA 1854/1855, ~500
explosions in the 1860s; Mersey Act 1857; Thomson 1845/1867, 241 pounds, Dunlop 1888 May Street; Young 1847/1848,
patent 17 Oct 1850, Bathgate 1851; Lukasiewicz 1853/1854/1856, quotation of 1854, Bobrka a registered Historic
Monument of Poland, operational as of 2020; Otto 31 March 1864, 634 engines 1875, 9 May 1876; Bertha Benz 5 Aug 1888,
aged 39, sons 15 and 13, ~106 km, Wiesloch, 2008 route; Capital April 1867, 1,000 copies in four years, Russian 1872;
Ben Nevis 17 Oct 1883 - 1904, Wragge 1881, C. T. R. Wilson; Baekeland 13 July 1907 / 5 Feb 1909 / Dec 1909;
Walton 1855 / 27 Jan 1860 / 1863 / Staines 1864, Kirkcaldy 1877; Glidden 24 Nov 1874; Girton 16 Oct 1869, 1948;
Gertie 1914, first animated film with a dinosaur, National Film Registry; Die Bruecke 1905, programme 1906, linocut
(the page says they invented it); jewel bearings 1704, Verneuil 1902; BEA 1890, EJ 1891, charter 2 Dec 1902;
Ostwald 1887-1906, Nobel 1909; Credit Foncier 1852-2019; Real Property Act 1858.

## 6. Text rules

ASCII, no percent sign, no ':' in names (generator check + validator R13-COLON / R11-TEXT); pedia windows 90-160
held after the edits (generator: 0 faults). Tone: Cypress Hills Massacre and the Klan attacks on teachers are told
as a museum label; no living private person (all named people dead); "Bertha Benz's Drive" names a person and a
historical event (the official name is the Bertha Benz Memorial Route), not the company - kept.

## 7. Art requests

38 rows (29 buttons, 6 WW splashes + 2 NW splashes; the notes' "none for the 2 NW" is out of date - the emitter
writes a splash row for every wonder that has a `splash`). Every brief says shape, material and setting; no two
silhouettes alike (two banks: a sandstone front vs a counter with a deed; two oil items: barrels and still vs a
derrick in a forest). No change.

## Open

- DONE (decision 18): Tyre Works got +10 percent production with BONUS_RUBBER (BonusYieldModifiers, not a gate).
  The natural rubber trades at Chemistry (column 71), before the works' column 85. Vulcanized Rubber trades only at
  Vulcanization itself and is the live Rubber Goods Works' gate, so plain rubber was used. Value 12.89 -> 16.06 per
  1,000 (band 9.9-20.4). Validator, cost, names and verify_fi are all clean; value tool 29 buildings, 0 flagged.
- Stage B: FI's two National Wonders carry MovieDefineTag (as live pack NWs do) - their movie defines must be
  generated with the World Wonders'.
- Life: FI keeps all items for ever (see 3); if the coordinator wants Industrial workshops to retire into the core
  megacomplexes anyway, that needs an XR fold, which round 17 cannot do.
