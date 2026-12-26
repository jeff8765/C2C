# Review of batch EB (stories, ranks 2 and 3) - reviewer r11-rev-m2, 2026-11-28

Shared scan for all sixty stories: `content\r11\review\stories_scan_r11.py`.

## Before / after

- Before (plan partial): validator `ERRORS: 0 WARNINGS: 11` (R11-K1), `VERIFY_EB: 0 problems`, 0 clashes.
- After (FINAL plan): validator `ERRORS: 0 WARNINGS: 0`, `VERIFY_EB: 0 problems`, `batch EB: 0 clash(es)`, gen
  `SELF-CHECK: 0 problems`; `STORIES SCAN: 0 problems`; `gen_lg.py`: 60 stories, `PROBLEMS: 0`.
- On the final plan the unchanged generator gave an ERROR (`unknown tech TECH_HZ_REMEMBRANCE` - dropped) and the
  era counts broke (E07 1, E08 0-3, E09 4).

## Changed (all through `gen_eb.py`; one fix in `verify_eb.py`)

1. **Era layout on the final plan** (Types unchanged, each story keeps its original era):
   - "Glass made without water": Regolith Glass -> Transhuman; now live TECH_LUNAR_MANUFACTURING (Nanotech, col 141).
   - "A class born aboard": Spaceborn Childhood -> Transhuman; now live TECH_HZ_SPIN_GRAVITY (Nanotech, col 144).
   - "Names for the bones": Ancient DNA -> Nanotech; the Tomb has no Information technology; now live TECH_FORENSICS
     (col 121; the identification was "forensic and DNA analysis").
   - "An empty tomb of wood and plaster": Remembrance DROPPED; the Tomb has no Industrial technology; now live
     TECH_HZ_HUMANITARIAN_LAW (col 86).
   - `LIVE_TECHS` lists the four; `read_techs()` (gen) and `techs()` (verify) no longer count an unplaced SPARE row
     or, after `TECH_PLAN_R11.final`, any draft-only row (the verifier had demanded the unplaced spare Artificial
     Wombs for the Cradle).
2. **REPLACED "The ship under the lighthouse"** (obelisk ship of Portus): WN's Breakwater text already tells that the
   lighthouse of Portus stood on the obelisk ship of Caligula. New: `..._E02_NAME_UNDER_THE_PLASTER` on the same
   TECH_HZ_ARTIFICIAL_HARBORS: Sostratus of Cnidus hiding his name under the plaster bearing Ptolemy's (Lucian, How
   to Write History; dedication to the Saviour Gods after Strabo; Wikipedia Lighthouse of Alexandria). The NV
   promotion names Sostratus only as architect; the anecdote is told nowhere. Gold 80-120, coast as before.
3. **REPLACED "The herring come back"**: RN's own Fisheries Quota Board text tells the 1977 North Sea closure and
   recovery. New: `..._E06_HALIBUT_TREATY` on the same TECH_HZ_FISHERIES_MANAGEMENT: the Halibut Treaty, March 1923
   (winter closed season, a study commission of four, the first treaty Canada signed without Britain; Wikipedia
   Halibut Treaty; the exact day is left out). The author's own notes had kept it as an idea.
4. **REPLACED "Every breath accounted"** (vignette): it retold RA's Life-Support Rights and Life Support Audit Office
   texts point by point (independent operator, open metering, no cut-off as punishment, Cockell). New:
   `..._E09_MEAL_PAID_FORWARD` on the same TECH_HZ_LIFE_SUPPORT_RIGHTS: residents pay forward canteen meals, after the
   caffe sospeso of Naples (Wikipedia Suspended coffee). +1 health as before.
5. **Rumford VERIFY resolved**: Popular Science Monthly 73 (1908, Wikisource) "On New Year's Day, 1790, 2,600 beggars
   ... Thompson made the first arrest with his own hands; all were treated gently", spinning and knitting, paid
   work; PSM 25 (1884) gives the same date. Taken out: the soldiers and the soup served that day (Wikipedia dates the
   soup to about 1795-1800); the soup is now "made later", "came to feed the poor across Germany".
6. **Blacic VERIFY resolved**: Wikipedia Lunar resources cites Blacic, James D. (1985) with the exact title; Lunar
   habitation: lunar glass "a promising material for making rigid structures, if coated with metal to keep moisture
   out". Taken out: "the geophysicist", "its beams bend before they break"; the beam is now sheathed in metal.
7. Smaller: Foundling tokens without "at night" / "seal" / "Thousands" (not on the pages); Old Sarum "slowly
   emptied" (Wikipedia: the new city gradually razed the old); Cenotaph art brief without flags.

## Checked and kept

- Salisbury: the text names nobody as laying the stones (Wikipedia: William Longespee and Ela of Salisbury).
- Romanov second grave: "a son and a daughter" (Alexei and Anastasia or Maria). Canopus, Strabo's tunny, SN 185,
  Ottoman signers, Faraday 13 September 1845, Cenotaph, Mulberry, IceCube / TXS 0506+056, Stanford torus, O'Neill
  Island Three: as in `factcheck_EB.md`.
- Accepted overlaps (vignette scenes, one basis sentence): Midwinter Day (RE's Station Festivals text names the custom),
  the 2019 Antarctic accent study (RL's Colony Dialects and IE's Habitat Creoles texts), Island Three (IB's Habitat
  Clusters civic describes the design; the story is the view from inside).

## Open

- New art ids `hz_eb_name_under_the_plaster`, `hz_eb_halibut_treaty`, `hz_eb_meal_paid_forward` (old ids gone; none
  had been painted).
