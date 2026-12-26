# Review of batch NL "the Second Life of Things" (reviewer r14-rev-t1, 2026-12-05)

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_nl.py` | 13 buildings, 51 text entries, 19 art rows | same |
| `names_r14.py --batch NL` | 0 clashes | 0 clashes |
| `validate_r14.py` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 (one R11-WORDS 161 on the way, trimmed) |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_nl.py` | 0 problems | 0 problems |

## 2. Against the plan

- All 13 rows of `plan\thread_buildings_r14.tsv` (NL) present. Repair Cafe -> Community Repair Clinic (living foundation's
  name) and Freshkills Park re-homed to `TECH_INDUSTRIAL_ECOLOGY` (decision 12, named there) - both accepted by decision 16.
- Technologies: the three NL rows of `plan\techs_r14.tsv` (Urban Mining 126, Material Passports 171, Landfill Mining 172)
  are the generator's set (it refuses to run otherwise); no tech XML written, texts only.
- Homes: planned techs at 126 / 171 / 172; Industrial Ecology live 131, enabled, not bGlobal (validator R14-HOME / R11-GLOBAL).
- No food effect in the plan's NL rows, so nothing was converted.

## 3. Facts (pages fetched by the reviewer, 2026-12-05)

- Quotes all verbatim: Lavoisier in Kerr's English (Gutenberg 30775, "in all the operations of art and nature, nothing is
  created; an equal quantity of matter exists both before and after the experiment"); Directive 2008/98/EC Art. 4(1)
  (EUR-Lex CELEX 32008L0098); Dickens, Our Mutual Friend I.2 (Gutenberg 883, "he grew rich as a Dust Contractor, and lived
  in a hollow in a hilly country entirely composed of Dust").
- W "Urban mining" (Nanjyo, Tohoku, 1980s; 1997 gold 20 percent of 2700 t; NIMS 2010 6,800 t), W "Electronic waste
  recycling" (Switzerland 1991, refrigerators), W "Freshkills Park" / "Fresh Kills Landfill" (1948, largest by 1955, 29,000
  short tons 1986, four mounds 90-225 ft, 150 million short tons, 22 March 2001, construction October 2008, 2035-2037,
  almost three times Central Park, grasshopper sparrows 2015), W "Repair Cafe" (18 October 2009 Amsterdam-West; >1,000 March
  2016; >3818 October 2025), W "Remanufacturing" (Lund 1984 wording; 15 percent 2009-2011; 2 percent 2020; warranty;
  locomotives), W "Kalundborg Eco-industrial Park" (1972 gas to Gyproc; 1997 30,000 t coal, 200,000 t fly ash and clinker),
  W "Biomining" (Temple and Colmer 1951; 1960s; Canada uranium 1970s; mine waste largest; e-waste most studied),
  W "Landfill mining" (Hiriya 1953; aluminium vs bauxite; US 30 years), W "Material passport" (2012 thesis, Utrecht student
  theses; Regulation 2024/1781), W "Materials recovery facility" (over 300 in the US), W "Deconstruction (building)" (548
  million tons 2015, 90 percent demolition, Buffalo 2006), bamb2020.eu (15 partners, 7 countries).
- Tokyo medals: paralympic.org news (2 April 2017; more than 2,400 shops and 350 local government offices in every
  prefecture; eight tons raw metal -> two tons pure; 5,000 medals); W "2020 Summer Olympics" (February 2017 announcement;
  bronze complete November 2018, the rest by March 2019; designs 24 July 2019); tokyoupdates page via web.archive.org
  (over 6 million phones, 78,985 tonnes, Rio about 30 percent, "a great opportunity for children to learn about the
  existence and value of urban mines").

Changed:
- Tokyo pedia: "thousands of telephone shops and in local government offices" -> "more than 2,400 telephone shops and 350
  local government offices in every prefecture" (the source's figures); "the organisers hoped children had learned" ->
  "the organisers called it a chance for children to learn" (the source's sense).
- Freshkills pedia: "a master plan of 2006" -> "a draft master plan of 2006" (released March 2006 as the Draft Master Plan).

## 4. Text rules

ASCII, no percent sign, no ':' in Descriptions, museum tone (Agbogbloshie, the 11 September rubble); no living private
person named (the medal designer and the Repair Cafe founder are left out; Nanjyo is named as the academic who coined
the term); no brand as an item name (NTT Docomo not named; "Repair Cafe" renamed).

## 5. Engine sense and balance

- Neighbours printed (live Earth REG at iCost 1500-1900 and 6500-9000): Atomic NL buildings (+3 prod +2 gold, +2 prod +4
  gold, +2 prod +5 percent) sit beside Rare Earth Separation Plant (+3/+2g/+3r), Satellite Reference Station (+3g, +10
  percent prod); Transhuman ones (+12 prod +8 gold, +6 prod +10 percent, +15 gold +10 research -10 percent maintenance,
  +10 prod +10 gold +2 health) beside Claytronic Tower (+10 prod +10 commerce), Nano Reclamation Yard (+10 prod +2 health),
  Photonic Uplink Array (+10 gold +15 research). Not stronger than the neighbours.
- Chains: Scrap Sorting Hall -> Materials Recovery Works and Demolition Audit Office -> Material Passport Registry by
  `ReplacementBuildings`; successors list the predecessor in `PrereqOrBuildings` (MRW also the live Recycling Center /
  Junkyard). Live gates (Landfill, Bacterium Landfill, Recycling Center, Junkyard, E-Waste Recycling Depot, Factory):
  re-checked in `Assets` - no `ReplacementBuildings` names them, none has an `ObsoleteTech`.
- Capstone: `PrereqAmountBuildings` 2 Electronics Dismantling Works + 2 Remanufacturing Plants (never replaced),
  `bForceNoPrereqScaling` 1, `iMaxPlayerInstances` 1, `bNeverCapture` 1, no `ObsoleteTech`; value 128.9 vs rule 128.8.
- Wonders: Tokyo 57.1 / 53.0 (1.08 x), Freshkills 71.2 / 52.5 (1.36 x); both inside the rule. Empire-wide effect only
  `GlobalBuildingExtraCommerces` on own buildings (precedent RK's Solar Furnace of Odeillo, named in the notes).
- No food, no population gifts; all Earth (no space rules apply).

## 6. Art

19 rows, every brief says shape, material, setting. Changed: the Tokyo medal icon and splash now ask for plain medals
"without any emblem or rings" (protected Olympic emblem); the Landfill Mine icon (an excavator in an open pit over a
conveyor) so it no longer shares the "terraced heap" silhouette with the Bioleaching Heap.

## Open

Nothing for the coordinator.

## Later (decisions 19, 22, 23, 25 read after the first pass)

- Decision 19 (no living person named): Urban Mining pedia "Professor Hideo Nanjyo" -> "a professor of the Research
  Institute of Mineral Dressing and Metallurgy at Tohoku University" (his status could not be confirmed). Re-run:
  ERRORS 0 WARNINGS 0, verify 0.
- Decision 22: the NL plan had no food effect; nothing to restore.
- Capstone: counting-copies ratio 0.70 (decision 25 bar) - left for the one capstone pass (decision 23).
