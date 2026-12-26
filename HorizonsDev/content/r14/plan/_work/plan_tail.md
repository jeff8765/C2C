
## Notes for authors (by reference; nothing is restated here)

- Rules and write folders: `content\r14\AGENT_RULES_R14.md`, `AUTHOR_BRIEF_R14.md`, `DECISIONS_R14.md` (8: staging
  under `content\r14\staging\<code>`; 10: thread wonders win).
- Toolchain, recipes, traps: `content\r11\PRIMER_R11.md` (3 the weave, 4 recipes per kind, 5 naming and text) and
  `content\r14\R14_TOOLS.md` (names, validator, costs; the thread model batch is `HZ\staging\RK`).
- Your rows: `plan\techs_r14.tsv` (thread = your code; write the prerequisites exactly as columns `or` / `and`; the
  `required_by` column is the weave's work, not yours), `plan\thread_buildings_r14.tsv`, your section above.
- Prices: `tools\cost_r14.py` with the `cost_col` of the table. World Wonder strength: `HZ\tools\wonder_rebalance.py`
  (era median). Capstone: `HZ\tools\capstone_plan.py` (1.5 x the unlock investment), form of round 11
  (`PrereqAmountBuildings`, `bForceNoPrereqScaling`).
- Chains: "obsoletes into / upgrades from" in the sheets are inside the thread; where a live building is the natural
  ancestor (Mansio, Artificial Reef, Tide Gauge Station, Sound Archive, Counting House, Cryobank, Landfill), the author
  may chain to it by `HZ\content\r11\PRIMER_R11.md` 4 and says so in the notes.
- The effect phrases are intent, not numbers; a building may change its effect, never its name's truth. Names and dates
  are UNVERIFIED until you have fetched a page; a name that fails goes back to the coordinator, with a replacement.
- Form of a content plan section for your own notes: `content\r12\CONTENT_PLAN_R12.md`.
