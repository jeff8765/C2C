# Round 16 "Sunward" - brief for the tools agent (`r16-census`, second task)

You know the registry and the live swarm from your census. Now you are the round's tools agent. `HZ`, `R16` as
in `R16\AGENT_RULES_R16.md`. You never start the game and you install nothing; rule 1 stands, with ONE
exception for you: you may add round 16 to the shared tools under `HZ\tools` in step D (each changed file
first copied to `<name>.bak_r16`), and you may run them only against a SANDBOX copy, never against the live
game.

## Read first

`R16\DECISIONS_R16.md` (all; decisions 9 and 10), `R16\CONTENT_PLAN_R16.md` (all once; sections E, J, L, M),
`R16\BATCHES_R16.tsv`, `R16\plan\items_r16.tsv`, `constants_r16.tsv`; round 15's tools papers as the model:
`HZ\content\r15\R15_TOOLS.md` (sections A-D), `STAGE_B_PREP.md`, `INSTALL_R15.md`; memory notes
`c2c-merge-entry-losses.md`, `long-voyages-round.md`, `bash-tool-backslash-and-path-traps.md`.

## Work, in this order (write `R16\R16_TOOLS.md` as you go)

A. **Author tools** (first - authors are waiting): under `R16\tools`, copies of the names tool and the
   validator that know round 16's batches (SW SU ST MF DY SF SP), its prefix `_HZ_SW_` and its staging root
   `R16\staging`; the commands in `R16_TOOLS.md` under the heading "## A. Author tools ready" (write the
   heading only when they are proven on a dummy batch).
B. **Batch ST**: the 33 marker and effect buildings and their texts from ONE generator (`R16\staging\ST\_work\
   gen_st.py`, model: round 15's batch LK), Types and numbers from the plan; validator `ERRORS: 0`; art table
   for the 6 shared buttons.
C. **The two sparse cost entries of batch DY, proven in the source**: which loader path a sparse
   `TechInfo` entry and a sparse `BuildingInfo` entry take in `rebuilt18`
   (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`), exactly which tags each loses or resets unless
   restated (compare `HZ\tools\rehome_model.py`), how the weave tools treat a core technology that a module
   entry overrides (`TECH_KARDASHEV_ASCENSION` is not a pack technology), what removal leaves. Write the
   finding as section C with the exact XML the author `r16-xml` must write, and tell nobody - it reads your
   paper. If the sparse way is unsafe, say what is safe instead.
D. **Stage B preparation** (after A-C; nothing live changes): `integrate.py` / `assemble.py` /
   `test_stage.py` / the registry (`hz_r16.py`) learn the round as ONE install unit `--r16-unit` with its own
   remove command; the fenced blocks of `R16\staging\SW\_work\blocks_SW.md` when the Python author has written
   them; the art promote path for `R16\staging\MF\Assets\art` and for batch SP's pictures; a sandbox proof
   plan. Write what is done and what waits for which batch as section D. Do NOT run the real assembly into
   `HZ\final` before the coordinator says "Stage B".

## Hand back

End your turn after A + B + C with a report of at most ten lines (the commands' heading is in place, ST's
validator line, the finding of C in two sentences), and again after D when you are woken for it. No messages.
