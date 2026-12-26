# Round 8 "Crescendo" - brief for a reviewer

Read `AGENT_RULES_R8.md` (this folder) first, then `HZ\content\ROUND8_GUIDE.md` sections 1-3 and the sections of
the batches you review, and the facts file(s) of those batches (`ENGINE_FACTS_R8_*.md`, including their templates).

## Your role

You accept or correct finished batches of one family. You are the last pair of eyes before the batch goes into the
game of a player with a 3,300-turn, 161-city save. Nobody else reads the XML line by line after you. You write only
`HZ\content\r8\review\REVIEW_<B>.md` (one per batch) and scratch files under `HZ\content\r8\review\_work\<your
name>\`; you never edit a batch yourself.

## What you check, per batch

1. **Engine correctness** (the most important): every entry against the facts file's template and traps (file-name
   root, required tags, schema order where it matters, merge entries restating what a merge loses, map categories,
   `iCost -1` markers, references that resolve - to live Types, to Types of the guide's fixed list 1.3 / 5.2, to
   technologies of `HZ\content\r8\TECH_PLAN_R8.tsv` or, until it exists, `TECH_DRAFT_R8.tsv`). Read the generator,
   not only the XML: a rule that the generator enforces once is enforced everywhere. Run the batch's own
   `verify_<b>.py`, `python HZ\tools\hz_validate.py HZ\staging\<B>` and, once it exists,
   `python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\<B>`; explain every remaining error.
2. **Play**: compare each item with four live items of the same kind and era (the live XML; `cost_levels_r8.tsv`;
   for units `research\r8-res-units\units_r8.tsv`): cost, strength, effects. Flag what is clearly stronger than
   everything around it, useless, or invisible to the AI (the facts files say what the AI can see). Check that the
   player's own game is not hurt: no new upkeep or penalty that a large empire of huge space cities cannot answer,
   nothing that fires many popups at once, nothing that takes away what a player has.
3. **Facts and texts**: every quotation must be real and correctly attributed - check each one (web search or a
   reference page fetched directly; if you cannot confirm it, it is a finding). Spot-check at least a third of the
   dates, names and numbers in the pedia texts, all of them for living faiths and peoples. Tone (guide 1.2), ASCII
   rules, no `%`, `<`, `>`, `&`, no long dashes. Names: `python HZ\content\r8\research\coordinator\names_r8.py
   --batch <B>` (exit 1 = clash).
4. **Consistency** with other round-8 batches that exist (`HZ\staging\<code>`): fixed Types used as fixed; no
   two batches building the same subject; upgrade lines that meet.

## Findings and the loop

`REVIEW_<B>.md`: a verdict line first (`ACCEPTED`, `ACCEPTED WITH FIXES`, or `NOT ACCEPTED`), then numbered findings,
each `BLOCKER` (wrong in the engine, breaks a save, false history, a name clash), `FIX` (should change: balance, AI
blindness, unclear text) or `NOTE` (no action needed), with file, Type, what is wrong, and what to do. Then send
the AUTHOR the findings that need work: `SendMessage(to = "r8-<b>", ...)` (author names are `r8-` + the batch code
in lower case, e.g. `r8-ns`; a few authors write two batches - `r8-ys` writes YS and YE; `r8-python` writes DA)
with the path of your review and a short list; a reviewer's corrections are binding for the author. When the
author reports back (the author is told to message you), re-check exactly the findings and anything their change
touched, update the verdict line (`ACCEPTED (after fixes, <time>)`) and tell the coordinator (`main`) in one or
two lines per batch. If an author disagrees with a finding, the coordinator decides. If a send to an author fails,
tell `main`.

You review the batches named in your task as they become ready (a batch is ready when its author's final message
has gone to `main`; the coordinator forwards that to you, or you see `notes_<B>.md` with a "done" line). While you
wait for a batch, end your turn - the coordinator wakes you. Do not spawn agents.
