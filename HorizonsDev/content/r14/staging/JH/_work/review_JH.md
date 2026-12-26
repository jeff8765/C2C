# Review of batch JH (the Tide) - r14-rev-t3, 2026-12-05

## Checks, before -> after
- Before: gen ok; names 0 clashes; validator `ERRORS: 0  WARNINGS: 0`; cost check 13 ok, 0 PRICE / WEAK, 1 CAPSTONE-LOW;
  `verify_r14t.py JH` `ERRORS 0  WARNINGS 0`.
- After: the same lines. CAPSTONE-LOW (Hydrographic Office, inclusive bar 14.2, value 7.8, ratio 0.55) is left to the
  decision-23 capstone pass.

## Against the plan
- 4 technologies = the 4 JH rows of `plan\techs_r14.tsv`, Types unchanged; homes at columns 67-124, none bGlobal.
  10 ordinary, 2 WW, capstone: all present.
- Decision 12: the Kelvin machine (1872-73) sits on a Renaissance tech (col 80) - the date is one era LATER than the
  tech, which the rule does not move; TOPEX/Poseidon 1992 on an Atomic tech (col 124). Both stay.
- Decision 17: the capstone Hydrographic Office (UK office 1795, French Depot 1720) on Hydrographic Survey
  (Renaissance, col 80): within one era - stays.

## Facts (pages in `_work\src`, read by me; plus pages I fetched)
- Confirmed: Brouscon 1546 almanacs; Kepler / Galileo 1616 (mocking the lunar theory) / Newton 1687; UKHO (1795,
  Quiberon chart 1800, sales 1821, Danish exchange 1819, tide tables 1833, 1,981 charts and 64,000 copies by 1855);
  tide-predicting machine (1872-73, Roberts, Lege, ten constituents, 1876 / 1879 machines a year in about four hours,
  use into the 1960s-70s, Science Museum); Behm patent 22 July 1913; first commercial set on a liner 1924; Meteor
  1925-27, 67,000 soundings, Mid-Atlantic Ridge into the Indian Ocean, Merz died 1926; 1953 flood (over 2,000 on land,
  1,836 Netherlands, 307 England); TOPEX/Poseidon (Kourou 10 Aug 1992, 1,330 km, 95 percent, 3.3 cm, science data
  stopped October 2005).
- One over-claim fixed: the 1819 Danish exchange was "the first such arrangement between hydrographic offices"; the
  source says it is thought to be the earliest formal arrangement of the British office with a foreign one. Reworded.
- Quotes (decision 20):
  - Tide Tables: Galileo's line on Kepler was wikiquote's copy of the Drake translation (1953), which I could not see
    in print (archive.org copies are lending-only). REPLACED by Newton, Principia Book III, Prop. XXIV, Theorem XIX,
    Motte's translation, checked in the 1848 American edition (archive.org bub_gb_KaAIAAAAIAAJ): "That the flux and
    reflux of the sea arise from the actions of the sun and moon." The pedia still tells of Galileo's mockery.
  - Hydrographic Survey (Psalm 107:23-24 KJV) and Echo Sounding (Job 38:16 KJV): primary, two verses only (decision 24's
    limit is about five) - kept.
  - Satellite Altimetry: Munk was quoted from Wikipedia ("of all time"); his statement to the U.S. Commission on Ocean
    Policy, 18 April 2002 (the PDF, fetched) reads "I consider this the most successful ocean experiment of all times."
    Corrected. Munk died in 2019 (decision 19 allows him).

## Changes (all through `gen_jh.py`)
1. The two quote fixes above and the 1819 wording.
2. Altimetry Data Centre: +1 gold -> -4 gold (it was a no-upkeep +3 research +10 percent research building behind a
   Laboratory, stronger than the live Atomic laboratories it sits among: Electron Microscope Suite -8 gold / +4
   research, Radiocarbon Laboratory -10 / +6). TOPEX/Poseidon unaffected (59.0 against 53.0).
3. Art: Tidal Institute, Harbour Datum Office and the Kelvin machine all showed a pen or a strip drawing a wave - the
   Institute is now a brick building with a tide-clock dial; the Satellite Altimetry tech icon repeated the TOPEX
   button (satellite with a beam over the ocean) - now a strip of sea surface in coloured hills with a measuring line;
   the Echo Sounding Survey Base repeated the tech icon's sea-floor trace - now a harbour building with a mast and
   launches.

## Engine sense and balance
- Coastal gate `bWater` and `HealUnitCombatTypes` HEALS_AS_NAVAL as the live Tide Gauge Station (printed);
  `PROPERTY_HZ_PREPAREDNESS` is a live property; `DomainProductionModifiers` SEA a live form. Neighbours printed: Tide
  Gauge Station (+1 research, +10 / +5 percent trade, naval heal 4), Chart House (+2 gold +1 research, education 2),
  Storm Surge Barrier (+2 health +1 happy +1 production at 1,685) - the JH buildings are in line.
- Chains: Tide Almanac Printer -> Tidal Institute, Harbour Tide Pole -> Harbour Datum Office (ObsoletesToBuilding +
  ReplacementBuildings at Hydrographic Survey). The Kelvin machine needs a Tidal Institute and its bonus names the
  Institute (never obsoletes); the capstone gates on Chart Depot and Harbour Datum Office (never obsolete); TOPEX needs
  the Altimetry Data Centre (never obsoletes). No lock-out.
- Kelvin Tide-Predicting Machine 19.5 against 14.2 (1.37 x), kept: it needs a coastal city of 8 with a Tidal Institute,
  and about a third of the model's value is the per-Institute research, which assumes ten coastal Institutes; for a
  3,480-hammer Renaissance science wonder the remaining +4 research / +10 percent / Scientist points are ordinary.
  Trimming it would leave it close to the plain median with a harder gate than most - not worth it.

## Open
- Capstone 0.55 of the inclusive bar: the decision-23 pass.
