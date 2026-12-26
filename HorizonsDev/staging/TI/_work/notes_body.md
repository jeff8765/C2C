# Batch TI - notes

Round 7 "Tapestry": the civics of economy and daily life (31 civics in nine existing categories: Economy 3, Welfare 4,
Currency 4, Workforce 3, Education 4, Language 3, Immigration 4, Agriculture 4, Garbage 2) and the new civic category
**Foreign Affairs** (`CIVICOPTION_HZ_FOREIGN`, ten civics, default Isolation; called "Foreign Policy" until the
coordinator's decision of 2026-11-14, section 3.1). This file is assembled by
`_work\mk_notes_ti.py` from `_work\notes_body.md`; the tables in sections 5, 6 and 11 are generated from the delivered
files, so they cannot drift from them. I did not start the game. The bench owner loaded the batch in stage 1 on
2026-11-14 (`bench\TAPESTRY_TESTS.md`); what that showed and what was changed afterwards is in sections 3.7 and 8.

## 1. Files

```
staging\TI\Modules\Horizons\Horizons_TI_CIV4CivicOptionInfos.xml     the option CIVICOPTION_HZ_FOREIGN (Type, Description, nothing else)
staging\TI\Modules\Horizons\Horizons_TI_CIV4CivicInfos.xml           41 civics; the ten Foreign Affairs civics last, Isolation first among them
staging\TI\XML\GameText\Modules\Horizons\Horizons_TI_CIV4GameText.xml 136 keys: 41 x (name, _PEDIA, _STRATEGY), the option name, its column title, 11 attitude reasons
staging\TI\art_TI.tsv                                                 41 icon rows, hz_civic_<name>
staging\TI\notes_TI.md                                                this file
staging\TI\_work\gen_ti.py          THE table (every name, number, text, icon brief) and the writers of the files above
staging\TI\_work\verify_ti.py       the batch checker (reads the delivered files, not the table)
staging\TI\_work\selftest_ti.py     50 deliberately damaged copies of the batch; the checker must catch each
staging\TI\_work\compare_ti.py      comparison tables and the AI estimate (section 11) -> _work\compare_TI.md
staging\TI\_work\live_types.py      the LIVE types a civic may name (core XML + MLF-enabled modules) and the plan's technologies
staging\TI\_work\crosscheck_ti.py   names, text keys and Types of this batch against every other staged batch
staging\TI\_work\mk_notes_ti.py, notes_body.md, notes_sources.md, civics_TI.tsv, live_shapes.py / .txt, look.py, census.txt   working papers
```

## 2. Build and check

```
python staging\TI\_work\gen_ti.py
python staging\TI\_work\compare_ti.py
python staging\TI\_work\verify_ti.py          (exit code 0 = no ERROR)
python staging\TI\_work\selftest_ti.py        (50 cases, 0 not caught)
python tools\hz_validate.py staging\TI        (ERRORS: 0   WARNINGS: 6)
python staging\TI\_work\crosscheck_ti.py      (0 collisions with the other staged batches)
python staging\TI\_work\mk_notes_ti.py
```

`gen_ti.py` is deterministic: a re-run reproduces its five files byte for byte (checked by SHA-256 on 2026-11-14).
`art_TI.tsv` has not changed since the file of 2026-11-14 12:23 from which the icon painter started (SHA-256
`d4adb41d7acb29ac...`, 11,159 bytes), also not through the two decisions of section 3.1.

Last lines of `verify_ti.py`:

```
{{VERIFY_TAIL}}
```

What the checker proves (statically): every tag is on the whitelist of `ENGINE_FACTS_R7_CIVIC.md` (a) and none on its
"Do NOT use" list; every tag path and every record's child order occurs in the live civic file; fixed lists have 3 yields /
4 commerces; every type name in every list is a LIVE type of the right kind (5,936 buildings, 2,053 units, 1,068 unit
combats, 39 specialists, 265 improvements, 2 hurries, 4 upkeeps, 8 flavours, 7 properties, 183 civics, 15 options, read from
`Assets` through the MLF chain, comments removed by the parser) or a civic of this file; every `TechPrereq` is an enabled
live technology or one of the 141 of `TECH_PLAN_R7.tsv`, of the era the civic plan names; no entry for a live civic, no Type
that exists already; in the new category exactly one tech-less civic, first, with no tag beyond `iAnarchyLength` 0; no
tech-less civic in an old category; the 41 Types, names, categories and technologies are the plan's (Tribute's technology
and the category's name are the coordinator's later decisions, held in the checker); text file: exact
skeleton, valid against `Civ4GameText.xsd`, ASCII, no `%` outside the eleven attitude format strings, no markup, no key that
exists live, no stray key, names free of collisions with every live display name, Civilopedia 90-150 words, Strategy one or
two sentences without digits; icon rows one per civic; the anarchy weight of every civic is the one the coordinator's
rule gives for its category, computed from the live file, and the AI weights are exactly those of the table of section 3.7.
`selftest_ti.py` damages a copy 50 ways (unknown building, live civic, old technology name, default not first, default
with an effect, wrong list order, Tribute back on Chiefdom, the category under its first name, a Foreign Affairs civic
that switches free, an Education civic with a weight, an AI weight that is not the table's ...) and checks that each is
caught.

## 3. Decisions

### 3.1 The plan is kept, with two decisions of the coordinator (2026-11-14)

All 41 Types, display names and categories are those of `CIVICS_PLAN_R7.tsv`, and so are 40 of the 41 technologies. The
Foreign Affairs civics stand in the plan's order, Isolation first. Two things were decided after the batch was handed in:

- **The category is called "Foreign Affairs".** The brief's name, "Foreign Policy", is also the display name of the live
  technology `TECH_FOREIGN_POLICY` (Industrial), and the general validator warned about it. Only text changed: the Type
  `CIVICOPTION_HZ_FOREIGN`, the text keys and the column title "Frgn." are as before. The strategy text of Isolation spoke
  of "every other foreign policy" and now says "every other stance in foreign affairs"; its Civilopedia text keeps the
  common phrase "the simplest foreign policy", which is not the category's name there. `art_TI.tsv` keeps "Foreign Policy"
  in the subject label of the ten rows so that the painter's input stays byte-identical (a working label, not game text;
  one literal in `gen_ti.py` if it should follow).
- **Tribute stands on Slavery, not on Chiefdom.** On Chiefdom the new-civic prompt would have gone to Tribute and the
  Chiefdom civic would have lost it (section 9). The coordinator asked for a technology of about the same cost column that
  offers no civic today and fits the history, with Slavery as the fallback. Columns 13 to 16 hold 20 live technologies
  without a civic and one new one: Animism, Arithmetic, Boat Building, Hunting, Obsidian Weapons (13); Druidic Traditions,
  Earth Oven, Fishing, Nocturnalism, Shamanism and the new Outrigger Canoes (14); Animal Husbandry, Celebration, Harpoon
  Making, Slavery (15); the six domestications (16). Warfare (15) would fit best but carries Tribal Warfare, and Tribalism
  (13) carries Tribal. Of the free ones only Slavery is about the subjection of the defeated, and the civic's own line is
  about captives (capture chance +10). So the fallback is also the best fit. Slavery is Prehistoric like Chiefdom, one
  column later (15 against 14): era, upkeep, numbers, texts and the AI estimate are unchanged. No batch has a civic on
  Slavery, so its discovery now prompts for Tribute and displaces nothing. `verify_ti.py` holds both decisions
  (`OPTION_NAME`, `DECIDED_TECH`); `CIVICS_PLAN_R7.tsv` names Slavery since the evening of 2026-11-14.

### 3.2 What a new civic inherits from its category

Each old category has habits that every live civic near the new one shares. A new civic that lacked them would be worse
for reasons that have nothing to do with its idea, so they are carried over and do not count among its "two to four lines".

| Category | Carried over | Why |
|---|---|---|
| all | `iAnarchyLength` as the live civics of the category have it (the coordinator's rule of 2026-11-14, section 3.7): 1 in Economy, Currency, Workforce and Agriculture; 0 in Welfare, Education, Language, Immigration and Garbage, where the live civics switch free; Universal Basic Income 1 like its neighbours Privatized (1) and Socialized (2). As handed in, two civics followed their nearest neighbour and not the category: Pastoralism 0 (Smallholding 0), now 1, and Cryptocurrency 2 (Digital 2), now 1 | a new civic must cost what its live neighbours cost: with a weight where they are free it would be the only one that costs a revolution to adopt and nothing to leave |
| Economy, Currency | `Hurrys` HURRY_GOLD on Cooperatives, Platform Economy, Letters of Credit, Managed Currency | every live Economy civic from Guilds on (except Green) and every live Currency civic from Coinage on allows the gold hurry; Palace Economy and Commodity Money are older than the first live civic that has it; Cryptocurrency leaves it out on purpose (the state cannot issue: its price) |
| Workforce | Eight-Hour Day and Remote Work: `SpecialistValids` Scientist / Engineer / Merchant / Doctor, and the two slavery lines (-3 happy with the slavery worldview, +1 with the Emancipation Proclamation) | exactly what Collectivist and Centralized carry (Capitalist: -2 / +3). The unlimited slots were added to the three industrial Workforce civics in an earlier change to the player's game (`CIV4CivicInfos.xml.pre-unlimited-specialists.bak` lacks them): megacities live on them, and a Workforce civic without them could not be chosen at all |
| Language | the attitude block of all nine live Language civics, verbatim (8 lines, texts `TXT_KEY_CIVIC_NO_SPEAK_SAME` / `SPEAK_SAME`) | an AI that speaks a new language should judge the others' languages as every other AI does. Live civics cannot name new ones (trap 6), so an AI on a live language feels nothing toward a player on a new one - the same as toward Interpreters, which the live block also leaves out |
| Garbage | the attitude block that eleven of the twelve live Garbage civics carry (all but the last, Dematerialized), verbatim (-1 toward Waste to Sea and Waste Exportation) | same reason |

Not carried over: `bFixedBorders` (on the live Immigration civics from Closed Borders on; it only works with the Fixed
Borders game option, is not on the whitelist, and the option is off in the player's game); `iHomeAreaMaintenanceModifier` /
`iOtherAreaMaintenanceModifier` (the AI does not see them; they would only blur the profile); `iInflation` (stays 0 as
ordered - see section 9, it decides the Economy and Currency categories at the player's scale).

### 3.3 Revolution-only tags

Added only where the nearest live civic has them and the direction is plain; all are inert without the Revolution option
(off in the player's save). `iRevLaborFreedom` is used on the three Workforce civics only: `RevUtils.py:979-983` takes the
first category, in category order, whose civic has a non-zero value (live: four Society and five Workforce civics carry
one), so a value in any other category of this batch would mask the Workforce civic; negative means unfree
(`RevUtils.py:751-755`).

| Civic | Tags | Live model |
|---|---|---|
| Cooperatives | iRevIdxNational -1, iRevIdxSwitchTo -10 | Free Market (-1, -10) |
| Grain Dole | iRevIdxLocal -1, iRevIdxSwitchTo -10 | Public Works (-1 local, -1 national, -15) |
| Poor Laws, Friendly Societies | iRevIdxLocal -1 | Philanthropic (-1) |
| Universal Basic Income | iRevIdxLocal -2, iRevIdxNational -2, iRevIdxSwitchTo -20 | Socialized (-3, -3, -25) |
| Corvee Labor | iRevIdxLocal +1, iRevLaborFreedom -3 | Serfdom (local +1); forced labour |
| Eight-Hour Day | iRevIdxNational -1, iRevLaborFreedom +3 | Automated (national -1); Centralized (labour freedom +2) |
| Remote Work | iRevLaborFreedom +2 | Centralized (+2) |

### 3.4 Upkeep

Upkeep is the lever that tells the AI how dear a civic is (for the player's treasury it is nothing, ENGINE_FACTS section 3).
I set it by what the institution cost its state, not by era alone: self-financing or private arrangements are LOW whatever
the era (Poor Laws: the parishes pay; Friendly Societies: the members pay; Letters of Credit: the merchant houses; Open
Learning: no campus; Cryptocurrency: no issuer; Non-Alignment: no alliance to keep up); arrangements that need officials,
stores or fleets are MEDIUM or HIGH (Palace Economy, Grain Dole, Balance of Power, Gunboat Diplomacy, Universal Basic
Income, Right of Asylum, Precision Farming). Where my AI estimate showed that a late civic at HIGH would rate below an empty
civic although its lines are fair, I chose MEDIUM (Platform Economy, Remote Work, Soft Power, Solar Compact, Multilingualism,
Academic Freedom): the AI's upkeep term grows with population, about 7 points per city of size 34 at HIGH, more than any
honest set of two to four late lines returns.

### 3.5 Foreign Affairs

Rules of the engine that shaped it: the default must be empty (no effect, no upkeep, no anarchy weight); an attitude line
works on the AI that RUNS the civic carrying it and names the civic of the player it judges (`CvPlayerAI.cpp:26923-26947`);
`iAttitudeShareMod` works when both run the same civic (`26949-26961`); the AI does not see foreign-trade percent or the
capture modifiers, and it does see trade routes, war weariness, great generals, military production, commerce and
maintenance (section 4). So the ten are built as stances with one clear user each, a price each, and a small web of
attitudes among themselves:

| Stance (era) | For whom | Gives | Price |
|---|---|---|---|
| Isolation (default) | nobody in particular | nothing | nothing; AIs on Gunboat Diplomacy and Soft Power think less of it (-1 each) |
| Tribute (Prehistoric) | the early conqueror | great generals +5%, military production +5%, gold +1% and +3% in the capital, capture chance +10% | foreign trade -15%; rival overlords (same civic) -1; AIs on Treaty Diplomacy, Balance of Power (-1), Solar Compact (-1) and Collective Security (-2) resent it |
| Marriage Alliances (Ancient) | the dynast at peace | war weariness -20%, culture +3%, espionage +1%, +1 happy in the palace city; AIs on the same civic +2 | gold -1% (dowries) |
| Treaty Diplomacy (Ancient) | the early trader | +1 trade route, foreign trade +10%, Ambassador's House 20% cheaper; AIs on the same civic +1 | war weariness +10%, MEDIUM upkeep |
| Balance of Power (Renaissance) | the small state among big ones, the spymaster | espionage +5%, great generals +10%, military production +5%, war weariness -10% | HIGH upkeep, foreign trade -10% |
| Gunboat Diplomacy (Industrial) | the naval trading empire | +1 trade route, foreign trade +20%, steam and diesel warships 20% cheaper, military production +10% | war weariness +10%, HIGH upkeep; six of the nine stances above the default (itself included) hold -1 or -2 against it |
| Collective Security (Industrial) | the defender | free military upkeep +30 per 100 citizens, +25% experience inside own borders, war weariness -20%, capture resistance +15%; AIs on the same civic +2 | capture chance -15% (prisoners are protected), nothing for an attacker |
| Non-Alignment (Atomic) | the modern trader | +1 trade route, foreign trade +15%, gold +4%, LOW upkeep; AIs on the same civic +1 | war weariness +15%, military production -5% |
| Soft Power (Atomic) | the culture power | culture +8%, gold and research +3%, great people +15%, foreign trade +10%; AIs on Treaty Diplomacy, Collective Security, Non-Alignment, Solar Compact and Soft Power +1 | espionage -5%, military production -5% |
| Solar Compact (Information) | the space power with many far cities | distance and number-of-cities maintenance -15 each, +1 trade route, research +5%; AIs on the same civic +2 | military production -10% |

The attitude lines, read as "an AI running the ROW civic changes its attitude toward a player running the COLUMN civic":

| AI runs \ player runs | Isolation | Tribute | Marriage | Treaty | Balance | Gunboat | Collective | Non-Align. | Soft Power | Compact |
|---|---|---|---|---|---|---|---|---|---|---|
| Isolation | | | | | | | | | | |
| Tribute | | -1 (share) | | | | | | | | |
| Marriage Alliances | | | +2 | | | | | | | |
| Treaty Diplomacy | | -1 | | +1 | | -1 | | | +1 | |
| Balance of Power | | -1 | | | | -1 | | | | |
| Gunboat Diplomacy | -1 | | | | | -1 | | | | |
| Collective Security | | -2 | | | | -2 | +2 | | +1 | |
| Non-Alignment | | | | | | -1 | | +1 | +1 | |
| Soft Power | -1 | | | | | | | | +1 | |
| Solar Compact | | -1 | | | | -1 | | | +1 | +2 |

Range of the tag: -3..+5; live uses are -3..+5 (Language), -1 (Garbage) and +1 (Monarchy toward Monarchy). Eleven reason
texts in the live form `%D1_AttitudeChange: "..."` (model: `TXT_KEY_CIVIC_ATTITUDE_MONARCHY_TO_MONARCHY`,
`Civics_CIV4GameText.xml:1218`, which the live Monarchy civic uses; the two Garbage reasons at lines 1209 and 1228 have the
same form, the two Language reasons are plain sentences without the number); the game passes the number as `%D1`
(`CvGameTextMgr.cpp:30060-30109`). The share line of Tribute shows the engine's own text ("Our philosophies clash",
`CvGameTextMgr.cpp:30027-30043`); live civics with a share line: Divine Right -1, six others +1.

What this means in play: a human gains or loses standing only with AIs that have themselves left Isolation - the engine
allows no other way (trap 15). Running the same peaceful stance as a neighbour is worth +1 or +2 with it; Soft Power is
liked by every AI on a peaceful stance; Tribute and Gunboat Diplomacy cost standing with them. The default is not a
penalty box: it is the choice of a player who wants none of the prices.

### 3.6 Tags considered and not used

- `bNoForeignTrade`: the natural tag for Isolation, but the default must be empty; a non-default closed stance is not in
  the plan. For Tribute I preferred a percent on foreign routes to a ban (tribute empires traded).
- `iSharedCivicTradeRouteModifier` (more yield on routes between two players who run the same civic, `CvCity.cpp:11411-11418`,
  one live use: Regulated +5) would suit Treaty Diplomacy, Collective Security and Solar Compact exactly. It is neither on
  the whitelist nor on the "Do NOT use" list and the AI ignores it, so I left it out; if the coordinator wants it, it is one
  line per civic in `gen_ti.py` plus the tag name in the whitelist of `verify_ti.py`.
- `SpecialistCommercePercentChanges`: taken out after reading how it is booked (section 4, finding 1).
- `FreeSpecialistCounts` / `iFreeSpecialist`: the AI values each at 12 per city (`CvPlayerAI.cpp:13733, 14233`), which would
  make any civic that has one the AI's permanent favourite (see Specialized, Apprenticeship, Capitalist in section 11).
- `iDomesticGreatGeneralRateModifier`, `PROPERTY_TOURISM` (thought of for Soft Power): not on the whitelist / no live civic
  uses the property.
- `CapitalYieldModifiers` is used once (Palace Economy, 5 / 5 / 0, the top of the early range): the engine notes warn that it
  scales with the capital's own yield; for an Ancient civic that is the point, and it stays additive.

### 3.7 After stage 1 in the real game (2026-11-14): anarchy weights and AI weights

Stage 1 loaded the batch in the real game (`bench\TAPESTRY_TESTS.md`, findings F4 and F5; data in
`bench\out\r7a\civic_ai.tsv`, `out\r7ai\civic_changes.tsv`, `out\r7ai0\civic_changes.tsv`). Two things followed, both
ordered and then decided by the coordinator. No player-facing effect was changed except two anarchy weights.

**Anarchy (F4).** The four ordinary AI players made about twice as many revolutions with round 7 as without (13 to 15
against 7 or 8 in 61 turns), and 17 of the new civics, all of this batch, cost no anarchy. The rule: a new civic costs
what the live civics of its own category cost - the most common weight of the live non-default civics; in a new
category only the effect-free default switches free.

| Category | Live non-default civics by weight | New civics take | Changed |
|---|---|---|---|
| Economy | 0: 2, 1: 7, 2: 4 | 1 | - |
| Welfare | 0: 6, 1: 2, 2: 1, 3: 2 | 0 (Universal Basic Income 1) | - |
| Currency | 0: 1, 1: 8, 2: 1, 4: 1 | 1 | Cryptocurrency 2 -> 1 |
| Workforce | 0: 1, 1: 6, 2: 1, 3: 2 | 1 | - |
| Education | 0: 12, 1: 1 | 0 | - |
| Language | 0: 8 | 0 | - |
| Immigration | 0: 7 | 0 | - |
| Agriculture | 0: 1, 1: 9 | 1 | Pastoralism 0 -> 1 |
| Garbage | 0: 10, 1: 1 | 0 | - |
| Foreign Affairs | none (new) | 1, Isolation 0 | - |

The rule first read "only the effect-free default of a new category has weight 0; every other new civic takes the most
common live weight of its category". In five categories that weight is 0, so the two halves disagreed. I followed the
first half, gave the 16 civics of those categories weight 1, and reported the conflict and what it would cost the
player; the coordinator decided for the second half ("like the live civics of its own category") and the 16 went back to
0. The cost that decided it (`CvPlayer.cpp:9039-9098`, `CIV4WorldInfo.xml`, `GlobalDefines.xml:1759`): a switch costs
anarchy only if one of the changed civics has a weight; then the turns are (the weights x 100, less 5 percent per changed
civic when there are several, x game speed, plus cities x the map size's percent - 9 on a Huge map, 7 on Giant, 5 on
Gigantic) x the player's two modifiers x the era's percent / 100, at least 1, none in a golden age. For 161 cities the
per-city share alone is 8 to 14 turns before the modifiers. A new Language or Education civic with a weight would have
cost that for itself while every live civic beside it is free.

So the 16 civics of Welfare, Education, Language, Immigration and Garbage still switch free, and the AI still changes
them for any gain (trap 10): that part of F4 stands, by decision. Universal Basic Income keeps the 1 it was handed in
with (its live neighbours: Privatized 1, Socialized 2). `verify_ti.py` computes the rule from the live file and holds
that one exception (`ANARCHY_KEPT`); `gen_ti.py` asserts the result.

**What the AI wants (F5).** The bench found: at an Industrial start all six AI players took Palace Economy, Rag-and-Bone
Trade, Settler Charters and Balance of Power in their first revolution, five of six Grain Dole; at turn 60 of a game
from the Prehistoric era all six ran Resident Aliens and Rag-and-Bone Trade; with every technology, in a two-city test
empire, no new civic was first in an old category and the new civics' value was low (median 32 against 48).

What `AI_civicValue` does with the lines of these civics (`CvPlayerAI.cpp`, read for this pass; C = cities):

| Line of the civic | How the AI counts it | Lines |
|---|---|---|
| yields, commerce, military production, trade routes, great people, war weariness, `iAIWeight` | x C: small in a small empire, and cut by integer division (a trade yield of 4 x C / 11 is 0 below three cities) | 13150, 13225, 14247-14312, 14799-14838 |
| growth (`iPopulationgrowthratepercentage`) | flat: percent x (average turns to grow x up to 3) x (2 x era index + 3) / 100. It rises with the era, so a Classical civic with faster growth looks better in every later era | 13582-13628 |
| great generals | flat: percent x (100 - 1000 / (10 + military units)) / 10: +10 percent is worth 50 with ten units and 75 with thirty, in an empire of any size | 13170-13178 |
| building and unit-combat production lines | flat: 0.4 and 0.67 per percent point, whether or not anything is built: +20 percent on one building is +8 | 13533-13554 |
| capital lines | flat: capital yield x the capital's plot yield / 80, capital commerce / 2 | 14258, 14302 |
| unlimited specialists | (C + 6) / 2 per specialist: +3 before any city is counted | 15188-15208 |
| happiness and health lines on buildings | half the line for every city that does NOT have the building, besides the real effect in each city: a long list is worth much (Philanthropic), and the slavery line (-3) of the modern Workforce civics counts -1.5 for every city without slavery, as I read it | 14479-14499, 14778-14796 |
| flavours | flat: the leader's value x the civic's (2 or 5, a few 10, times 1 to 8): +10 to +35 for a leader who shares a flavour. Of the live civics of the nine old categories only the defaults (all zeros) and six others carry any | 14102-14105 |
| maintenance lines | x max(0, C - 3) / 8: nothing below four cities | 13179-13186 |
| crime, disease, pollution, education; foreign trade percent; capture lines | not counted | - |

So in an empire of one to four cities - an Industrial start, the first sixty turns, the bench's two-city test - the flat
lines decide, and this batch has more of them than its live neighbours. In an empire of ten and more the per-city lines
decide, and there the new civics were set beside their neighbours from the start (section 11). The named civics one by
one; "two cities" is the bench's measured value, "formula" my arithmetic of section 7 at the sizes named:

| Civic | Weight | What the AI overrated, and where the weight puts the civic |
|---|---|---|
| Palace Economy | 0 -> -4 | Capital yield 5 / 5, capital commerce and the Granary line are flat and count in full for a single city, while its price, maintenance +20, counts nothing below four cities. Two cities: 42 -> 34 (Trade 35, Barter 34). Formula: it now leads only in a one-city state (27, Trade 26) and is behind Trade, Guilds and Free Market from two cities on (40 against 49, 44, 45); at six cities it was behind Trade before (100 against 136). |
| Rag-and-Bone Trade | 0 -> -4 | Production +2 and gold +2 (2.7 per city) and two building lines (+16 flat) are all the AI sees. Its price is disease, and the benefits of its live neighbours are pollution and disease too, so any Garbage civic with a yield line wins. Two cities: 34 -> 26 (Landfills 20, Waste Importation 20; Waste Exportation 46, Waste to Energy 59, Recycled 50). Formula at ten cities: 95 -> 55 (Landfills 52). |
| Grain Dole | 0 -> -3 | Growth -15: the flat term that rises with the era - about 60 in the Classical era, 100 in the Renaissance, 120 in the Industrial era for cities that take twenty turns to grow. Two cities: 34 -> 28 (Charity 27, Church 32; Philanthropic 47, Socialized 46). Formula at eight Classical cities: 93 -> 69 (Church 59, Public Works 102). |
| Resident Aliens | 0 -> -1 | Nothing is overrated. By the formula it is within three points of Open Borders up to eight cities as long as the empire has no foreign trade partners (24 against 22 at two cities), and the AI switches free civics for any gain. Open Borders is worth 12 more for every connected foreign city beyond three per own city (`14821-14831`), which an early AI lacks; in the bench's late test it has 52 against 26. The weight puts Resident Aliens level at two cities and below at every larger size, so the tie goes to the live civic. |
| Balance of Power | 0 -> -2 | Great generals +10: the flat term, 75 points with thirty units. As handed in it stood above the Industrial stances in an Industrial empire (128, Gunboat Diplomacy 113) and level with the Atomic ones in an Atomic empire (118). Formula now: 100 in its own era (Isolation 72), 98 in the Industrial era, 82 in the Atomic era (the later stances 113 to 118). Two cities: 38 -> 34 (Soft Power 35). |
| Tribute | 0 -> -3 | Not named by the bench, but it carries the same flat term (great generals +5) at LOW upkeep: by the formula it was the highest stance of most eras (134 in the Industrial era against Balance of Power 128; 157 in the Information era against Solar Compact 140), and lowering Balance of Power alone would have left Tribute above it. Formula now: 34 in the Prehistoric era (Isolation 18), 54 in the Ancient (Treaty Diplomacy 49), 80 in the Renaissance (Balance of Power 100), 97 in the Information era (Isolation 120). Two cities: 47 -> 41, of which about 30 are, by my reckoning, the test leader's military flavour. |
| Settler Charters | unchanged | At an Industrial start it is the newest Immigration civic there is (Renaissance; Secured Borders needs an Industrial technology), so that choice is no fault; in the two-city table it is the fourth lowest of its category (23). Its growth line has the same era-rising term as Grain Dole's - the first place to look if the next measurement shows it too high. |

Late civics. The order was to raise the weight of every civic of the Information era or later whose two-city value is
under half its category's median, up to that median. Three qualify: Remote Work 9 (median 43), Open Learning 23 (55),
Solar Compact 14 (29). I raised them to just over half the median and not to the median: Remote Work 0 -> +7 (9 -> 23),
Open Learning +3 -> +6 (23 -> 29), Solar Compact 0 -> +2 (14 -> 18). The reason is the size of the test empire. The
weight counts per city: the full step would have been +17, +16 and +8, which is +340, +320 and +160 in a 20-city empire,
and there, by the formula, all three already stood beside their neighbours of the same era (Remote Work 199 between
Collectivist 178 and Centralized 237; Open Learning 177, Online 166, Propaganda 177; Solar Compact 140 against 125 and
less for the other late stances). The two-city test under-counts them: their maintenance lines (Remote Work -10, Solar
Compact -15 and -15) count nothing below four cities, and the test puts every building that a happiness line names into
the capital, the slavery building among them, which costs Remote Work three happiness there (as it costs the live
Collectivist, 25, and Centralized, 19). With the new weights the formula gives at 20 cities Remote Work 339 (Centralized
237, Engineered 466), Open Learning 237 (Online 166, Compulsory 407) and Solar Compact 180. The coordinator accepted the
half steps; the full step is three numbers in `gen_ti.py` if the next measurement, taken per era, still shows them low.

What a per-city weight cannot do: offset a flat line in a very small empire without sinking the civic in a normal one.
Grain Dole in a two-city empire of the Industrial era is still worth about 120 to the AI after -6 of weight (growth
alone 117) and will be taken there until the empire has grown; a weight that stopped it, about -30, would be -240 for
an eight-city empire in the civic's own era. Palace Economy stays the choice of a one-city state. If those cases matter,
the cure is in the lines themselves: a smaller growth line on Grain Dole and Settler Charters, great generals +5 on
Balance of Power, no Granary line on Palace Economy. These are player-facing, so they are a proposal and nothing more
(the coordinator decides after the next measurement); none of the civics is too strong for a human.

Not touched in this pass, same patterns: Night Soil Collection (food +2 against neighbours whose lines the AI cannot
see: 82 against Landfills 52 at ten cities by the formula, 18 against 12 to 20 at two cities); Corvee Labor (five
building lines, +40 flat; two AIs took it in the Renaissance); Collective Security and Non-Alignment (14 and 18 at two
cities, hardly above the empty default's 12: experience at home, capture resistance and foreign trade percent are
invisible to the AI); the flavours of the 31 civics in old categories, which give leaders their preferences as the
flavours of the live Government civics do, where no live neighbour has any. Batch TV's civics have the same kinds of lines.

## 4. Engine facts I read myself

Beyond `ENGINE_FACTS_R7_CIVIC.md`; `Sources\` = `HorizonsDev\engine\c2c\Sources\`. Read, not run.

1. **`SpecialistCommercePercentChanges` is booked two ways - totals drift.** At the civic switch
   `CvPlayer::changeSpecialistCommercePercentChanges` (`CvPlayer.cpp:27757-27774`) adds `specialists x value` in
   hundredths to each city: +50 is +0.50 commerce per existing specialist. Every specialist assigned or removed later goes
   through `CvCity::processSpecialist` (`CvCity.cpp:5244-5263`), which books `base x (100 + value)` hundredths: +50 is
   +50 percent of the base (a Scientist's 3 research becomes 4.5), with a running total across the commerce types (an Artist,
   base research 1 and culture 4, counts 5 culture even at value 0). The comment at `CvCity.cpp:5250-5256` admits the
   mismatch ("easily righted via a recalc"). After LEAVING such a civic a city keeps the difference for every specialist
   that was assigned while it ran, until the next modifier recalculation. Twelve live civics use the tag (Guilds, Capitalist,
   Technocracy ...), so this is how the game already behaves; I do not add to it. Liberal Arts and Academic Freedom use
   `SpecialistValids` and `SpecialistExtraCommerces` instead.
2. **`SpecialistExtraCommerces` is refreshed late, without drift.** The civic changes a player counter and only marks
   commerce dirty (`CvPlayer.cpp:13360-13372`); a city's cached total is recomputed from scratch when one of its specialists
   changes (`CvCity.cpp:5268`, `11672-11697`). A city where no specialist moves keeps the old value until then. Ten live
   civics use it (Serfdom, Democracy, Technocracy ...). Academic Freedom uses it once (+1 research per specialist).
3. Attitude: both attitude terms are simply added to the AI's attitude (`CvPlayerAI.cpp:6669-6671`); the reader of
   `CivicAttitudeChanges` is positional - civic, number, text key (`CvInfos.cpp:9731-9765`) - and an unknown civic name is
   dropped without a message in pass 3 (`9773-9803`); a line without a reason text still counts but is not shown
   (`CvGameTextMgr.cpp:30100-30109`).
4. Trade: `TradeYieldModifiers` is "percent of the route's profit paid out in this yield" (`CvCity.cpp:11509-11515`); the
   base is 100 for commerce and 0 for food and production (`CvPlayer.cpp:28564-28567`, `CIV4YieldInfos.xml:50`), so a food or
   production figure turns a little trade into food or hammers. `iForeignTradeRouteModifier` is added for routes to another
   team only (`CvCity.cpp:11404-11410`).
5. Capture: `iNationalCaptureProbabilityModifier` raises the chance of the owner's units to capture a beaten enemy,
   `...ResistanceModifier` the chance of his units (and citizens) to avoid it (`CvUnit.cpp:33484-33500, 33511-33527`,
   `CvCity.cpp:23332-23338`; help texts `Global_CIV4GameText.xml:18901-18912`); both sums are floored at 0.
6. `iExpInBorderModifier`: percent more combat experience, and more great-general points, when fighting inside own borders
   (`CvUnit.cpp:16060-16080`).
7. `iFreeUnitUpkeepMilitaryPopPercent` is added to a base of -50 (`GlobalDefines.xml:602-604`) and applied to total
   population (`CvPlayer.cpp:10323-10326`): +30 lifts the free allowance from two thirds of the population to about five sixths.
8. `UnitCombatProductionModifiers` counts for a unit's main combat class and for its sub-classes (`CvCity.cpp:3905-3911`).
9. Loader: `GetInfoClass` takes `NONE` and the empty string without an error box (`CvXMLLoadUtility.cpp:229-246`), and a
   missing string tag reads as empty (`CvXMLLoadUtilityGet.cpp:669-694`), so leaving out `<Upkeep>` in the default is safe
   (the live defaults Primitive and Ignorance have none either; the other thirteen write `NONE`); all
   pair lists are read by position, type first, value second (`CvXMLLoadUtilitySet.cpp:2152-2202`); `BuildingProductionModifiers`
   invents an id for an unknown name (`IDValueMap.h:76-100`) - the reason the checker resolves every name.
10. Anarchy: a civic with weight 0 adds nothing, and the per-city share of anarchy is added only if at least one changed
    civic has a weight (`CvPlayer.cpp:9039-9098`).
11. AI terms used in the estimate of section 11, all in `CvPlayerAI.cpp`: base `6 x cities + iAIWeight x cities` (13150);
    upkeep x 0.8 (13159); great people `x cities / 10` (13167); great generals `x (100 - 1000 / (10 + military units)) / 10`,
    a flat term (13170-13178); maintenance `x (cities - 3) / 8` (13179-13186); military production
    `x cities x warmonger / 500` with `warmonger = 25000 / (100 + MaxWarRand)` (13194, 13225) - 125 for the 41 leaders with
    MaxWarRand 100, 83 for the 36 with 200 (`CIV4LeaderHeadInfos.xml`), so -10 costs 1.7 to 2.5 points per city; free military
    upkeep `x population / 300` (13255); unit-combat lists `x 2/3`, building lists `x 2/5`, both flat (13535, 13548); growth as a
    flat term scaled by era (13582-13628); share attitude +3 / -4 (13631-13651); attitude lines only toward other AIs, weighted
    by their power (14118-14169); war weariness `x cities / 50`, `/ 10` with a war plan (14225); yields with weights 3 / 2 / 4/3
    (14242-14290); commerce `x cities / 3`, espionage further `x weight / 500`, per-specialist commerce `x population / 15`
    (14295-14332); trade routes `2 x cities` each (14799-14838). Flavours add `leader value x civic value` flat (14104);
    live leaders hold 2 or 5, a few 10.

## 5. The 41 civics

Effects in short form (Y = yield modifiers food / production / commerce; C = commerce modifiers gold / research / culture /
espionage; "maint" = maintenance modifier, + is a cost; "food to grow" negative = faster growth). Revolution-only tags
are in 3.3. "Placed between" names the live civics just before and after it in its category.
{{DESIGN_TABLE}}

How the sidegrades were set (the guide: "neither better than both neighbours at everything nor worse"). For each new civic
I took the live civics of the category within two eras (section 11), found what none of them does, and gave the new civic
that as its profile at the size live civics of the era use, leaving out what the neighbours already do best:

- Economy. Trade has commerce and a route, so Palace Economy has production, the capital and the armoury. Free Market and
  Corporatism have commerce and routes, so Cooperatives have food, happiness, health and schooling. Regulated and Planned
  have yields (and the inflation term), so Platform Economy has routes, gold and data and nothing grown or built.
- Welfare. Live civics give happiness and health per building; the new ones act on what those do not touch: the largest
  cities and growth (Grain Dole), crime and labour (Poor Laws), thrift (Friendly Societies), crime and culture (Basic Income).
- Currency. Metals pays miners, Commodity Money pays herders; Certified pays workshops and hurts foreign trade, Letters of
  Credit pays traders and fears war; Gold Standard and Fiat Money give a route and yields, Managed Currency makes a large
  empire cheap and wars bearable; Digital lowers crime at HIGH upkeep, Cryptocurrency raises it at LOW.
- Workforce. Specialized, Capitalist and Centralized are about output; Corvee Labor is about public works, the Eight-Hour
  Day about health and leisure, Remote Work about distance and research.
- Education. Written Tradition, Martial, Compulsory and Online are broad; Tablet Houses is administration (gold, cheap
  cities), Liberal Arts great people, Academic Freedom research at the top, Open Learning schooling per coin.
- Language. The live ladder gives even commerce; the new rungs are lopsided on purpose: Sacred Language toward culture,
  research and the state religion, Vernacular Literature toward culture and contentment, Multilingualism toward
  contentment and foreign trade.
- Immigration. Between Open and Closed Borders: Resident Aliens (taxed craftsmen, half the crime). Then two gaps the live
  list leaves (Medieval to Renaissance; Atomic): Settler Charters, Guest Workers, Right of Asylum.
- Agriculture. Pastoralism for herds, Open-Field System for farms without commerce, Improving Landlords for stock and
  faster improvements at the cost of the commoners, Precision Farming for output and clean water without Organic's health.
- Garbage. The two early gaps; both give something back and pay in disease.

## 6. Warnings that are left

`hz_validate.py`: six warnings of one kind, `iAIWeight -4: use 2 to 10 (it is multiplied by the number of cities)`, for
Palace Economy (-4), Grain Dole (-3), Resident Aliens (-1), Rag-and-Bone Trade (-4), Tribute (-3) and Balance of Power
(-2). The validator's range is the whitelist's advice for making a property-only civic attractive; the negative weights
are the first pass against civics the AI overrated (section 3.7), accepted by the coordinator on 2026-11-14. Its two
earlier warnings are gone: the category title (now "Foreign Affairs") and Tribute's technology (the plan file names
Slavery now).

`verify_ti.py`:

```
{{VERIFY_WARNINGS}}
```

Why each stays:

- **Upkeep below the era's usual level** (Platform Economy, Remote Work, Solar Compact MEDIUM and Cryptocurrency, Open
  Learning LOW in the Information era; Poor Laws, Friendly Societies LOW in the Renaissance; Non-Alignment LOW in the Atomic
  era). Deliberate, section 3.4. Live precedents: Online is MEDIUM in the Information era, Automated MEDIUM in the Nanotech
  era, Private Owned LOW in the Renaissance, Polystate, Superhuman, Post-Currency, Neo-Syncretism and Atomized LOW later still.
- **Price lines: a negative value of a tag whose table range names only the bonus.** Foreign trade -15 (Tribute) and -10
  (Balance of Power): live Certified -10, Paper Money -5. Military production -5 (Liberal Arts, Non-Alignment, Soft Power)
  and -10 (Solar Compact): live Green -5, Egalitarian -5, Pacifism -20, Polystate -30. Worker speed -5 (Eight-Hour Day):
  live Feudal, Egalitarian, Green -5. Great people -5 (Tablet Houses): live Divine Cult, Caste System, Technocracy -10.
  Improvement growth -5 (Open-Field System): live Feudal, Egalitarian -5. Each is the civic's price; none exceeds a live value.
- **Properties that move the wrong way as a price.** Crime +5 (Cryptocurrency), +2 (Resident Aliens), +3 (Guest Workers);
  disease +2 (Resident Aliens, Night Soil Collection), +1 (Rag-and-Bone Trade). Live: Borderless and Open Borders +4 crime
  and +4 disease, Interstellar +5 / +5, Garbage Anywhere disease +1. The AI cannot see them, so it will take these civics
  more readily than a human would - as it already takes Open Borders.
- **Water pollution -2 on an Ancient civic** (Night Soil Collection; the table expects early civics to pollute by +2 to +5).
  The waste goes to the fields and not into the river: that is the institution, and the size is the smallest live step.
- **AI estimate below an empty civic** for Universal Basic Income and Pastoralism. Basic Income pays gold -5% for
  happiness and crime, which the estimate does not count (happiness) or the AI cannot see (crime); `iAIWeight` 6 keeps it in
  the range of its live neighbours (Privatized 47, Socialized -80 in the same estimate). Pastoralism slows growth (+30%), a
  term the AI weighs heavily; it still rates above Smallholding (-15) and the default (-209), its only alternatives of the era.
  Rag-and-Bone Trade is new in this list and meant to be there: its weight of -4 (section 3.7) puts it at 55 for a
  ten-city Medieval empire, beside Landfills (52), and that is 5 under the bare 6 per city of an empty civic.

Information lines of the checker (for the reader):

```
{{VERIFY_INFO}}
```

The INFO lines also give, for each category, the anarchy weight the rule yields with the live counts behind it, the one
kept exception, and every AI weight of the table (section 3.7). As handed in, `iAIWeight` stood on the three civics whose
main point is a property (Poor Laws 3, Universal Basic Income 6, Open Learning 3); the others in the property list have
a small property line beside two or more lines the AI can see.

## 7. The AI estimate and what it changed

`compare_ti.py` rates every civic of a category for a made-up peaceful empire of the new civic's era (3 cities of size 5
in the Prehistoric era ... 20 of size 34 in the Information era), using the terms of section 4 (11). It leaves out
happiness, health, corporations, attitude and the leader's flavours, and it is arithmetic of mine, not a run: read it for
order of magnitude only. It is in section 11 under each category. What I changed because of it:

- The first Foreign Affairs draft had military production -5 to -15 on five peaceful stances. At 2.5 points per city per
  -10 that put them all below Isolation: no AI would ever have left the default except for Tribute, Balance of Power and
  Gunboat Diplomacy. The penalties are now -5 / -5 / -10 on three stances, Collective Security pays in captives instead
  (a tag the AI ignores), Marriage Alliances in gold, and Solar Compact went from HIGH to MEDIUM upkeep. All nine now rate
  at or above Isolation for their own era's empire, close together - so the leader's flavours (each stance carries one
  strong flavour, 5 to 8) and war decide: war weariness counts five times as much with a war plan, which moves an AI at
  war toward Collective Security, Balance of Power or Marriage Alliances and away from Treaty Diplomacy and Non-Alignment.
- Tribute's great-general line went from +10 to +5: that term is flat and large (about 6 points per percent for an army of
  18), and every early AI would have taken Tribute.
- Platform Economy (two trade routes, MEDIUM), Cooperatives (trade yields added), Letters of Credit (no maintenance
  penalty), Palace Economy (military production +10) and Grain Dole (growth -15) were raised until they rated within reach
  of a live neighbour.
- What it cannot fix: Specialized, Capitalist, Apprenticeship and Automated carry free specialists, which the AI values at
  12 per city each; Martial and Religious carry free experience and large commerce. No sidegrade without such a line will be
  the AI's choice in those categories while they are available. The new Workforce and Education civics are therefore mostly
  a human's choice (and an AI's when happiness, health or a leader's flavour tips it); Corvee Labor has its window between
  Brickmaking and Specialization.
- Near-equal civics and switching (trap 10): the three early Language civics and the Foreign Affairs stances rate close to
  one another. What separates them for a given AI is its leader's flavour, which does not change, and war, which changes
  rarely; none of them has a happiness or health line that moves from turn to turn except the palace happiness of Marriage
  Alliances. All Foreign Affairs civics but the default have anarchy weight 1, so the payback brake applies outside golden
  ages. Test G5 should still count switches in this category.
- After stage 1 in the real game nine AI weights were set from the bench's measurements and this arithmetic (section
  3.7). The estimate tables of section 11 show the batch with those weights.

## 8. Doubts, and what the game must show

These were my doubts when the batch was handed in, unloaded. Stage 1 in the real game (bench owner, 2026-11-14; as the
coordinator reported it to me, details in `bench\TAPESTRY_TESTS.md`) settled the first of them; "SETTLED" marks those.

1. SETTLED. A module `*_CIV4CivicOptionInfos.xml` had no live precedent (ENGINE_FACTS section 1). It loads: Foreign
   Affairs is category 15, Justice 16, and the Foreign Advisor shows the column titles "Frgn." and "Just.".
2. SETTLED. The default: every player holds Isolation.
3. Open (not in the report I was given). Attitude lines (G4): the leader hover should show the eleven reason texts with
   a signed number, e.g. `+2: "An attack on you is an attack on us"`. If `%D1_AttitudeChange` prints literally, the
   suffix must go (the live Monarchy line and the two live Garbage lines use exactly this form, so I expect it to work).
4. SETTLED for adopting and dropping: all 68 non-default new civics of batches TI and TV were adopted and dropped by
   script without drift (G3). That covers every kind of tag used here: property lines, `ImprovementYieldChanges`,
   `SpecialistValids`, `SpecialistExtraCommerces`, `BuildingHappinessChanges`, trade routes. The delay of finding 2
   (section 4) was not reported either way.
5. Pedia effect text of every civic with a building list (Corvee Labor, Palace Economy, Managed Currency, Cryptocurrency,
   Precision Farming, Rag-and-Bone Trade, Tablet Houses, Treaty Diplomacy): the named buildings must be the ones shown
   (trap 5). The checker resolves every name against the live XML, so a wrong target would mean a loader surprise.
6. Whether AIs adopt them (G5). I expected: Tribute widely and early; Treaty Diplomacy, Marriage Alliances by leaders with
   gold or culture flavour; Night Soil Collection and Rag-and-Bone Trade by nearly all (the AI cannot see disease); Poor
   Laws often; the Workforce and Education civics seldom. Stage 1 (61 turns from the Prehistoric era, six AI players):
   all six took Tribute (turns 18 to 23), Resident Aliens, Grain Dole and Rag-and-Bone Trade; two took Marriage
   Alliances, one Treaty Diplomacy, two Palace Economy, Commodity Money and Sacred Language, three Pastoralism (one
   dropped it a turn later), two Corvee Labor, one Night Soil Collection, one the Open-Field System; no Education civic.
   What followed from it is in section 3.7; the next stage measures the AI's choices again.
7. Balance in the player's megacity game is untested and partly untestable from here. The lines are percent points on
   stacks of several hundred, flat per-city amounts, or property points, so none can run away; `CapitalYieldModifiers`
   appears once, `iCivicPercentAnger` not at all. At that scale the Economy and Currency categories are decided by
   `iInflation` on the live civics, which no new civic may use.
8. Disease +2 per turn per city for an AI that cannot see it (Night Soil Collection): half of what the default
   Borderless adds. If the health of AI cities suffers visibly, lower it to +1.
9. History. The Civilopedia texts were written from memory and then checked claim by claim against sources (section 10
   says what the check changed). The Solar Compact text is about a future institution and says so; its legal basis (the
   treaties of 1959, 1967, 1979) is real.

## 9. For the coordinator

- **Category name: decided.** "Foreign Affairs" since 2026-11-14 (section 3.1); the other free names were "Foreign
  Relations", "Statecraft" and "Diplomatic Stance" ("Diplomacy" is taken by a technology and a concept). One line in
  `gen_ti.py` (`OPTION`). Column title for the Foreign Advisor patch: `TXT_KEY_CIVICOPTION_ABBR_HZ_FOREIGN` = "Frgn." (live
  titles: "Govt.", "Econ.", "Img.", "Garb." ...). It abbreviates "Foreign" and serves the new name as it served the old.
- **One popup per technology, and a new category takes it** (`CvTeam.cpp:5573-5601`: of all civics on the new technology the
  LAST one - highest category index, then highest civic index - is offered to the human). The two new categories get the
  highest indices (the module files load alphabetically, so Foreign Affairs is 15 and TV's Justice 16; the Foreign Advisor
  patch must add the column titles in that order). Consequences in this batch: on **Monarchy** the popup now offers
  Sovereignty (Power; never Monarchy itself) and will offer Marriage Alliances; on **Globalization** it now offers Skilled
  Workers and will offer Non-Alignment. Cosmetic - every civic stays available on the civics screen - and both were accepted
  by the coordinator on 2026-11-14. On **Chiefdom** nothing changes: Tribute was moved to Slavery for this reason (section
  3.1), and Slavery, which had no civic, now prompts for Tribute. No Justice civic shares a technology with a Foreign
  Affairs civic. Shared among new
  civics (batch TV as staged on 2026-11-14; the civic after the colon gets the popup): Citizenship (Grain Dole, Resident
  Aliens, TV's Oligarchy and Citizen Body: Resident Aliens), Bills of Exchange (Letters of Credit, TV's Merchant Republic:
  Letters of Credit), Distributed Ledgers (Universal Basic Income, Cryptocurrency: Cryptocurrency), Human Rights (Right of
  Asylum and three of TV: TV's Rehabilitative Justice), Hypertext (Remote Work, TV's Network Society: Remote Work),
  Reformation (Poor Laws, TV's Religious Toleration: Poor Laws). The other live technologies of this batch (Slavery,
  Imperialism, Mass Media, Minority Rights) carry no live civic, so nothing is displaced there.
- **Category sizes after this batch alone** (TV adds none to these nine): Economy 17, Welfare 16, Currency 16, Workforce 14,
  Education 18, Language 12, Immigration 12, Agriculture 15, Garbage 14, Foreign Affairs 10. Education reaches the 18 that the
  icon display fits on a 1,123-pixel screen.
- **Module civics are listed last in their category** (trap 11): Palace Economy will stand after Swarm Economics unless
  `CivicData.py` sorts by technology column.
- **The engine finding of section 4 (1)** concerns twelve live civics and any other batch that uses
  `SpecialistCommercePercentChanges`.
- **`iSharedCivicTradeRouteModifier`** (3.6) if a fourth line is wanted on the treaty stances.
- The art ids are `hz_civic_<name>` with `<name>` the Type's tail in lower case: `hz_civic_corvee`, `hz_civic_vernacular`,
  `hz_civic_open_fields`, `hz_civic_basic_income`, `hz_civic_night_soil`, `hz_civic_rag_and_bone` are shorter than the display names.
- Small difference to batch TV, harmless: this batch writes `<iAnarchyLength>0</iAnarchyLength>` in its default (as eleven
  of the fifteen live defaults do), TV's default leaves the tag out (as the other four do). Both read as 0. `_work\crosscheck_ti.py` finds no text key, display name or
  Type of this batch in any of the other staged batches.
- **After stage 1** (section 3.7). The validator's range for `iAIWeight` (2 to 10) predates the negative weights of the
  first pass: it warns six times for this batch until it admits them. In the five categories whose live civics switch
  free the new civics switch free too, by decision, so the AI's free switching there goes on (finding F4). Proposed and
  not done: smaller growth lines on Grain Dole and Settler Charters, great generals +5 on Balance of Power, no Granary
  line on Palace Economy - for the case that the next measurement shows the weights are not enough in small empires.
  Batch TV's civics have the same kinds of flat lines and flavours.
- **What the batch needs from outside itself.** The 32 `TECH_HZ_*` technologies it names are all defined in
  `content\r7\weave\out\Horizons_TX_CIV4TechInfos.xml` (141 Types; file of 2026-11-14 11:24, read with comments blanked);
  no staged batch folder holds a technology file. Installed without that file, 34 of the 41 civics would name technologies
  the game does not know. Everything else it names is live: buildings, unit combats, improvements, specialists, the Language
  and Garbage attitude texts. It names no Type of batch TV; its header and skeleton are the same as TV's two civic files.

## 10. Sources

{{SOURCES}}

## 11. Comparison tables

{{COMPARE}}

## 12. Round 11 language ladder (2026-11-28)

Decision 1 of `content\r11\DECISIONS_R11.md` (the player: "Let's bump the commerce/science a lot. At least +5/5 for
each baseline tech, more if you need for balance") makes every Language civic a clear step up from the one before it.
This batch's three Language civics changed their `CommerceModifiers` (gold / research / culture / espionage) and
nothing else: Sacred Language 0/3/5/0 -> 22/23/5/0, Vernacular Literature 1/2/5/0 -> 24/26/5/0, Multilingualism
4/4/8/0 -> 41/41/8/0. Their strategy texts no longer claim the old trade-off ("It earns no gold", "Gold and research
gain less than under interpreters / a world language"); the pedia texts are unchanged. Upkeep, AI weights (-7, -17;
calibrated in r7s6v against the OLD numbers - the AI now values these civics more), attitudes and the other effects
stay. Rule changes: `verify_ti.py` has a table `LANGUAGE_LADDER` with the three civics' full CommerceModifiers (a
different value is an ERROR) and exempts their gold and research from the whitelist's POS_MAX warning (5 / 7 / 10 by
era), which the ladder deliberately breaks; `selftest_ti.py` has one more case for it (51). `tools\hz_validate.py` (a
pack tool, not edited) now WARNs six times "above the sane 5 / 7 / 10" for these values: expected, accepted by the
decision. Run with `HZ_EXCLUDE=Horizons` (the batch is installed, so without it every Type and text key collides with
itself): verify_ti ERRORS 3 / WARNINGS 27 - the 3 errors are older than round 11 (the coordinator's AI weights of
2026-11-15 for Vernacular, Multilingualism and Pastoralism are not in `AI_WEIGHT`), and selftest's only failure is that
undamaged copy. The core rungs are set by `tools\language_ladder.py`; the whole ladder is printed by
`content\r11\research\language_ladder_check.py` (`LANGUAGE_LADDER.md`).
