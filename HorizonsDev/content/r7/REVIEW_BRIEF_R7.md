# Round 7 "Tapestry" - brief for the independent reviewer (balance and consistency of the buildings and wonders)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

Round 7 adds 141 technologies in 19 threads to the mod Caveman2Cosmos, and with them about 320 buildings: ordinary
buildings, about 90 World Wonders, 19 capstone National Wonders (one per thread), and 22 buildings on 17 new map
resources. Nineteen authors wrote them in parallel, each inside the mod's "envelope" as it understood it. Nobody
has looked at the round AS A WHOLE. You do: you did not write any of it, and your job is to find what is out of
proportion, broken or doubled - not to confirm.

## Read first

1. `HZ\content\r7\AGENT_RULES_R7.md` (hard rules: you change nothing under `<mod>\Assets`, start no game).
2. `HZ\content\ROUND7_GUIDE.md` (the binding author guide: quotas, the effect rules, costs, "Who owns what",
   re-homes) and `HZ\content\AUTHOR_GUIDE.md` / `HZ\content\ROUND3_GUIDE.md` (building rules, tag table).
3. `HZ\survey\house_cost_rule.txt`, `HZ\content\r7\cost_columns.tsv`, `HZ\content\r7\TECH_PLAN_R7.tsv` (each new
   technology's era, column `x_new` and `cost_col`), and the pack's notes on balance that earlier rounds wrote:
   `HZ\content\r6\ENGINE_FACTS_R6.md` only where you need a tag's meaning; the megacity rules in
   `HZ\content\ROUND3_GUIDE.md` (per-citizen tags).
4. The live game as the yardstick: `HZ\survey\c2c_model.py` (`build()` reads every live building; see
   `HZ\content\r3\showb.py` for a compact dump of live buildings by name) - use it to measure what live buildings
   and wonders of the same technology column give.
5. The staged batches: `HZ\staging\<B>\Modules\Horizons\Horizons_<B>_CIV4BuildingInfos.xml`, `techs_<B>.tsv`,
   `rehome_<B>.tsv`, `notes_<B>.md` for B in `TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD` and `TR`.

## What to find (write scripts; do not read 320 buildings by eye)

Build ONE table of every staged building (batch, Type, name, class: ordinary / World Wonder / National Wonder,
technology, column, cost, every effect tag in compact form, requirements, obsolete technology) -
`HZ\content\r7\review\buildings_r7.tsv` - and work from it.

1. **The round as a whole.** For each era: what does a city gain that builds EVERY new ordinary building it can
   (sum of flat food / production / commerce, of each percent modifier, of happiness, health, culture, research,
   gold, great-people points, trade routes, specialists, property changes such as crime / disease / education /
   pollution), and what does the empire gain from every new wonder of that era? Put the same sums for the LIVE
   ordinary buildings of the same columns beside them. Where the round adds more than about a quarter on top of
   what the live game gives in an era - or stacks a never-obsolete percent modifier on a live line (Forge ->
   Foundry -> Factory; Library -> University; Market -> ...; Granary; Harbor ...) - say so with numbers and name
   the buildings that carry it.
2. **Outliers.** Per building against live buildings and wonders within two columns of its own: any effect more
   than about 1.5 times the strongest live comparable of its class; empire-wide effects on ordinary buildings;
   World Wonders that are weaker than an ordinary building of their column (a wonder must be worth six times the
   cost); per-citizen tags outside the megacity rules; free buildings, free bonuses, free specialists, free
   promotions, extra trade routes and maintenance modifiers (each: list ALL of them, they are the usual balance
   breakers); costs that are not the house table's value for class and column.
3. **Broken or dead things.** A requirement that can never be met (a building that is replaced or obsolete before
   the requirement's own technology; a count of buildings no empire can have; a resource that is revealed or
   traded only later than the building's technology - check every `Bonus`, `PrereqBonuses`, `RawVicinityBonus`
   against the live bonus's `TechCityTrade`, as batch TG's reviewer found for bauxite); an obsolete technology
   earlier than or equal to the building's technology; a capstone whose counts are unreachable on a Duel map or
   absurdly easy on a Huge one; a thread technology that unlocks nothing at all once re-homes are counted (every
   technology must unlock at least one thing).
4. **Doubles.** The same real subject twice inside the round, or a subject the live game or the pack's earlier
   rounds already have under another name (`HZ\content\r7\names_existing_r7.tsv` holds every name of the game;
   search by the subject's key words, not only by the exact name); two ordinary buildings in different threads
   that do the same job at the same time.
5. **Fit.** A building on a technology that plainly is not the one that makes it possible; a strategy text that
   promises an effect the XML does not have (sample every wonder and every capstone; the texts are in
   `HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml`, keys `..._STRATEGY`).

Fact checkers are correcting TEXTS in the generators today; numbers do not change. Read the staged files as they
are when you run.

## What to write

`HZ\content\r7\REVIEW_R7.md`: (a) the era table of point 1; (b) the findings, ranked by how much they matter in
play, each with Type, what is wrong in one sentence with the numbers, and a CONCRETE proposal (the tag and the new
value, or the requirement to change) small enough to apply without redesigning the building; (c) lists of point 2's
"usual balance breakers" even where you judge them fine, one line each; (d) what you checked and found sound, in
five lines. No essay. Scripts and tables under `HZ\content\r7\review\`.

You change NO batch file. Usage is scarce: no helper agents, no web research. Final message to the coordinator
`team-lead` (if that name cannot be reached, send it to `main`): the ten most important findings with their
proposals, the era table in short form, and the path of the report.
