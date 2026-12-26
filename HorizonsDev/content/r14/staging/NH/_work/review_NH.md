# Review of batch NH "the Air Harvest" (reviewer r14-rev-t1, 2026-12-06)

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_nh.py` own checks | 0 failures | 0 failures |
| `names_r14.py --batch NH` | 0 clashes | 0 clashes |
| `validate_r14.py` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r14.py check` | 0 PRICE / WEAK; capstone counting-copies ratio 0.70 | same - capstone left for the decision-23 pass |

## 2. Against the plan

13 plan rows present; Pruteen Plant -> Billingham Protein Plant (brand rule; decision 22 accepts the rename) and
MELiSSA Pilot Plant re-homed to the live `TECH_ECOLOGICAL_ENGINEERING` (2009 = Information; enabled, not bGlobal) -
both decision 12 / 22 cases. Technology rows 124 / 170 / 171 / 179 are the plan's; texts only. `wonders_taken_by_
threads.tsv` still says "Pruteen Plant" (author's note; for the coordinator, cosmetic).
Food: decision 22 confirms the author's reading (flat food on Earth buildings, wonders at most +4, nothing in space).

## 3. Facts and quotes (pages fetched by the reviewer)

Confirmed: Malthus 1798 ch. 1 verbatim (Gutenberg 4239, full stops as printed); Nevin et al. mBio 2010 abstract (over 85
percent of electrons; last sentence verbatim); Hann et al. Nature Food 2022 abstract (nine crop plants, about fourfold,
last sentence verbatim); ESA release of 5 June 2009 (inaugurated "yesterday", 40 rats = one person's oxygen, the
MELiSSA definition sentence); W "MELiSSA" (1989, consortium of 30 in 2023, UAB pilot plant 2009); W "Single-cell
protein" (quarter million tons mid-1960s, 900,000 t Soviet 1970, Wilson 1966, Lavera March 1963, Grangemouth, eight
plants 1989, Champagnat UNESCO prize 1976); W "Mycoprotein" (Rank, 3000 fungi, 1968, 1985); W "Billingham Manufacturing
Plant" (first low-pressure methanol 1966, Belasis Avenue, prices, Marlow near the Thames); W "ATCC" (1925, 150+
countries); W "Cupriavidus necator" (Hydrogenomonas eutrophus, "well nourished and robust").

Changed:
- ESA epigraph: the quote had dropped "(faeces and urine)" from the middle of the sentence without a mark - restored.
- Decision 19 (no living person named): "a paper by Kelly Nevin and colleagues" -> "a paper in the journal mBio"; quote
  attributions "Nevin and colleagues" / "Hann and colleagues" -> "mBio, 2010" / "Nature Food, 2022".
- "Hydrogenomonas eutropha" -> "eutrophus" (the original name as the source gives it).
- MELiSSA pedia "The second pilot plant" (no source for "second") -> "Its pilot plant".
- Mycoprotein pedia "found in the soil at Marlow" -> "found near the Thames at Marlow" (sources differ on soil /
  compost heap).
- Malthus source line now cites the 1798 text checked by the reviewer instead of Wikiquote.

## 4. Text rules

ASCII, no percent sign, no ':' in Descriptions. Companies named only as history (ICI, Rank Hovis McDougall, BP's
Lavera refinery as a place); the brand Pruteen appears only in the pedia as history. Sober extrapolations marked as
such (Flue Gas Feed Plant, Acetate Plant, Dark Farm).

## 5. Engine sense and balance

- `PrereqBonuses` is the OR list in C2C (`CvBuildingInfo.cpp` 2193 reads it into `m_aePrereqOrBonuses`): Oil OR
  Natural Gas, as intended.
- Food beside live neighbours: Atomic +2/+3 food at 1685 (Farm Crop Algae +4 food at 1845); Transhuman +5..+8 at 7505
  (River Restoration Authority +8 food at 8755); Stellar Dark Farm +10 food +2 health at 9805 (Orbital Produce Market
  +10 food +2 health at 8105). Not stronger.
- Chains: SCP Plant -> Gas-Fermentation Plant and Hydrogen Bacteria Farm -> Dark Farm (`ReplacementBuildings`); the
  Billingham gate lists both members of its chain in `PrereqOrBuildings`. Capstone gate buildings (Mycoprotein Works,
  Culture Collection) are never replaced; `bForceNoPrereqScaling` 1.
- Wonders 54.6 / 53.0 (1.03 x) and 49.2 / 44.1 (1.12 x).

## 6. Art

Four silhouette repeats fixed: the Single-Cell Protein tech icon (now a microscope view; was a fermenter tower like the
plant and Billingham), the Single-Cell Protein Plant icon (now a squat horizontal tank), the Gas Fermentation tech icon
(now a splitting water droplet; was green-broth tanks like the plant), the Electro-Agriculture tech icon (a tomato plant
with panel and flask; was lettuce in the dark like the Dark Farm).

## Open

- Capstone strength (decision 23 pass). The Pruteen line of `plan\wonders_taken_by_threads.tsv` (cosmetic).
