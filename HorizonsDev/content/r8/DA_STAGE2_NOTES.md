# Notes for batch DA, stage 2 (collected by the coordinator from the destiny authors' reports)

1. **Name of the Assembly** (batch DC): the wonder `BUILDING_HZ_SOL_ASSEMBLY` is displayed "General Assembly of
   Sol" - "The Sol Assembly" is an existing wonder of the FutureBuildings module. Every DA text (victory
   description, concept pages, marker helps, messages) says "General Assembly of Sol" or "the Assembly", never
   "Sol Assembly" as a name.
2. **Team games** (found by batch DC): a marker goes into ONE team member's capital, but a finale's
   `PrereqAmountBuildings` counts the BUILDER's own buildings, so in a team of two only that member could build
   the finale. Grant every marker to each team member that has a capital and does not own it yet (the victory
   thresholds count the team's total, so more copies do no harm); never take one away.
3. **DC's votes**: one First Speaker election (51 percent), six Charter articles (51; Common Defence 62), no
   victory vote; `notes_DC.md` lists the vote Types for `CHARTER_VOTES`.
4. **Seedships** (batch DV): unit and Departure Hall Types are listed in `HZ\staging\DV\notes_DV.md` section 2
   (for `HALLS` in the data module; batch VP's civic "Beyond the Cradle" should also name the seedships).
5. Optional tie-in (thread CN): the National Wonder "AI Safety Institute" of batch CN could be one of the
   alternatives that make a civilization ready for the machine-mind Filter (`filters_DF.tsv`; Types are resolved
   lazily, so a missing batch does no harm).
6. **The Swarm's Epilogue** (batch DS; decision of 09:10 in `DECISIONS_R8.md`): round 1's three-choice event
   `EVENTTRIGGER_HZ_DYSON_SWARM_COORDINATOR` (batch EV, installed, untouched) fires on the turn the Dyson Swarm
   Coordinator is completed. DS's Epilogue must not share that turn: DA's pulse stores the turn on which it first
   sees a player's Coordinator and fires DS's Epilogue trigger 5 turns x game speed later (the mechanism that fires
   a Filter crisis; the same waiting as "Word of Landfall"). DS's trigger must therefore not fire by itself: its
   generator gives it the form your Python can fire (say which: weight 0, or a marker building that your pulse
   grants) - make that one change in `staging\DS\_work\gen_ds.py` yourself after the reviewer's verdict on DS
   exists (`review\REVIEW_DS.md`), re-run DS's checker and the validator, and note it in `REVIEW_DS.md`.
   Without engine fix E1 the Coordinator is unbuildable in the player's old save (the Dyson Swarm victory reads
   as OFF there); with E1 it works. Nothing else of DS depends on E1.
7. **Rewilderness stays at Gaia Ecology** (the thread's re-home to Rewilding is refused, -35 columns); the Great
   Restoration (batch DG, Earth Restoration) still comes later than all three buildings it counts.

From the reviewer of the destinies (r8-rev-destiny, reviews of DK DC DG DV, 2026-11-15 09:20):

8. **At most one marker grant per team per game turn.** Every one of the nine markers of DV DG DC DK has its own
   chronicle event (`bPickCity` + the marker, unpaced), so a grant is a popup. DK's Crafts and Wonders are both
   tested on the fifth-turn rhythm and a civilization that already qualifies (the player's game: many capstones and
   World Wonders) would get both - two popups - on one turn; Speaker and Charter can coincide too. Stop the pulse's
   marker loop after the first grant of a team in a turn (stateless: the others are still due next turn). The fixed
   cadences are promised in the Help texts: DK Crafts / Wonders and DC Open Skies say "checked every fifth turn",
   DG says "every few turns" - keep them (a one-turn delay from this rule is fine).
9. **No world news of your own for a marker grant.** Each marker's chronicle event already sends its
   `WorldNewsTexts` line to every civilization; a grant message from the pulse would print the news twice. A short
   message to the team's own players is enough (or none).
10. **All four finales now have `iConquestProb 0`** (DC changed from 100 by the reviewer): a captured finale is
    destroyed, never handed over, so no destiny can be won by capture and no Epilogue fires for a conqueror.
    `destinyReport` may treat "finale owned" as permanent for its builder only.
11. **Victory screen (optional, cosmetic):** in a non-Mastery game the generic block of `CvVictoryScreen.py` (812-824)
    lists every building with a `DiploVoteType` under each `bDiploVote` victory, so the General Assembly of Sol will
    appear in the Diplomatic victory's row although it has no victory vote. If your screen patch touches that list,
    skip `BUILDING_HZ_SOL_ASSEMBLY` there.
12. DK's ordinary building "Office for Future Generations" is now `BUILDING_HZ_LONG_BUILD_LODGE` "Lodge of the Long
    Build" (its subject was a live pack wonder's). DA's tables never named it; concept pages that list DK's road
    should use the new name.
