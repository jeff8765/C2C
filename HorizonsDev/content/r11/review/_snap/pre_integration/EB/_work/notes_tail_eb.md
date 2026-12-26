## Decisions

- **Era placement.** Ancient had only two thread technologies of EB's ten threads (RE New Year Festivals, RN Fish
  Salting), so those two threads open the table; Stellar has only RL's Colony Dialects, so RY (the Street, with no
  Stellar technology) takes the live **TECH_COLONY_ARCOLOGY** (Stellar, new-grid column 170, not disabled) - a
  city built as one structure fits the thread of city planning. Every other story uses its own thread's
  technology of that era. Eras are read from `TECH_PLAN_R11.tsv` where the plan holds the row (8 stories) and from
  the draft otherwise (11) - if the architect moves a draft technology to another era, re-run `gen_eb.py` and
  `verify_eb.py`: the Type name (`E<nn>`) follows the era and the verifier refuses an era that loses or gains a
  story (then swap the story with a thread neighbour of the right era).
- **Rewards.** One costless choice per story (decision 11, PRIMER 4.12): 6 x gold (Ancient 40-60 up to Nanotech
  2,500-3,500; always at most half of round 8's era envelope, game-speed scaled), 4 x +1 health, 3 x +1 happy,
  5 x one free specialist (Scientist 3, Engineer 1, Artist 1), 2 x festival turns (5, 8). No culture (an `iWeight -1` trigger whose only choice is unavailable near the culture
  ceiling would re-fire every turn), no building requirement and no thread building named (no cross-batch Type:
  R11-F4 stays silent and EB installs or comes out on its own).
- **Sea stories** (Tunny, Obelisk ship, Mulberry, Herring) require a coast plot among the picked city's plots
  (round 8's ZD pattern); the others need nothing but `iMinPopulation`.
- **Future eras** (Nanotech to Stellar, six stories) are written in the game's present as vignettes, each naming
  the real proposal or present-day custom it builds on with its year, never claiming that it was built.
- **Pacer.** `PythonCanDo hzGrandeurStoryTurn` (batch LG, staged in `staging\LG\Python\Contrib\HzGrandeur.py`).
  `validate_r11.py` raised no objection to the hook name (no ERROR, no WARNING), so the accepted finding of the
  brief did not arise. `stories_EB.tsv` uses absolute ranks 2 / 3, which `gen_lg.py` (STORY_BATCHES EB base 2)
  accepts.

## Checks (last run)

- `python tools\names_r11.py --batch EB`: `batch EB: 0 clash(es)`.
- `python tools\validate_r11.py staging\EB`: `ERRORS: 0  WARNINGS: 11` - all eleven R11-K1 (a draft technology the
  plan does not hold yet).
- `python staging\EB\_work\verify_eb.py`: `VERIFY_EB: 0 problems` (20 triggers, 20 events, 60 text keys, 20 art
  rows; every era ranks 2 and 3; every thread 2).
- `gen_eb.py` self-check: 0 problems; popup bodies 78-93 words.
- Fact check: `_work\factcheck_EB.md` - every statement CONFIRMED on a page read today, except four marked VERIFY
  (Rumford's New Year's Day 1790; the North Sea herring closure, worded "late 1970s"; Blacic 1985; and nothing
  else claimed of Cockell beyond his book's title).

## Doubts / for the reviewer

- VERIFY items above; each has a fallback wording in the story's source line.
- Two stories touch subjects whose main facts are told in another text in one clause (Antarctic Midwinter in RE's
  tech text, Cockell in RA's): both are future vignettes, not retellings.
- Ottoman palace story: "the ruler himself" learning signs follows "several sultans preferred that sign language be
  used in their presence" and Osman II "perhaps the first sultan to learn to sign".
- The Romanov story is told soberly (no detail of the killing); the reward is the laboratory's help to other
  families (gold), not a celebration.

## Ideas for other batches

- WM / JB: the Canopus Decree as a project of calendar reform ("The Sixth Added Day"); the Afsluitdijk closure
  (1932) is free as a story or wonder subject (only named in RO's tech text).
- EC or a later story round: Agata Smeralda (first foundling of the Innocenti, 1445) if RD agrees to drop the
  clause from its tech text; the Pacific halibut treaty of 1923 (first treaty to manage a fishery).
- Wonder batches: the Cenotaph (Whitehall) is not a building of the pack; Salisbury Cathedral (live core?) - check
  the registry before use.

## Sources (summary; details per story in the table above and in `_work\factcheck_EB.md`)

Wikipedia (en) pages read 2026-11-28 through the page-fetch helper: Decree of Canopus; SN 185; Portus; Vatican
obelisk; Foundling Hospital; Foundling Museum; Salisbury Cathedral; Salisbury; Rumford's Soup; Benjamin Thompson
(en, de); Ottoman Sign Language; Faraday effect; Michael Faraday; The Cenotaph; Mulberry harbour; Execution of the
Romanov family; TXS 0506+056; Stanford torus; Charles Cockell; Midwinter Day; Antarctic English; O'Neill cylinder.
Primary texts on LacusCurtius: Strabo, Geography 7.6.2 (Loeb); Suetonius, Claudius 20; Pliny, Natural History
16.201-202 (Latin). Helper reports: `content\r11\research\factfetch\fetch_041_ac0900d01a.md`,
`fetch_046_a361cb187b.md`, `fetch_050_ab64a2149b.md`.

## Review (r11-rev-m2, 2026-11-28) - details in `_work\review_EB.md`

- On the FINAL plan: Regolith Glass and Spaceborn Childhood moved to Transhuman, Ancient DNA to Nanotech, Remembrance
  was dropped. The stories keep their eras on live technologies: TECH_LUNAR_MANUFACTURING, TECH_HZ_SPIN_GRAVITY,
  TECH_FORENSICS, TECH_HZ_HUMANITARIAN_LAW.
- REPLACED: the obelisk ship of Portus (told in WN's Breakwater text) by Sostratus' name under the plaster
  (`..._E02_NAME_UNDER_THE_PLASTER`); the North Sea herring closure (told in RN's Fisheries Quota Board text) by the
  Halibut Treaty of 1923 (`..._E06_HALIBUT_TREATY`); the Every Breath vignette (it retold RA's own Life-Support Rights
  and audit-office texts) by a scene of meals paid forward after the caffe sospeso (`..._E09_MEAL_PAID_FORWARD`).
- VERIFY items resolved: Rumford 1 January 1790 (Popular Science Monthly 1908 / 1884; soldiers and the soup of that
  day taken out - the soup dates from about 1795-1800); Blacic 1985 (Wikipedia Lunar resources, Lunar habitation).
- Unplaced spare rows of the draft and dropped rows after `TECH_PLAN_R11.final` no longer count (gen + verify).
