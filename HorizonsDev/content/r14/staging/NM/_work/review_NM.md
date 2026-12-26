# Review of batch NM (the Mend) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_nm.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before (author's last run, notes): `ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, 1 CAPSTONE-LOW.
- After: `ERRORS: 0  WARNINGS: 0`; names 0 clashes; 0 PRICE / WEAK; CAPSTONE-LOW (inclusive 0.61) for the capstone pass.

## 2. Against the plan
- Techs = the 3 plan rows (Monument Protection 124, Digital Heritage 133, Off-World Heritage 178; none `bGlobal`, all
  >= 40). 13 plan buildings with plan names and techs; generator coverage check silent.
- Skansen (1891) on an Atomic tech: one era early - decision 12 keeps it. Warsaw (1945-53) in its era.
- Capstone "Monuments Commission": named for a KIND of institution - stays on Digital Heritage with its gate (decision 26).

## 3. Facts (the author's saved page copies, re-read; Lascaux 19,000 years / 200 m / 2012 / 400 m confirmed in the copy)
- Spot-checked in the copies: Skansen 11 October 1891, about 150 houses, 30 ha; Warsaw 1945-47 / 1947-51 / 22 July 1953,
  Bellotto 1770-80 returned 1921, World Heritage 1980; Merimee 1833 / tour 31 July 1834; commission 29 September 1837,
  list 1840 (1,082); royal commissions 1908, merger 1 April 1999; Vasa 1628 / 1961 / 333 years; convention 2 November
  2001; HABS 1933; National Buildings Record 1940; art police 3 May 1969, 2009 figures; Digital Michelangelo 1998-99;
  Artemis Accords 13 October 2020. Nothing needed rewriting.
- No living person named (the 1969 astronauts are not named; Hazelius, Merimee, Guizot, Ruskin, Morris, Webb,
  Meydenbauer, Bellotto are dead).

## 4. Quotes
- Monument Protection: Ruskin, Seven Lamps (1849), "The Lamp of Memory" - verbatim in Gutenberg 35898 line 6458-6460. OK.
- Digital Heritage: Jefferson to Ebenezer Hazard, 18 February 1791 - was second-hand (Wikiquote). VERIFIED by the
  reviewer in a primary printing: The Writings of Thomas Jefferson, Library Edition (Lipscomb and Bergh), vol. 8, 1903,
  p. 127 (archive.org `writingsofthomas0008andr`): "...let us save what remains; not by vaults and locks which fence
  them from the public eye and use in consigning them to the waste of time, but by such a multiplication of copies, as
  shall place them beyond the reach of accident." The game's elision is faithful. quote_source updated.
- Off-World Heritage: the Apollo 11 plaque inscription - a primary document; wording as transcribed by Wikipedia's
  Lunar plaque article (NASA's image article of the plaque, 2020, carries its last sentence as title; NASA pages
  fetched do not print the full text). Kept; quote_source says so.

## 5. Engine sense, balance
- Underwater Heritage Station `bWater` alone: the live pattern (445 of 524 live `bWater` buildings have no
  `iMinAreaSize`, the core Harbor among them); tag position after `PrereqTech` as the live Oceanographic Museum (TQ).
  Kept.
- Landing Site Reserve (space, CISLUNAR + SOLAR_SYSTEM): ratings 1/1/1/1, hurry 10000, conquest 66, no food, no
  tourism; flat commerce 50 (cap 90), happiness 2 (cap 5), one percent modifier of 3 (cap 3) - ROUND9_GUIDE 5. OK.
- Chains Monuments Office -> Heritage Agency, Building Archive -> Heritage Data Centre: ReplacementBuildings only (no
  free hand-over, decision 26); Warsaw's gate names Archive or Data Centre; the capstone gate names never-replaced
  buildings. Wonders 1.09 / 1.18 x the Atomic median. No food (decision 22: nothing here whose point was food).
- Capstone strength not touched (decisions 23 / 25).

## 6. Art (FIXED)
- Skansen's icon (a turf-roofed farmhouse on a hill) had the Open-Air Museum's silhouette: now a tall red wooden bell
  tower among birches above the water.
- The capstone icon (an open register on a table) repeated the Monuments Office's ledger: now a plaster cathedral
  model under a glass case.
- Warsaw's icon dropped the mermaid statue (the city's coat-of-arms figure) for a plain bronze fountain.

## Open
- Capstone counting-copies ratio about 0.41 - the capstone pass.
- Apollo plaque wording rests on a transcription (no NASA text page found); low risk.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_nm.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, no own verifier in `_work`.

- Ratio: 4210 + 2 x 1685 + 2 x 2105 = 11790, bar 61.7: ratio 0.41 -> 1.07 (value 25.4 -> 66.2).
- Changed: Monuments Office / Heritage Agency / Open-Air Museum / Antiquities Guard Post +1 -> +3 culture, Heritage Data Centre +1 -> +3 research. The help summary named a Building Archive the effect list never had; the summary now names only what the XML gives.
