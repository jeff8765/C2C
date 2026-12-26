# Review of batch JI (the Instrument) - r14-rev-t3, 2026-12-05

## Checks, before -> after
- Before: gen ok; names `--batch JI` 0 clashes; validator `ERRORS: 0  WARNINGS: 0`; cost check 13 ok, 0 PRICE / WEAK;
  `verify_r14t.py JI` `ERRORS 0  WARNINGS 0`.
- After: the same lines. `cost_r14.py` now also prints `CAPSTONE-LOW` for the Instrument Makers' Quarter (inclusive bar
  12.9, value 7.5, ratio 0.58): by DECISIONS_R14 23 this is left to the one capstone pass at the end (FIXLIST), NOT
  changed here.

## Against the plan
- 5 technologies = the 5 JI rows of `plan\techs_r14.tsv` (Types unchanged; the batch carries texts only). All homes
  are planned techs at columns 61-129 (>= 40), none bGlobal. 10 ordinary, 2 WW, capstone: all present.
- Wonder dates (decision 12): Regiomontanus 1471 on a Medieval tech, Dollond 1750-58 on a Renaissance tech - stay.
- Capstone date (decision 17): a generic London quarter of about 1770 on Dividing Engine (Renaissance) - stays.

## Facts (sources in `_work\src`, read by me)
- Confirmed against the saved pages: Regiomontanus (Vitez, astrolabe for Matthias Corvinus, Nuremberg 1471, Walther,
  first scientific press, Peuerbach 1472, comet of 1472, called to Rome by Sixtus IV, died 1476); dividing engine
  (Hindley about 1739, de Chaulnes 1765-68, tangent screw, Board of Longitude no-patent condition, Description 1777,
  Troughton's first copy); Ramsden (married Sarah Dollond 1765, patent share as dowry, 199 Piccadilly 1773, sextant
  rights bought 1777, Berge); Dollond (silk-weaver, Peter's business 1750, John joined 1752, 1757, Copley 1758,
  optician to the king 1761, triple lens 1763, court case, Cook 1769 / Nelson); spectacles (Pisa or Florence about
  1290, Giordano da Pisa 23 Feb 1306); Joseph Black's analytical balance; Tsvet (Warsaw, 1900-1905); paper
  chromatography 1943; STM 1981 / Nobel 1986; AFM 1986, commercial 1989.
- Quotes: Kelvin 1883 (wikiquote, cited lecture and page), Nobel citations 1922 and 1952 (primary), Feynman 1959
  (transcript) - genuine.

## Changes (all through `gen_ji.py`)
1. Decision 19 (no living persons): SPM technology pedia named Gerd Binnig (b. 1947) and Christoph Gerber (living).
   Rewritten: "Heinrich Rohrer and a younger colleague at a research laboratory near Zurich", "The two inventors shared
   the Nobel Prize", "a team that included Calvin Quate" (Rohrer d. 2013, Quate d. 2019). Notes section 2's line on
   Binnig is superseded.
2. Instrument Workshops quote: the old one was a second-hand mid-sentence fragment (decision 20: second-hand quotes are
   verified against a primary printing or replaced). Replaced by a line of the same prologue checked in W. W. Skeat's
   edition (Complete Works vol. III, 1894, Project Gutenberg 45027, fetched by me): "...and yit by diverse rewles,
   right as diverse pathes leden diverse folk the righte wey to Rome." - Geoffrey Chaucer, A Treatise on the
   Astrolabe, 1391. Source column updated.
3. Regiomontanus's Workshop: its `GlobalBuildingExtraCommerces` named only the Astrolabist's Workshop, which is
   replaced by the Precision Instrument Works at the very next thread tech (col 80) - the wonder's signature effect
   died 19 columns after it was built. It now names both (a city holds one or the other, so the real value is one
   entry). The model counts both (25.4 = 1.66 x), so research +6 -> +5 and research modifier 10 -> 5 percent: model
   23.7 against 15.3 (1.55 x; real value about 17.7). Summary / strategy texts follow.
4. Art: the Mass Spectrometry Laboratory button repeated the technology icon's silhouette (curved tube between magnet
   poles); new brief: instrument cabinet, vacuum pump, paper chart of spiky peaks.

## Engine sense and balance
- XML read against live neighbours: Mathematical Instrument Maker / Optical Instrument Maker (same shapes: PrereqBonuses
  Brass/Bronze Wares, Bonus Glassware, Engineer slot, DomainFreeExperiences), Radiocarbon Laboratory and Electron
  Microscope Suite (power + Laboratory gates, negative gold, TechCommerceChanges at a later tech). Ordinary buildings
  are in line (Mass Spectrometry Laboratory -6 gold vs Radiocarbon's -10 at an earlier tech: acceptable, a little
  generous; Probe Microscopy Suite +2 research and +5 percent over the Electron Microscope Suite, which has a Doctor and
  disease instead).
- Chains: Astrolabist's Workshop and Compass Maker's Shop obsolete at Dividing Engine into the Precision Instrument
  Works (ObsoletesToBuilding + ReplacementBuildings); Regiomontanus lists both in `PrereqOrBuildings`; the capstone
  gates on Sundial Maker and Precision Instrument Works, neither obsoletes. Dollond needs the Optician's Shop (never
  obsoletes).
- Dollond 18.4 against 14.2 (1.30 x): fine.

## Open
- Capstone (Instrument Makers' Quarter) is 0.58 of the inclusive bar: the decision-23 capstone pass.
