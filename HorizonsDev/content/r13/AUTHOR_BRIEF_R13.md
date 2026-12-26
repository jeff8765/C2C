# Round 13 "Deep Time" - brief for the content authors (batches FD and YA)

HZ = `<mod>\HorizonsDev`. You write STAGED files (`HZ\staging\<your batch>\`) and working papers only: nothing
under `Assets`, no game, no install, no shared tool.

## Read first

1. `HZ\content\r13\AGENT_RULES_R13.md` (binding), `HZ\content\ROUND13_GUIDE.md`, `HZ\content\r13\DECISIONS_R13.md`
   (all of it; 5 = cut-off column 34, 10 = the states and their keys, 11 = gates, 15 = how stories and gates are
   wired, 16 = what your batch holds), `HZ\content\r13\EPOCHS_R13.md` (the states and their real models; note
   decision 6's correction: the green subtropics belong to the late thaw, not to the glacial maximum).
2. `HZ\content\r13\research\CENSUS_R13.md` sections B (what exists; the name table B4 - "taken" names are not
   yours), C (how crowded the early columns are) and D (megafauna).
3. Your models: round 12's story batch `HZ\staging\KE\` (generator `_work\gen_ke.py`, table, fact check, art
   table) and wonder batch `HZ\staging\KB\` (marker-gated wonders), with their reviews in `HZ\content\r12\review\`.
   The pipeline and its traps: `HZ\content\r11\PRIMER_R11.md` (events, costs, text keys, art request tables -
   read the parts you touch).

## What your batch delivers

- `_work\<table>_<B>.tsv` tables, `_work\gen_<b>.py` (writes ALL XML and text from the tables; staged XML is never
  hand-edited; `--check` = every Type named exists in the live game, in the decisions or in your batch, every
  text key is unique against the live game, ASCII only), the generated files in the pack's module layout (copy
  KE / KB exactly), `stories_<B>.tsv` and `_work\markers_for_DT.tsv` (decision 15), `_work\art_<B>.tsv` (picture
  requests in round 11's format: buttons 64x64, wonder splashes 720x480, event pictures 256x256; one clear
  subject, a one-line brief a painter can follow, no portraits of real persons, no text in pictures),
  `_work\notes_<B>.md` (what you built, Deviations, UNVERIFIED) and `_work\factcheck_<B>.md` (every name, date,
  figure and quotation against a source you fetched yourself - curl; no helper agents).
- Validator: `python HZ\tools\validate_r12.py HZ\staging\<B>` until `HZ\tools\validate_r13.py` exists (the tools
  agent is writing it) - then that one. List every complaint you could not clear and why.

## House rules of this round

- The climate is the subject: every story is about people meeting a changing world - a real find, a real place,
  a real year - and says in its text what the science is (and where scholars disagree, that they do: the Black
  Sea deluge, the overkill debate, the Stradivari wood). Museum-label voice; 60-120 words of pedia per item;
  event texts in KE's length.
- Each story offers two or three choices that are real trade-offs; rewards small and local (KE's range); nothing
  is destroyed. Stories must not name a plot or pick a plot (no `bPickPlot`, no terrain or feature lists).
- A story must make sense on a generated map: say "the northern ice", "the shelf plain", "the great lake", never
  "Doggerland lies west of your capital". Real names belong to the telling ("as at Doggerland ...").
- Buildables: World and National Wonders with real names; the gate marker in `PrereqInCityBuildings`; no
  duplicates of live content (run KB's duplicate search against the live game for every name).
- ASCII only, no percent sign, no raw markup characters. No living persons, no brands.
- Write files as you go. End with a report of at most ten lines and END YOUR TURN; no messages to anyone.
