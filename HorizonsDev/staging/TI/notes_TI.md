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
verify_ti: 41 civics (ECONOMY 3, WELFARE 4, CURRENCY 4, WORKFORCE 3, EDUCATION 4, LANGUAGE 3, IMMIGRATION 4, AGRICULTURE 4, GARBAGE 2, HZ_FOREIGN 10)
verify_ti: 136 text keys, 41 icon requests, option CIVICOPTION_HZ_FOREIGN; plan rows 41; plan technologies 141 (final 141)
verify_ti: live types checked against: building 5936, unit 2053, unitcombat 1068, specialist 39, improvement 265, feature 147, hurry 2, upkeep 4, property 7, civic 183, civicoption 15, specialbuilding 36, tech 944, flavor 8
verify_ti: ERRORS 0   WARNINGS 27   (INFO 41)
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

**Economy**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Palace Economy (Ancient, HZ_TOKENS_AND_SEALS) | MEDIUM, 1 | AI weight -4; Y 2/4/0; capital Y 5/5/0; capital C 3/0/3/0; military production +10%; build +20% Granary; distance maint +15; cities maint +5 | PRODUCTION 5 MILITARY 2 | Barter (Prehistoric), Trade (Ancient) / Guilds (Medieval) | production, arms and a strong capital instead of Trade's commerce and trade route; dear to hold when spread out |
| Cooperatives (Industrial, HZ_JACQUARD_LOOM) | MEDIUM, 1 | Y 4/3/2; trade Y 2/2/2; happy +1; health +1; education +2; corporation maint +25; distance maint +5; cities maint +5; gold hurry | GROWTH 4 PRODUCTION 2 | Mercantilism, Free Market (Renaissance) / Corporatism, Planned, Regulated (Atomic) | the first Industrial economy civic: happiness, health and schooling instead of Free Market's commerce and trade route |
| Platform Economy (Information, HZ_STREAMING_MEDIA) | MEDIUM, 1 | trade routes +2; Y 0/0/3; C 7/2/0/4; corporation maint -25; happy -1; gold hurry | GOLD 6 ESPIONAGE 2 | Regulated, Green (Atomic) / Post-Scarcity (Transhuman) | fills the empty Information step: gold, trade and data; nothing grown or built, unhappy gig work |

**Welfare**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Grain Dole (Classical, HZ_CITIZENSHIP) | MEDIUM, 0 | AI weight -3; largest cities happy +2; food to grow -15%; C -3/0/0/0 | GROWTH 5 | Charity (Ancient), Church, Public Works (Classical) / Philanthropic (Medieval) | the guide's own example: feeds and calms the largest cities, costs gold |
| Poor Laws (Renaissance, HZ_REFORMATION) | LOW, 0 | Y 0/2/0; crime -3; cities maint +10; AI weight +3 | PRODUCTION 3 | Philanthropic (Medieval) / Subsidized (Renaissance), Privatized (Industrial) | order and labour cheaply for the crown; every city pays (number-of-cities maintenance) |
| Friendly Societies (Renaissance, HZ_PROBABILITY) | LOW, 0 | health +1; C 3/0/0/0; happy +1 Tavern; happy +1 Pub; largest cities happy -1 | GOLD 3 GROWTH 2 | Philanthropic (Medieval), Subsidized (Renaissance) / Privatized, Socialized (Industrial) | self-funded insurance: health and thrift without state cost; leaves out the poorest (largest cities) |
| Universal Basic Income (Information, HZ_DISTRIBUTED_LEDGERS) | HIGH, 1 | happy +2; crime -5; C -5/0/3/0; AI weight +6 | CULTURE 3 GROWTH 3 | Privatized, Socialized (Industrial) / Eco-Friendly (Nanotech) | fills the Atomic-Information gap: happiness, order and culture bought with gold |

**Currency**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Commodity Money (Ancient, HZ_CARAVAN_TRADE) | LOW, 1 | Y 2/0/1; trade Y 2/0/2; pasture +0/+0/+1; nomadic herd +0/+0/+1; distance maint +10; cities maint +15 | GROWTH 3 GOLD 2 | Metals (Ancient) / Coinage (Classical) | a herders' and farmers' money beside Metals' miners' money: food and pasture wealth, dearer to administer |
| Letters of Credit (Medieval, HZ_BILLS_OF_EXCHANGE) | LOW, 1 | trade routes +1; foreign trade +15%; trade Y 0/0/5; C 4/0/0/0; war weariness +10%; gold hurry | GOLD 6 | Coinage (Classical), Certified (Medieval) / Paper Money (Renaissance) | the trader's medieval money: Certified gives yields and hurts foreign trade, this gives routes and foreign trade and fears war |
| Managed Currency (Renaissance, HZ_CENTRAL_BANKING) | MEDIUM, 1 | distance maint -10; cities maint -10; war weariness -10%; C 3/0/0/0; build +20% Bank; largest cities happy -1; gold hurry | GOLD 4 MILITARY 2 | Paper Money (Renaissance) / Gold Standard, Fiat Money (Renaissance), Credit (Atomic) | public credit: cheaper empire and lighter wars instead of the trade route and yields of Gold Standard and Fiat Money; panics in the big cities |
| Cryptocurrency (Information, HZ_DISTRIBUTED_LEDGERS) | LOW, 1 | trade routes +1; foreign trade +30%; Y 0/0/3; C -3/0/0/0; crime +5; build +20% Blockchain Financial Services | GOLD 4 SCIENCE 1 | Credit (Atomic), Digital (Information) / Post-Currency (Transhuman) | the mirror of Digital: cheap and borderless, but crime up (Digital: crime down), treasury down, no gold hurry |

**Workforce**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Corvee Labor (Ancient, HZ_BRICKMAKING) | LOW, 1 | workers +15%; Y 0/2/0; build +20% Earth Wall; build +20% Walls; build +20% High Walls; build +20% Irrigation Canals; build +20% Aqueduct; happy -1 | PRODUCTION 5 MILITARY 1 | Communal (Prehistoric) / Specialized (Ancient), Serfdom (Medieval) | the guide's own example: cheap public works and fast workers, unhappy people; no commerce, no free specialist |
| Eight-Hour Day (Industrial, HZ_STANDARD_TIME) | MEDIUM, 1 | happy +1; health +1; Y 0/3/0; C 0/0/2/0; workers -5%; unlimited scientist/engineer/merchant/doctor; happy +1 Theatre; happy +1 City Park; happy +1 Movie Theatre; happy -3 Worldview Slavery Active; happy +1 Effect Emancipation Proclamation | GROWTH 3 CULTURE 3 | Capitalist (Renaissance), Collectivist (Industrial) / Centralized (Industrial) | health, happiness and leisure instead of Collectivist's yields or Centralized's output; same unlimited specialists |
| Remote Work (Information, HZ_HYPERTEXT) | MEDIUM, 1 | AI weight +7; distance maint -10; Y 0/0/3; C 2/4/-2/0; air pollution -5; unlimited scientist/engineer/merchant/doctor; happy -3 Worldview Slavery Active; happy +1 Effect Emancipation Proclamation | SCIENCE 4 GOLD 2 | Collectivist, Centralized (Industrial) / Automated (Nanotech) | fills the Atomic-Information gap: distance matters less, research and clean air; no production, weaker city culture |

**Education**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Tablet Houses (Ancient, HZ_SCRIBAL_SCHOOLS) | LOW, 0 | C 5/2/0/2; cities maint -10; distance maint -5; education +2; build +20% School Of Scribes; great people -5% | GOLD 4 SCIENCE 2 | Oral Tradition (Prehistoric), Written Tradition (Ancient) / Martial (Classical) | the administrator's schooling: gold and cheap government for many cities; Written Tradition keeps learning, culture and yields |
| Liberal Arts (Classical, HZ_ACADEMIES) | MEDIUM, 0 | great people +20%; C 0/5/5/0; unlimited artist/scientist; education +5; military production -5% | CULTURE 5 SCIENCE 3 | Written Tradition (Ancient), Martial (Classical) / Religious, Apprenticeship (Medieval) | the peaceful answer to Martial: great people, research and culture, none of Martial's yields and soldiers |
| Academic Freedom (Industrial, HZ_RESEARCH_UNIVERSITIES) | MEDIUM, 0 | C 0/7/2/-3; great people +10%; per specialist C 0/1/0/0; education +5; war weariness +10% | SCIENCE 7 | Corporate (Renaissance) / Compulsory (Industrial), Propaganda (Atomic) | research at the top instead of Compulsory's broad yields; pays for it in secrecy and war support |
| Open Learning (Information, HZ_OPEN_KNOWLEDGE) | LOW, 0 | education +10; C -2/4/2/0; great people +5%; AI weight +6 | SCIENCE 5 CULTURE 2 | Propaganda (Atomic), Online (Information) / Fast (Nanotech) | wide and cheap beside Online's deep and dear: most education per coin, less research, no gold |

**Language**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Sacred Language (Classical, HZ_THE_CODEX) | LOW, 0 | C 0/3/5/0; state-religion happy +1; state-religion great people +10%; same-civic attitude +1; attitudes: the live Language block | RELIGION 5 CULTURE 3 | Trade Language, Interpreters (Ancient) / Codified (Industrial) | fills the long gap after Interpreters: culture, research and state religion instead of Interpreters' even commerce |
| Vernacular Literature (Medieval, HZ_WOODBLOCK_PRINTING) | LOW, 0 | C 1/2/5/0; happy +1; great people +5%; education +3; attitudes: the live Language block | CULTURE 6 GROWTH 1 | Interpreters (Ancient) / Codified (Industrial) | the popular answer to Sacred Language: culture, happiness and schooling for the many, less for scholars and traders |
| Multilingualism (Atomic, MINORITY_RIGHTS) | MEDIUM, 0 | C 4/4/8/0; happy +2; foreign trade +15%; cities maint +5; attitudes: the live Language block | CULTURE 5 GROWTH 2 | Codified (Industrial), World Language (Atomic) / Universal Translator (Nanotech) | the opposite of World Language: content minorities, culture and foreign trade instead of the highest commerce |

**Immigration**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Resident Aliens (Classical, HZ_CITIZENSHIP) | LOW, 0 | AI weight -1; C 4/0/0/0; Y 0/3/0; unlimited merchant; crime +2; disease +2 | GOLD 4 PRODUCTION 2 | Open Borders, Closed Borders (Classical) / Secured Borders (Industrial) | the middle road between Open and Closed Borders: taxes and craftsmen, half the crime and disease, no trade routes |
| Settler Charters (Renaissance, HZ_FULL_RIGGED_SHIPS) | MEDIUM, 0 | train +20% settler; distance maint -10; food to grow -10%; C -2/0/0/0 | GROWTH 6 | Open Borders, Closed Borders (Classical) / Secured Borders (Industrial) | fills the Medieval-Renaissance gap: the coloniser's choice (settlers, distance, growth); gold goes to the proprietors |
| Guest Workers (Atomic, HZ_CONTAINERIZATION) | MEDIUM, 0 | Y 0/6/0; workers +15%; food to grow -10%; happy -1; crime +3 | PRODUCTION 6 GROWTH 2 | Secured Borders (Industrial) / Skilled Workers (Atomic) | raw production and growth now, unrest later; Skilled Workers gives all-round yields, order and slower growth |
| Right of Asylum (Atomic, HZ_HUMAN_RIGHTS) | HIGH, 0 | great people +15%; C -2/3/6/0; food to grow -15% | CULTURE 4 SCIENCE 2 GROWTH 2 | Secured Borders (Industrial), Skilled Workers (Atomic) / Virtual Citizenship (Nanotech) | people, talent and culture instead of Skilled Workers' yields; costs gold and high upkeep |

**Agriculture**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Pastoralism (Ancient, HZ_DAIRYING) | LOW, 1 | pasture +1/+0/+1; nomadic herd +1/+0/+1; health +1; train +20% mounted; food to grow +30% | MILITARY 3 GROWTH 2 | Smallholding (Ancient) / Agricultural Guilds (Medieval) | the herders' alternative to Smallholding: rich pastures, health and horsemen, even slower growth |
| Open-Field System (Medieval, HZ_HORSE_COLLAR) | LOW, 1 | farm +1/+0/+0; Y 2/0/0; C 0/-2/0/0; improvement growth -5% | GROWTH 6 | Smallholding (Ancient), Agricultural Guilds (Medieval) / Private Owned (Renaissance) | food from every farm instead of Agricultural Guilds' commerce and trade; slow to change |
| Improving Landlords (Renaissance, HZ_SELECTIVE_BREEDING) | MEDIUM, 1 | Y 5/3/2; pasture +1/+0/+1; improvement growth +15%; food to grow -10%; happy -1 | GROWTH 4 GOLD 2 PRODUCTION 1 | Agricultural Guilds (Medieval) / Private Owned, Incentivized (Renaissance) | stock, enclosure and faster improvements with unhappy commoners; Private Owned is the contented, commercial version |
| Precision Farming (Information, HZ_PRECISION_AGRICULTURE) | HIGH, 1 | Y 4/0/2; farm +1/+0/+0; vertical farm +1/+0/+0; water pollution -8; build +20% Precision Farm; cities maint +5 | GROWTH 5 SCIENCE 2 | State Owned, Organic Farming (Atomic) / Lab Grown Food (Nanotech) | fills the Information step: output and clean water from data; none of Organic Farming's health and happiness |

**Garbage**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Night Soil Collection (Ancient, HZ_TERRACE_FARMING) | LOW, 0 | Y 2/0/0; water pollution -2; disease +2; attitudes: the live Garbage block | GROWTH 4 | Burn Garbage (Prehistoric), Waste to Sea (Ancient) / Landfills (Classical) | the only early disposal that gives something back (food, clean water); its price is disease |
| Rag-and-Bone Trade (Medieval, HZ_SPINNING_WHEEL) | LOW, 0 | AI weight -4; Y 0/2/0; C 2/0/0/0; build +20% Paper Maker; build +20% Soap Maker; disease +1; attitudes: the live Garbage block | PRODUCTION 3 GOLD 2 | Landfills (Classical) / Waste Exportation, Waste Importation (Renaissance) | fills the Medieval gap: waste as raw material (production, gold, paper and soap); a little disease |

**Foreign Affairs (New)**

| Civic (era, technology) | Upkeep, anarchy | Effects | Flavours | Placed between (live) | The idea in one line |
|---|---|---|---|---|---|
| Isolation (Prehistoric, NONE) | -, 0 | (none) | - | (default of the new category) | the default: no tag at all, as the engine rules for a new category demand |
| Tribute (Prehistoric, SLAVERY) | LOW, 1 | AI weight -3; great generals +5%; military production +5%; C 1/0/0/0; capital C 3/0/0/0; capture chance +10%; foreign trade -15%; same-civic attitude -1 | MILITARY 6 GOLD 2 | (none; first step above the default) | the early conqueror's stance: generals, arms, captives and capital gold; poor foreign trade |
| Marriage Alliances (Ancient, MONARCHY) | LOW, 1 | war weariness -20%; C -1/0/3/1; happy +1 Palace; attitude +2 Marriage Alliances | CULTURE 5 RELIGION 2 | (none; with Treaty Diplomacy the Ancient pair) | the dynast's peace: low war weariness, court culture, kin among rulers; dowries cost gold |
| Treaty Diplomacy (Ancient, HZ_TREATIES) | MEDIUM, 1 | trade routes +1; foreign trade +10%; build +20% Ambassadors House; war weariness +10%; attitude +1 Treaty Diplomacy, +1 Soft Power, -1 Tribute, -1 Gunboat Diplomacy | GOLD 5 GROWTH 2 | (none; with Marriage Alliances the Ancient pair) | the early trader's stance: a trade route and foreign trade; a peace-minded people (war weariness up) |
| Balance of Power (Renaissance, HZ_LAW_OF_NATIONS) | HIGH, 1 | AI weight -2; C 0/0/0/5; great generals +10%; military production +5%; war weariness -10%; foreign trade -10%; attitude -1 Tribute, -1 Gunboat Diplomacy | ESPIONAGE 6 MILITARY 3 | (none; the only Renaissance stance) | the small state among big ones: spies, generals and steady nerves; dear, and bad for foreign trade |
| Gunboat Diplomacy (Industrial, IMPERIALISM) | HIGH, 1 | trade routes +1; foreign trade +20%; train +20% steam ships; train +20% diesel ships; military production +10%; war weariness +10%; attitude -1 Isolation, -1 Gunboat Diplomacy | MILITARY 7 GOLD 3 | (none; with Collective Security the Industrial pair) | the naval empire's stance: forced trade and fleets; war weariness, and five other stances resent it |
| Collective Security (Industrial, HZ_HUMANITARIAN_LAW) | MEDIUM, 1 | free military upkeep +30 per 100 pop; XP in own borders +25%; war weariness -20%; capture resistance +15%; capture chance -15%; attitude +2 Collective Security, +1 Soft Power, -2 Tribute, -2 Gunboat Diplomacy | GROWTH 4 PRODUCTION 2 | (none; with Gunboat Diplomacy the Industrial pair) | the defender's stance: cheap standing forces, good home defence, steady morale; no captives, nothing for an attacker |
| Non-Alignment (Atomic, GLOBALIZATION) | LOW, 1 | trade routes +1; foreign trade +15%; C 4/0/0/0; war weariness +15%; military production -5%; attitude +1 Non Alignment, +1 Soft Power, -1 Gunboat Diplomacy | GOLD 5 GROWTH 2 | (none; with Soft Power the Atomic pair) | the trader's modern stance: route, foreign trade and gold for little upkeep; no arms, no stomach for war |
| Soft Power (Atomic, MASS_MEDIA) | MEDIUM, 1 | C 3/3/8/-5; great people +15%; foreign trade +10%; military production -5%; attitude +1 Soft Power, -1 Isolation | CULTURE 8 GOLD 1 | (none; with Non-Alignment the Atomic pair) | the culture power's stance: culture, great people and admirers; few secrets, slow arms |
| Solar Compact (Information, HZ_SPACE_LAW) | MEDIUM, 1 | AI weight +2; distance maint -15; cities maint -15; trade routes +1; C 0/5/0/0; military production -10%; attitude +2 Solar Compact, +1 Soft Power, -1 Tribute, -1 Gunboat Diplomacy | SCIENCE 6 GROWTH 3 | (none; the last stance) | the space power's stance: cheap far-flung empire, trade and science; settlements disarmed |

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
WARN   CIVIC_HZ_PLATFORM_ECONOMY          Upkeep MEDIUM is unusual for the Information era (whitelist band EXTREME/HIGH, most common HIGH)
WARN   CIVIC_HZ_POOR_LAWS                 Upkeep LOW is unusual for the Renaissance era (whitelist band HIGH/MEDIUM, most common HIGH/MEDIUM)
WARN   CIVIC_HZ_FRIENDLY_SOCIETIES        Upkeep LOW is unusual for the Renaissance era (whitelist band HIGH/MEDIUM, most common HIGH/MEDIUM)
WARN   CIVIC_HZ_CRYPTOCURRENCY            Upkeep LOW is unusual for the Information era (whitelist band EXTREME/HIGH, most common HIGH)
WARN   CIVIC_HZ_CRYPTOCURRENCY            PROPERTY_CRIME +5 per turn is outside the whitelist's -25..-2 for the Information era
WARN   CIVIC_HZ_EIGHT_HOUR_DAY            iWorkerSpeedModifier -5 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_REMOTE_WORK               Upkeep MEDIUM is unusual for the Information era (whitelist band EXTREME/HIGH, most common HIGH)
WARN   CIVIC_HZ_TABLET_HOUSES             iGreatPeopleRateModifier -5 is outside the whitelist's sane range +5..+25
WARN   CIVIC_HZ_LIBERAL_ARTS              iMilitaryProductionModifier -5 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_OPEN_LEARNING             Upkeep LOW is unusual for the Information era (whitelist band EXTREME/HIGH, most common HIGH)
WARN   CIVIC_HZ_RESIDENT_ALIENS           PROPERTY_CRIME +2 per turn is outside the whitelist's -10..-2 for the Classical era
WARN   CIVIC_HZ_RESIDENT_ALIENS           PROPERTY_DISEASE +2 per turn is outside the whitelist's -4..-2 for the Classical era
WARN   CIVIC_HZ_GUEST_WORKERS             PROPERTY_CRIME +3 per turn is outside the whitelist's -25..-2 for the Atomic era
WARN   CIVIC_HZ_OPEN_FIELDS               iImprovementUpgradeRateModifier -5 is outside the whitelist's sane range +3..+20
WARN   CIVIC_HZ_NIGHT_SOIL                PROPERTY_WATER_POLLUTION -2 per turn is outside the whitelist's +2..+5 for the Ancient era
WARN   CIVIC_HZ_NIGHT_SOIL                PROPERTY_DISEASE +2 per turn is outside the whitelist's -4..-2 for the Ancient era
WARN   CIVIC_HZ_RAG_AND_BONE              PROPERTY_DISEASE +1 per turn is outside the whitelist's -4..-2 for the Medieval era
WARN   CIVIC_HZ_TRIBUTE                   iForeignTradeRouteModifier -15 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_BALANCE_OF_POWER          iForeignTradeRouteModifier -10 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_NON_ALIGNMENT             Upkeep LOW is unusual for the Atomic era (whitelist band EXTREME/HIGH, most common HIGH/MEDIUM)
WARN   CIVIC_HZ_NON_ALIGNMENT             iMilitaryProductionModifier -5 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_SOFT_POWER                iMilitaryProductionModifier -5 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_SOLAR_COMPACT             Upkeep MEDIUM is unusual for the Information era (whitelist band EXTREME/HIGH, most common HIGH)
WARN   CIVIC_HZ_SOLAR_COMPACT             iMilitaryProductionModifier -10 is outside the whitelist's sane range +5..+20
WARN   CIVIC_HZ_BASIC_INCOME              my AI estimate (79) is below an empty civic's (120) for a peaceful Information-era empire
WARN   CIVIC_HZ_PASTORALISM               my AI estimate (16) is below an empty civic's (36) for a peaceful Ancient-era empire
WARN   CIVIC_HZ_RAG_AND_BONE              my AI estimate (55) is below an empty civic's (60) for a peaceful Medieval-era empire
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
INFO   CIVIC_HZ_PALACE_ECONOMY            iAIWeight -4 (weight table of 2026-11-14: an early civic the AI overrated)
INFO   CIVIC_HZ_GRAIN_DOLE                iAIWeight -3 (weight table of 2026-11-14: an early civic the AI overrated)
INFO   CIVIC_HZ_POOR_LAWS                 iAIWeight +3 (weight table of 2026-11-14: the AI cannot see its main line or rated it low)
INFO   CIVIC_HZ_BASIC_INCOME              iAIWeight +6 (weight table of 2026-11-14: the AI cannot see its main line or rated it low)
INFO   CIVIC_HZ_REMOTE_WORK               iAIWeight +7 (weight table of 2026-11-14: the AI cannot see its main line or rated it low)
INFO   CIVIC_HZ_OPEN_LEARNING             iAIWeight +6 (weight table of 2026-11-14: the AI cannot see its main line or rated it low)
INFO   CIVIC_HZ_RESIDENT_ALIENS           iAIWeight -1 (weight table of 2026-11-14: an early civic the AI overrated)
INFO   CIVIC_HZ_RAG_AND_BONE              iAIWeight -4 (weight table of 2026-11-14: an early civic the AI overrated)
INFO   CIVIC_HZ_TRIBUTE                   iAIWeight -3 (weight table of 2026-11-14: an early civic the AI overrated)
INFO   CIVIC_HZ_BALANCE_OF_POWER          iAIWeight -2 (weight table of 2026-11-14: an early civic the AI overrated)
INFO   CIVIC_HZ_SOLAR_COMPACT             iAIWeight +2 (weight table of 2026-11-14: the AI cannot see its main line or rated it low)
INFO   CIVICOPTION_AGRICULTURE            anarchy weight of a new civic: 1 (live non-default civics: 1 x weight 0, 9 x weight 1)
INFO   CIVICOPTION_CURRENCY               anarchy weight of a new civic: 1 (live non-default civics: 1 x weight 0, 8 x weight 1, 1 x weight 2, 1 x weight 4)
INFO   CIVICOPTION_ECONOMY                anarchy weight of a new civic: 1 (live non-default civics: 2 x weight 0, 7 x weight 1, 4 x weight 2)
INFO   CIVICOPTION_EDUCATION              anarchy weight of a new civic: 0 (live non-default civics: 12 x weight 0, 1 x weight 1)
INFO   CIVICOPTION_GARBAGE                anarchy weight of a new civic: 0 (live non-default civics: 10 x weight 0, 1 x weight 1)
INFO   CIVICOPTION_HZ_FOREIGN             anarchy weight of a new civic: 1 (live non-default civics: none, a new category)
INFO   CIVICOPTION_IMMIGRATION            anarchy weight of a new civic: 0 (live non-default civics: 7 x weight 0)
INFO   CIVICOPTION_LANGUAGE               anarchy weight of a new civic: 0 (live non-default civics: 8 x weight 0)
INFO   CIVICOPTION_WELFARE                anarchy weight of a new civic: 0 (live non-default civics: 6 x weight 0, 2 x weight 1, 1 x weight 2, 2 x weight 3)
INFO   CIVIC_HZ_BASIC_INCOME              iAnarchyLength 1 kept as handed in (the category's rule gives 0; its live neighbours of the era have a weight)
INFO   CIVICOPTION_WORKFORCE              anarchy weight of a new civic: 1 (live non-default civics: 1 x weight 0, 6 x weight 1, 1 x weight 2, 2 x weight 3)
INFO   CIVIC_HZ_COOPERATIVES              property gain the AI cannot see: education +2; iAIWeight 0
INFO   CIVIC_HZ_COOPERATIVES              Revolution-only tags (inert without that game option): iRevIdxNational, iRevIdxSwitchTo
INFO   CIVIC_HZ_GRAIN_DOLE                Revolution-only tags (inert without that game option): iRevIdxLocal, iRevIdxSwitchTo
INFO   CIVIC_HZ_POOR_LAWS                 property gain the AI cannot see: crime -3; iAIWeight 3
INFO   CIVIC_HZ_POOR_LAWS                 Revolution-only tags (inert without that game option): iRevIdxLocal
INFO   CIVIC_HZ_FRIENDLY_SOCIETIES        Revolution-only tags (inert without that game option): iRevIdxLocal
INFO   CIVIC_HZ_BASIC_INCOME              property gain the AI cannot see: crime -5; iAIWeight 6
INFO   CIVIC_HZ_BASIC_INCOME              Revolution-only tags (inert without that game option): iRevIdxLocal, iRevIdxNational, iRevIdxSwitchTo
INFO   CIVIC_HZ_CORVEE                    Revolution-only tags (inert without that game option): iRevIdxLocal, iRevLaborFreedom
INFO   CIVIC_HZ_EIGHT_HOUR_DAY            Revolution-only tags (inert without that game option): iRevIdxNational, iRevLaborFreedom
INFO   CIVIC_HZ_REMOTE_WORK               property gain the AI cannot see: air_pollution -5; iAIWeight 7
INFO   CIVIC_HZ_REMOTE_WORK               Revolution-only tags (inert without that game option): iRevLaborFreedom
INFO   CIVIC_HZ_TABLET_HOUSES             property gain the AI cannot see: education +2; iAIWeight 0
INFO   CIVIC_HZ_LIBERAL_ARTS              property gain the AI cannot see: education +5; iAIWeight 0
INFO   CIVIC_HZ_ACADEMIC_FREEDOM          property gain the AI cannot see: education +5; iAIWeight 0
INFO   CIVIC_HZ_OPEN_LEARNING             property gain the AI cannot see: education +10; iAIWeight 6
INFO   CIVIC_HZ_VERNACULAR                property gain the AI cannot see: education +3; iAIWeight 0
INFO   CIVIC_HZ_PRECISION_FARMING         property gain the AI cannot see: water_pollution -8; iAIWeight 0
INFO   CIVIC_HZ_NIGHT_SOIL                property gain the AI cannot see: water_pollution -2; iAIWeight 0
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

The 41 Civilopedia texts were written from memory and then checked claim by claim (every date, number, name and
attributed statement) by an independent fact-check run that opened sources on the web (encyclopedia articles in several
languages, Hansard, the US Bureau of Labor Statistics, NATO, UN and EU pages, primary texts on Wikisource, one paper by
E. Robson). It found 6 errors and 16 doubtful wordings; all 22 are corrected in the delivered text:

| Civic | Was | Now | Source of the correction |
|---|---|---|---|
| Isolation | Dutch confined "between 1633 and 1639" | "between 1633 and 1641" (the move to Dejima was in 1641) | en.wikipedia.org/wiki/Dejima |
| Corvee Labor | French royal corvee "until the Revolution swept it away" | "until it was commuted to a tax in 1787" (ordinance of 27 June 1787) | fr.wikipedia.org/wiki/Corvee_royale |
| Corvee Labor | Sui Grand Canal "after 605" | "from 605" | Zizhi Tongjian ch. 180 |
| Open Learning | "enrolled its first 25,000 students" | "took in its first students, some 24,000 of them" (25,000 places offered; 24,122 provisional registrations) | Hansard, written answers 15 Nov 1972; open.ac.uk digital archive |
| Open Learning | "Fewer than one in ten" finish a course | "Typically fewer than one in ten" | - |
| Universal Basic Income | Paine: "a tax on inherited land" | "a tax on inheritances" (personal as well as landed property) | Agrarian Justice (Wikisource) |
| Gunboat Diplomacy | blockade of Greece "to collect the claims of one British subject" | "chiefly over the claims of one British subject" | en.wikipedia.org/wiki/Don_Pacifico_affair |
| Tablet Houses | house at Nippur "abandoned around 1740 BC ... 1,400 pieces" | "used as a school in the 1740s BC ... 1,400 fragments" | E. Robson, "The Clay Tablet Book in Sumer, Assyria, and Babylonia" (UCL Discovery 1476493) |
| Non-Alignment | "now counts 120 members" | "about 120" (South Sudan joined in January 2024) | New Vision 17 Jan 2024; nam.go.ug |
| Non-Alignment | Bandung "declared that they would not be drawn into the quarrel" | "adopted ten principles of peaceful coexistence, a first step toward standing apart" | en.wikipedia.org/wiki/Bandung_Conference |
| Rag-and-Bone Trade | Poubelle's bins "in 1884"; "governments forbade" rag exports | "in 1883 and 1884" (orders of 24 Nov 1883 and 7 Mar 1884); "several governments" | fr.wikipedia.org/wiki/Eugene_Poubelle |
| Resident Aliens | "A census of 317 BC"; "the shield factory of Cephalus" | "A census taken under Demetrius of Phalerum, about 317 BC"; "the shield workshop of the family of Cephalus" | Athenaeus 6.272c; Lysias 12 |
| Grain Dole | Constantinople's dole "until the loss of Egypt in 618" | "until 618, when the Persian invasion of Egypt cut off its grain" | Chronicon Paschale s.a. 618 |
| Vernacular Literature | Luther's New Testament "sold out within weeks" | "within three months" (second edition December 1522) | de.wikipedia.org/wiki/Septembertestament |
| Precision Farming | after May 2000 tractors steer "to within a few centimetres" | metres from the open signal, centimetres "with ground correction signals" | en.wikipedia.org/wiki/Global_Positioning_System |
| Balance of Power | Utrecht: "a just balance of power" | "an equal balance of power" (the English text, article II) | Treaty of Utrecht between Spain and Great Britain (Wikisource) |
| Open-Field System | "from about the eighth century" | "from the early Middle Ages" | - |
| Tribute | "shows Jehu of Israel on his knees"; "first assessed at 460 talents" | "Jehu of Israel, or his envoy"; "first assessed, Thucydides says, at 460 talents" | CDLI on the Black Obelisk; Thucydides 1.96 |
| Night Soil Collection | paid "the city of Shanghai" | paid "Shanghai's foreign settlement" | F. H. King, Farmers of Forty Centuries (1911), ch. 9 |
| Cooperatives | "twenty-eight working men ... and candles" | "a society of working men ... twenty-eight by tradition"; candles dropped | en.wikipedia.org/wiki/Rochdale_Society_of_Equitable_Pioneers |
| Poor Laws | opening implied that Ypres and Vives followed from closed monasteries | "towns of both confessions"; the monasteries named for England only | - |
| Settler Charters | Madeira "in the 1440s" | "from 1440" | - |

Details the check could not open a source for (they match the standard references below and are kept): the Laws of
Eshnunna line (1 kor of barley for 1 shekel of silver), the eleventh-century Geniza suftajas, Ypres 1525, the rag export
bans, the licensed chiffonniers of Paris, Bakewell's ram-letting, and the home-terminal figures of 1979 and 1983 (known
only through secondary reports). After the check no Civilopedia text was changed except to apply these corrections; the
corrected sentences follow the checker's wording and were not checked a second time. Strategy texts carry no history.

Main sources per civic (primary documents first):

- Palace Economy: M. Ventris and J. Chadwick, Documents in Mycenaean Greek (1956); the Ur III ration lists (I. J. Gelb, "The Ancient Mesopotamian Ration System", JNES 24, 1965); K. Polanyi on redistribution.
- Cooperatives: G. J. Holyoake, Self-Help by the People: the History of the Rochdale Pioneers (1858); the Rochdale rules of 1844.
- Platform Economy: Regulation (EU) 2022/1925 (Digital Markets Act); the literature on two-sided markets from 2003.
- Grain Dole: Suetonius, Divus Julius 41; Res Gestae 15; G. Rickman, The Corn Supply of Ancient Rome (1980).
- Poor Laws: 43 Eliz. I c. 2 (1601); 14 Car. II c. 12 (1662); the Leisnig chest ordinance (1523); J. L. Vives, De subventione pauperum (1526); P. Slack, The English Poor Law 1531-1782 (1990).
- Friendly Societies: 33 Geo. III c. 54 (Rose's Act, 1793); the poor returns of 1803; Royal Commission on Friendly Societies (1871-74); P. Gosden, The Friendly Societies in England 1815-1875 (1961).
- Universal Basic Income: T. Paine, Agrarian Justice (1797); E. Forget, "The Town with No Poverty" (2011) on Mincome; the report of the Finnish experiment (Kela, 2020); Alaska Permanent Fund Corporation.
- Commodity Money: Laws of Eshnunna 1 (M. Roth, Law Collections from Mesopotamia and Asia Minor, 1995); Iliad 6.234-236; J. Hogendorn and M. Johnson, The Shell Money of the Slave Trade (1986).
- Letters of Credit: S. D. Goitein, A Mediterranean Society, vol. 1 (1967); R. de Roover, The Rise and Decline of the Medici Bank (1963).
- Managed Currency: W. Bagehot, Lombard Street (1873); Bank of England Act 1694; S. Quinn and W. Roberds on the Bank of Amsterdam; Sveriges Riksbank's own history.
- Cryptocurrency: S. Nakamoto, "Bitcoin: A Peer-to-Peer Electronic Cash System" (2008); El Salvador's Bitcoin Law (2021) and its reform of January 2025; the Cambridge Bitcoin Electricity Consumption Index.
- Corvee Labor: P. Tallet, Les papyrus de la mer Rouge I: le journal de Merer (2017); Hanshu on labour service; Zizhi Tongjian 180.
- Eight-Hour Day: ILO Convention No. 1, Hours of Work (Industry), 1919; the Melbourne stonemasons' march of 21 April 1856; Ford Motor Company's announcement of 5 January 1914.
- Remote Work: J. Nilles and others, The Telecommunications-Transportation Tradeoff (1976); US Bureau of Labor Statistics, Current Population Survey supplement, May 2020 (35.4 percent).
- Tablet Houses: E. Robson, "The tablet house: a scribal school in Old Babylonian Nippur" (2001); S. N. Kramer, "Schooldays" (1949); the Satire of the Trades (M. Lichtheim, Ancient Egyptian Literature I).
- Liberal Arts: Martianus Capella, De nuptiis; Cassiodorus, Institutiones; H. I. Marrou, A History of Education in Antiquity (1948).
- Academic Freedom: W. von Humboldt's memorandum on the higher scientific institutions in Berlin (1809-10); AAUP, Declaration of Principles (1915) and Statement of Principles (1940).
- Open Learning: the Open University's charter (1969); MIT's announcement of 4 April 2001; UNESCO forum of July 2002; the published figures of the 2011 Stanford course.
- Sacred Language: S. Pollock, The Language of the Gods in the World of Men (2006); Newton, Principia (1687).
- Vernacular Literature: Dante, De vulgari eloquentia; Hunminjeongeum Haerye (1446); the September Testament (1522).
- Multilingualism: Swiss Federal Constitution of 1848, article 109; Official Languages Act (Canada, 1969); Constitution of India, Eighth Schedule; Constitution of South Africa (1996), section 6; EEC Council Regulation No 1 (1958).
- Resident Aliens: D. Whitehead, The Ideology of the Athenian Metic (1977); Lysias 12; Xenophon, Poroi 2; Athenaeus 6.272c.
- Settler Charters: First Charter of Virginia (1606); the Virginia Company's instructions of 1618 (headrights); Charter of Freedoms and Exemptions (1629).
- Guest Workers: the German-Italian recruitment agreement of 20 December 1955; the recruitment stop of 23 November 1973; M. Frisch, foreword to A. J. Seiler, Siamo italiani (1965); the Bracero agreement of 1942.
- Right of Asylum: Convention relating to the Status of Refugees (1951), article 33, and Protocol (1967); Universal Declaration of Human Rights, article 14; Edict of Potsdam (1685).
- Pastoralism: A. Sherratt, "Plough and pastoralism" (1981); M. Salque and others, Nature 493 (2013); D. Anthony, The Horse, the Wheel and Language (2007).
- Open-Field System: C. S. and C. S. Orwin, The Open Fields (1938).
- Improving Landlords: UK Parliament, "Enclosing the land"; M. Overton, Agricultural Revolution in England (1996).
- Precision Farming: the White House statement of 1 May 2000 on selective availability; USDA Economic Research Service reports on precision agriculture.
- Night Soil Collection: F. H. King, Farmers of Forty Centuries (1911); S. Hanley, Everyday Things in Premodern Japan (1997).
- Rag-and-Bone Trade: H. Mayhew, London Labour and the London Poor (1851), vol. 2; Poubelle's orders of 1883 and 1884.
- Isolation: the Tokugawa edicts of 1633-1639; Ming Taizu's sea ban (1371); Plutarch, Lycurgus 27.
- Tribute: the Black Obelisk (British Museum); Thucydides 1.96; Anglo-Saxon Chronicle s.a. 991; Codex Mendoza.
- Marriage Alliances: Amarna letters EA 1-4 and 19-29 (W. Moran, 1992); the Marriage Stela of Ramesses II; Shiji 110.
- Treaty Diplomacy: the Ebla treaty with Abarsal (TM.75.G.2420); the Egyptian-Hittite treaty (Karnak; tablets from Hattusa).
- Balance of Power: Peace of Lodi (1454); Treaty of Utrecht between Great Britain and Spain (1713), article II; G. Mattingly, Renaissance Diplomacy (1955).
- Gunboat Diplomacy: Narrative of the Expedition of an American Squadron to the China Seas and Japan (1856); Treaty of Nanjing (1842); J. Cable, Gunboat Diplomacy (1971).
- Collective Security: Covenant of the League of Nations, articles 10 and 16; UN Charter, chapter VII; North Atlantic Treaty, article 5.
- Non-Alignment: Final Communique of the Asian-African Conference (Bandung, 1955); Belgrade Declaration (1961).
- Soft Power: J. Nye, Bound to Lead (1990).
- Solar Compact: Outer Space Treaty (1967), articles I, II, IV, VII; Moon Agreement (1979), article 11; Antarctic Treaty (1959). The institution itself is a projection and the text says so.

No quotation is given as a quotation except three short formulas whose wording is standard: Robert Owen's eight-hour
slogan (1817), the Habsburg saying (given as "it was said", author unknown), and the paraphrased clauses of Article 5 and
of the Refugee Convention. Max Frisch's remark is paraphrased, not quoted.

## 11. Comparison tables

Generated by `_work\compare_ti.py` from the live civic file and the staged `Horizons_TI_CIV4CivicInfos.xml`. Old-tree grid columns (x) are
shown for live technologies; a new technology shows its column in the widened tree where `TECH_PLAN_R7.tsv` has it,
otherwise `x?`. Effects: Y = yield modifiers food/production/commerce, C = commerce modifiers
gold/research/culture/espionage, dist / cities = maintenance modifiers (+ is a cost). Revolution-only tags and
flavours are left out. **Bold** rows are the new civics.

### Economy

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Communalism | none (default) | -, 0 | cities +10; other +1; health -1; routes -1; NO foreign trade; no corporations; trade Y 2/0/0; C -5/0/1/-5; capital C -5/0/1/-5; cottage +0/+0/-1; hamlet +0/+0/-1; village +0/+0/-1; town +0/+0/-1; submerged town +0/+0/-1; suburbs +0/+0/-1 |
| Subsistence | TRACKING (Prehistoric, x8) | -, 0 | cities +10; other +1; corp +25; Y 2/1/0; trade Y 2/0/2; C -1/1/0/0; capital C -1/1/0/0 |
| Barter | BARTER (Prehistoric, x11) | -, 0 | cities +7; other +1; corp +33; Y 3/3/1; trade Y 2/2/2; C 1/2/2/0; capital C 1/2/2/0 |
| Trade | TRADE (Ancient, x25) | LOW, 1 | dist +5; cities +5; home +1; other +2; routes +1; Y 4/2/4; trade Y 4/4/4; C 2/3/3/0; capital C 2/3/3/0 |
| **Palace Economy** | HZ_TOKENS_AND_SEALS (Ancient, x26) | MEDIUM, 1 | AI weight -4; dist +15; cities +5; mil prod +10%; Y 2/4/0; capital Y 5/5/0; capital C 3/0/3/0; build% +20 granary |
| Guilds | GUILDS (Medieval, x45) | MEDIUM, 1 | dist +10; cities +10; home +2; other +3; corp -50; Y 3/3/3; trade Y 5/5/5; C 3/3/2/2; capital C 2/2/2/1; inflation +10; hurry cost +10%; hurry inflation +5; merchant commerce 0/50/0/0%; artist commerce 0/50/0/0%; engineer commerce 0/50/0/0%; scientist commerce 0/100/0/0%; gold hurry |
| Mercantilism | MERCANTILISM (Renaissance, x54) | HIGH, 1 | dist +5; cities +7; home +3; other +5; corp -50; NO foreign trade; no foreign corporations; trade Y 3/4/5; C 5/1/1/1; capital C 5/1/2/1; gold hurry; inflation +20; hurry cost -50%; hurry inflation +20 |
| Free Market | ECONOMICS (Renaissance, x58) | MEDIUM, 1 | dist +5; cities +5; home +4; other +6; health +1; routes +1; Y 3/3/4; trade Y 3/3/3; C 3/2/1/1; gold hurry; happy +1 emporium, +1 hypermarket; vertical farm +0/+0/+1; inflation +10; (landmark Y: option) 0/1/0 |
| **Cooperatives** | HZ_JACQUARD_LOOM (Industrial, x68) | MEDIUM, 1 | dist +5; cities +5; corp +25; health +1; happy +1; Y 4/3/2; trade Y 2/2/2; gold hurry; education +2 |
| Corporatism | INDUSTRIALISM (Atomic, x72) | MEDIUM, 1 | cities +5; home +4; other +6; corp -75; health -1; Y 2/2/3; trade Y 2/2/3; C 4/2/1/1; gold hurry; not required +1 corporation hq; inflation +15 |
| Planned | COMMUNISM (Atomic, x73) | EXTREME, 2 | home +5; other +7; corp -75; no corporations; Y 5/5/5; trade Y 3/3/3; C 5/1/3/0; gold hurry; plantation +0/+1/+0; pasture +0/+1/+0; vertical farm +0/+1/+0; workshop +0/+1/+0; factory +0/+1/+0; manufacturing complex +0/+1/+0; inflation -10; hurry cost -33% |
| Regulated | APPLIED_ECONOMICS (Atomic, x75) | MEDIUM, 1 | home +4; other +5; corp -10; Y 2/3/2; trade Y 2/3/4; gold hurry; happy +2 central bank; cottage +0/+0/+1; hamlet +0/+0/+1; village +0/+0/+1; town +0/+0/+1; suburbs +0/+0/+1; submerged town +0/+0/+1; inflation -10; shared-civic trade +5% |
| Green | ECOLOGY (Atomic, x80) | HIGH, 2 | dist +15; cities +15; home +7; other +7; corp +30; health +2; workers -5%; mil prod -5%; happy per mil unit -1; WW +10%; Y 3/0/-2; trade Y 1/0/0; happy +2 burning man; health +1 public transportation, +1 teleport booth; happy +1 jungle, +1 forest; treefarm +1/+0/+0; forest preserve +1/+0/+1; orchard +1/+0/+1; vertical farm +1/+0/+1; modern windmill +0/+1/+1; hybrid forest +1/+0/+0 ...; air pollution -10; water pollution -10; inflation +5; (landmark happy: dead tag) |
| **Platform Economy** | HZ_STREAMING_MEDIA (Information, x103) | MEDIUM, 1 | corp -25; happy -1; routes +2; Y 0/0/3; C 7/2/0/4; gold hurry |
| Post-Scarcity | UTOPIA_DESTINY (Transhuman, x112) | HIGH, 2 | cities +10; corp -10; no corporations; no foreign corporations; Y 5/5/5; C 0/0/0/-5; gold hurry; hurry cost +33%; air pollution -25; water pollution -25; crime -10 |
| Habitat Autarky | COLONY_ARCOLOGY (Galactic, x124) | HIGH, 2 | dist -10; cities -10; corp +25; health +2; NO foreign trade; Y 4/6/0; trade Y 3/3/0; gold hurry; air pollution -15; water pollution -15; crime -5 |
| Swarm Economics | STAR_LIFTING (Galactic, x132) | EXTREME, 1 | health -1; routes +2; Y 3/5/5; trade Y 5/5/5; gold hurry; (landmark Y: option) 0/1/0 |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Palace Economy (Ancient: 6 x 8) | Communalism | 4.0 | -98 | -74 |  |
|  | Subsistence | 6.0 | 25 | 61 |  |
|  | Barter | 6.0 | 64 | 100 |  |
|  | Trade | 8.0 | 88 | 136 |  |
|  | **Palace Economy** | 4.5 | 49 | 76 |  |
|  | Guilds | 6.0 | 79 | 115 | inflation +10 |
| Cooperatives (Industrial: 15 x 22) | Communalism | 4.0 | -246 | -186 |  |
|  | Guilds | 6.0 | 160 | 250 | inflation +10 |
|  | Mercantilism | 6.0 | -107 | -17 | inflation +20 |
|  | Free Market | 8.0 | 173 | 293 | inflation +10 |
|  | **Cooperatives** | 6.0 | 122 | 212 |  |
|  | Corporatism | 6.0 | 115 | 205 | inflation +15 |
|  | Planned | 6.0 | 346 | 436 | inflation -10 |
|  | Regulated | 6.0 | 220 | 310 | inflation -10 |
|  | Green | 4.5 | 233 | 301 | inflation +5 |
|  | Platform Economy | 10.0 | 43 | 193 |  |
| Platform Economy (Information: 20 x 34) | Communalism | 4.0 | -329 | -249 |  |
|  | Cooperatives | 6.0 | 138 | 258 |  |
|  | Corporatism | 6.0 | 130 | 250 | inflation +15 |
|  | Planned | 6.0 | 368 | 488 | inflation -10 |
|  | Regulated | 6.0 | 270 | 390 | inflation -10 |
|  | Green | 4.5 | 260 | 351 | inflation +5 |
|  | **Platform Economy** | 10.0 | 33 | 233 |  |
|  | Post-Scarcity | 6.0 | 154 | 274 |  |

### Welfare

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Survival | none (default) | -, 0 | XP +1; mil prod +10%; free mil units +2; happy per mil unit +1; happy +1 sacrificial altar, +1 the oracle, +1 stonehenge; health +1 healers hut, +1 doctors office, +1 surgeons office, +1 medical clinic, +1 healthcare megacomplex |
| Charity | COMMUNITY (Ancient, x20) | -, 0 | C 1/0/1; happy +1 granary, +1 modern granary, +1 almshouse, +1 retirement home, +1 meal center, +1 youth center ... (9); health +1 healers hut, +1 doctors office, +1 surgeons office, +1 medical clinic, +1 almshouse, +1 retirement home ... (12) |
| Church | MEDITATION (Classical, x33) | LOW, 0 | state-rel GP +20%; health +1; upgrades +10%; state-rel buildings +10%; C 0/1/2; health +1 jewish monastery, +1 christian monastery, +1 islamic monastery, +1 hindu monastery, +1 buddhist monastery, +1 confucian monastery ... (30) |
| Public Works | CITY_PLANNING (Classical, x35) | MEDIUM, 0 | dist +5; cities +5; home +2; other +2; workers +20%; largest cities happy +1; C 0/1/1/0; capital C -3/2/0/0; happy +1 national courier system, +1 three gorges dam; health +1 aqueduct, +1 pont du gard, +1 bath house, +1 water treatment plant, +1 artesian well, +1 fire brigade ... (14); build% +20 paved roads, +20 asphalt roads, +20 skyroad control tower, +20 teleport booth, +20 public transportation, +20 personal rapid train ... (7) |
| **Grain Dole** | HZ_CITIZENSHIP (Classical, x40) | MEDIUM, 0 | AI weight -3; largest cities happy +2; C -3/0/0/0; food to grow -15% |
| Philanthropic | USURY (Medieval, x45) | LOW, 0 | corp -45; C 1/2/1; happy +1 arena, +1 colosseum, +1 minor league stadium, +1 major league stadium, +1 movie theatre, +1 circus maximus ... (11); health +3 doctors office, +3 surgeons office, +3 medical clinic, +2 red cross, +1 housing longhouse, +1 housing pueblos ... (16) |
| **Poor Laws** | HZ_REFORMATION (Renaissance, x57) | LOW, 0 | AI weight 3; cities +10; Y 0/2/0; crime -3 |
| Subsidized | REPRESENTATIVE_DEMOCRACY (Renaissance, x60) | HIGH, 0 | dist +10; cities +15; home +3; other +4; corp +25; health +1; WW +10%; Y 2/2/0; C -3/1/1; happy +1 hospital, +1 elementary school, +1 holographic school, +1 university, +1 centers for disease control, +1 high tech cultural enrichment ... (7); health +2 hospital, +1 red cross, +1 laser eye surgery clinic, +2 doctors office, +2 surgeons office, +2 medical clinic ... (12) |
| **Friendly Societies** | HZ_PROBABILITY (Renaissance, x60) | LOW, 0 | health +1; largest cities happy -1; C 3/0/0/0; happy +1 tavern, +1 pub |
| Privatized | ASSEMBLY_LINE (Industrial, x65) | MEDIUM, 1 | cities +10; home +4; other +5; corp -45; largest cities happy -1; C 0/2/1/0; capital C 1/1/0/1; health +1 bullseye store, +1 mobby meats store, +1 mallwart store, +1 east west traders store, +1 supermarket, +1 mall ... (7) |
| Socialized | LABOR_UNIONS (Industrial, x67) | HIGH, 2 | dist +10; cities +10; home +5; other +3; corp +30; happy +1; WW +10%; C -4/2/-1/0; happy -1 social justice organization, +1 retirement home, +1 high tech cultural enrichment; health +2 doctors office, +2 surgeons office, +3 hospital, +2 centers for disease control, +2 medical clinic, +1 housing slums ... (18) |
| **Universal Basic Income** | HZ_DISTRIBUTED_LEDGERS (Information, x100) | HIGH, 1 | AI weight 6; happy +2; C -5/0/3/0; crime -5 |
| Eco-Friendly | ENVIRONMENTAL_ECONOMICS (Nanotech, x107) | EXTREME, 3 | GP +25%; health +13; happy +2; anger -25% of pop; C -5/1/1/0; health +2 national park, +1 recycling center, +10 paradise garden; happy +1 jungle, +1 forest, +2 forest ancient, -2 fallout; free +1 artist; air pollution -100; water pollution -100 |
| Superhuman | HOMO_SUPERIOR (Transhuman, x112) | LOW, 3 | GG +25%; largest cities happy -2; Y 0/10/0; C 0/10/0; health +2 cloning laboratory, +1 cloning factory; train% +20 clones |
| Cornucopia | MOLECULAR_ASSEMBLY (Galactic, x129) | EXTREME, 1 | GP +25%; health +3; civilian unit upkeep +10%; happy +3; WW +100%; C 10/10/3; free +1 artist; air pollution -50; water pollution -50; crime -10 |
| Eudaimonia | POSTHUMANISM (Galactic, x131) | EXTREME, 0 | cities +5; workers +10%; happy +4; Y 5/10/0; C -10/0/0; air pollution -40; water pollution -40; crime -20 |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Grain Dole (Classical: 8 x 11) | Survival | 8.5 | 14 | 82 |  |
|  | Charity | 6.0 | 4 | 52 |  |
|  | Church | 6.2 | 10 | 59 |  |
|  | Public Works | 6.0 | 54 | 102 |  |
|  | **Grain Dole** | 3.0 | 45 | 69 |  |
|  | Philanthropic | 6.0 | 5 | 53 |  |
|  | Poor Laws | 9.0 | 5 | 77 |  |
|  | Subsidized | 5.8 | 2 | 48 |  |
|  | Friendly Societies | 6.0 | 3 | 51 |  |
| Poor Laws (Renaissance: 12 x 18) | Survival | 8.5 | 32 | 134 |  |
|  | Church | 6.2 | 8 | 82 |  |
|  | Public Works | 6.0 | 43 | 115 |  |
|  | Grain Dole | 3.0 | 64 | 100 |  |
|  | Philanthropic | 6.0 | 3 | 75 |  |
|  | **Poor Laws** | 9.0 | 1 | 109 |  |
|  | Subsidized | 5.8 | -19 | 51 |  |
|  | Friendly Societies | 6.0 | 0 | 72 |  |
|  | Privatized | 6.0 | -23 | 49 |  |
|  | Socialized | 5.8 | -77 | -7 |  |
| Friendly Societies (Renaissance: 12 x 18) | Survival | 8.5 | 32 | 134 |  |
|  | Church | 6.2 | 8 | 82 |  |
|  | Public Works | 6.0 | 43 | 115 |  |
|  | Grain Dole | 3.0 | 64 | 100 |  |
|  | Philanthropic | 6.0 | 3 | 75 |  |
|  | Poor Laws | 9.0 | 1 | 109 |  |
|  | Subsidized | 5.8 | -19 | 51 |  |
|  | **Friendly Societies** | 6.0 | 0 | 72 |  |
|  | Privatized | 6.0 | -23 | 49 |  |
|  | Socialized | 5.8 | -77 | -7 |  |
| Universal Basic Income (Information: 20 x 34) | Survival | 8.5 | 99 | 269 |  |
|  | Privatized | 6.0 | -73 | 47 |  |
|  | Socialized | 5.8 | -196 | -80 |  |
|  | **Universal Basic Income** | 12.0 | -161 | 79 |  |
|  | Eco-Friendly | 20.5 | -293 | 117 |  |
|  | Superhuman | 6.0 | 466 | 586 |  |

### Currency

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Currency-less | none (default) | -, 0 | GP -5%; GG -5%; mil prod -10%; C -2/-2/-2/-5; capital C -5/-5/-1/-5 |
| Metals | MINING (Ancient, x22) | LOW, 1 | dist +10; cities +10; Y 1/1/1; trade Y 1/0/2; C 1/1/1/0; capital C 2/1/2/0; mine +0/+0/+1; shaft mine +0/+0/+1; modern mine +0/+0/+1; core mine +0/+0/+1 |
| **Commodity Money** | HZ_CARAVAN_TRADE (Ancient, x26) | LOW, 1 | dist +10; cities +15; Y 2/0/1; trade Y 2/0/2; pasture +0/+0/+1; nomadic herd +0/+0/+1 |
| Coinage | CURRENCY (Classical, x33) | MEDIUM, 0 | dist +10; cities +5; home +1; other +3; corp -55; capital Y 2/2/5; C 2/1/1; capital C 3/2/2/1; gold hurry; foreign trade +5%; build% +20 bazaar, +20 mall, +20 market, +20 grocer, +20 supermarket, +20 hypermarket |
| Certified | BANKING (Medieval, x48) | LOW, 1 | dist +7; cities +5; corp +2; Y 1/3/3; trade Y 1/1/3; C 3/1/0/1; gold hurry; foreign trade -10% |
| **Letters of Credit** | HZ_BILLS_OF_EXCHANGE (Medieval, x50) | LOW, 1 | WW +10%; routes +1; trade Y 0/0/5; C 4/0/0/0; gold hurry; foreign trade +15% |
| Paper Money | PRINTING_PRESS (Renaissance, x51) | MEDIUM, 1 | dist +10; cities +10; Y 1/0/4; trade Y 1/0/3; C 5/0/0/1; gold hurry; inflation +10; foreign trade -5%; bank commerce 5/0/-2/0%; central bank commerce 10/0/-3/0% |
| Gold Standard | NATIONALISM (Renaissance, x59) | HIGH, 1 | happy +1; routes +1; Y 0/0/3; trade Y 0/0/3; C 5/0/0/0; gold hurry; inflation -5; foreign trade +10% |
| Fiat Money | REPLACEABLE_PARTS (Renaissance, x59) | HIGH, 1 | cities -10; routes +1; Y 0/5/5; trade Y 2/2/0; C 5/3/0/0; gold hurry; inflation +10 |
| **Managed Currency** | HZ_CENTRAL_BANKING (Renaissance, x60) | MEDIUM, 1 | dist -10; cities -10; largest cities happy -1; WW -10%; C 3/0/0/0; gold hurry; build% +20 bank |
| Credit | APPLIED_ECONOMICS (Atomic, x75) | MEDIUM, 1 | routes +2; Y 0/5/2; trade Y 5/2/2; C 2/0/0/0; gold hurry; happy -2 bank, -2 central bank, -2 wall street; inflation +20; foreign trade +10% |
| Digital | COMMUNICATION_NETWORKS (Information, x88) | HIGH, 2 | routes +1; C 5/0/0/2; gold hurry; crime -10; inflation +10; foreign trade +20% |
| **Cryptocurrency** | HZ_DISTRIBUTED_LEDGERS (Information, x100) | LOW, 1 | routes +1; Y 0/0/3; C -3/0/0/0; crime +5; build% +20 blockchain financial services; foreign trade +30% |
| Post-Currency | UTOPIA_DESTINY (Transhuman, x112) | LOW, 1 | GP +5%; cities -15; corp +10; C -5/2/5/0; gold hurry; crime -10; foreign trade +20% |
| Energy | ASTROENGINEERING (Galactic, x133) | HIGH, 1 | cities +10; corp -30; happy +1; Y 0/10/0; trade Y 0/3/0; C 0/1/1/0; gold hurry; inflation +10; foreign trade +35% |
| Knowledge | ARTIFICIAL_STARS (Galactic, x134) | EXTREME, 4 | dist -10; cities -10; corp +10; largest cities happy +1; Y 3/3/5; trade Y 2/2/5; C 5/5/3/0; gold hurry; foreign trade +30% |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Commodity Money (Ancient: 6 x 8) | Currency-less | 3.0 | -49 | -31 |  |
|  | Metals | 6.0 | 58 | 94 |  |
|  | **Commodity Money** | 6.0 | 33 | 69 |  |
|  | Coinage | 6.0 | 54 | 90 |  |
|  | Certified | 6.0 | 45 | 81 |  |
|  | Letters of Credit | 7.8 | 9 | 56 |  |
| Letters of Credit (Medieval: 10 x 14) | Currency-less | 3.0 | -62 | -32 |  |
|  | Metals | 6.0 | 88 | 148 |  |
|  | Commodity Money | 6.0 | 46 | 106 |  |
|  | Coinage | 6.0 | 47 | 107 |  |
|  | Certified | 6.0 | 69 | 129 |  |
|  | **Letters of Credit** | 7.8 | 12 | 90 |  |
|  | Paper Money | 6.0 | 32 | 92 | inflation +10 |
|  | Gold Standard | 8.0 | 11 | 91 | inflation -5 |
|  | Fiat Money | 8.0 | 99 | 179 | inflation +10 |
|  | Managed Currency | 6.2 | 20 | 82 |  |
| Managed Currency (Renaissance: 12 x 18) | Currency-less | 3.0 | -68 | -32 |  |
|  | Coinage | 6.0 | 41 | 113 |  |
|  | Certified | 6.0 | 79 | 151 |  |
|  | Letters of Credit | 7.8 | 12 | 105 |  |
|  | Paper Money | 6.0 | 32 | 104 | inflation +10 |
|  | Gold Standard | 8.0 | 3 | 99 | inflation -5 |
|  | Fiat Money | 8.0 | 110 | 206 | inflation +10 |
|  | **Managed Currency** | 6.2 | 19 | 93 |  |
|  | Credit | 10.0 | 84 | 204 | inflation +20 |
| Cryptocurrency (Information: 20 x 34) | Currency-less | 3.0 | -87 | -27 |  |
|  | Credit | 10.0 | 109 | 309 | inflation +20 |
|  | Digital | 8.0 | -103 | 57 | inflation +10 |
|  | **Cryptocurrency** | 8.0 | -7 | 153 |  |
|  | Post-Currency | 6.5 | -5 | 125 |  |

### Workforce

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Unorganized | none (default) | -, 0 | no corporations; workers -20%; Y -5/-5/-5; C -5/-5/-5; capital C -5/-5/-5/0; happy +1 worldview cannibalism active, -1 effect emancipation proclamation |
| Communal | COOPERATION (Prehistoric, x4) | LOW, 0 | health +1; workers +5%; no corporations; Y 1/0/-3; trade Y 1/0/1; C -2/0/1; capital C -2/-2/0/0; train% +20 gatherer, +20 worker, +20 workbuffalo, +20 worker industrial, +20 workmule, +20 workelephant ... (7) |
| **Corvee Labor** | HZ_BRICKMAKING (Ancient, x21) | LOW, 1 | workers +15%; happy -1; Y 0/2/0; build% +20 earth wall, +20 walls, +20 high walls, +20 irrigation canals, +20 aqueduct |
| Specialized | SPECIALIZATION (Ancient, x28) | MEDIUM, 1 | workers +10%; upgrades +5%; mil prod +5%; free specialists +1; Y 2/3/2; trade Y 2/2/2; C 1/2/3/0; capital C 1/1/1; happy -2 adventure tours franchise, -2 milehigh travels international franchise, -2 aluminum co research and development, -2 big mcdowells restaurant, -2 mallwart store, -2 bullseye store ... (22) |
| Serfdom | FEUDALISM (Medieval, x43) | MEDIUM, 1 | health -1; workers +5%; upgrades +5%; Y 3/3/2; trade Y 2/1/2; C 0/1/0; capital C 2/2/0; per specialist C 1; farm +1/+0/+0; vertical farm +1/+0/+0; share attitude +1 |
| Capitalist | CORPORATION (Renaissance, x54) | MEDIUM, 1 | workers +10%; free specialists +1; routes +1; Y 4/4/4; trade Y 3/3/3; C 3/2/2/0; capital C 3/3/2/2; scientist commerce 0/50/0/0%; merchant commerce 50/0/0/0%; artist commerce 0/0/50/0%; spy commerce 0/0/0/50%; unlimited scientist/engineer/merchant/doctor; happy -2 worldview slavery active, +3 effect emancipation proclamation |
| Collectivist | LABOR_UNIONS (Industrial, x67) | HIGH, 1 | home +2; other +3; health +1; happy +1; WW +10%; Y 2/2/1; trade Y 2/3/2; C 0/1/0; capital C 0/1/0; unlimited scientist/engineer/merchant/doctor; happy +2 labor union, -3 worldview slavery active, +1 effect emancipation proclamation |
| Centralized | MANAGEMENT (Industrial, x69) | HIGH, 1 | health -1; workers +10%; Y 1/4/3; trade Y 2/2/5; C 1/0/0; capital C 5/0/0; unlimited scientist/engineer/merchant/doctor; happy -3 worldview slavery active, +1 effect emancipation proclamation |
| **Eight-Hour Day** | HZ_STANDARD_TIME (Industrial, x74) | MEDIUM, 1 | health +1; workers -5%; happy +1; Y 0/3/0; C 0/0/2/0; unlimited scientist/engineer/merchant/doctor; happy +1 theatre, +1 city park, +1 movie theatre, -3 worldview slavery active, +1 effect emancipation proclamation |
| **Remote Work** | HZ_HYPERTEXT (Information, x96) | MEDIUM, 1 | AI weight 7; dist -10; Y 0/0/3; C 2/4/-2/0; unlimited scientist/engineer/merchant/doctor; happy -3 worldview slavery active, +1 effect emancipation proclamation; air pollution -5 |
| Automated | ANDROIDS (Nanotech, x107) | MEDIUM, 2 | health +3; workers +25%; free civ units +5; happy +1; trade Y 1/2/1; unlimited engineer; free +3 android worker; happy -5 worldview slavery active, +1 effect emancipation proclamation; upgrade anywhere |
| Engineered | SAPIENTROIDS (Transhuman, x116) | HIGH, 1 | health -2; workers +35%; WW +30%; Y 1/2/1; per specialist C 1; farm +1/+0/+0; vertical farm +1/+0/+0; share attitude +1 |
| Hyperintelligent | SINGULARITY_STABILIZATION (Galactic, x133) | EXTREME, 3 | workers +33%; happy +1; Y 5/5/3; C 5/3/3; unlimited engineer; free +3 android worker; upgrade anywhere |
| Emulated Labor | STELLAR_COMPUTING (Galactic, x134) | EXTREME, 3 | workers +40%; happy -1; Y 0/7/5; C 3/7/0/0; unlimited engineer; free +4 android worker; upgrade anywhere |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Corvee Labor (Ancient: 6 x 8) | Unorganized | 6.0 | -136 | -100 |  |
|  | Communal | 6.0 | 50 | 86 |  |
|  | **Corvee Labor** | 6.0 | 55 | 91 |  |
|  | Specialized | 19.4 | 60 | 176 |  |
|  | Serfdom | 6.1 | 161 | 198 |  |
| Eight-Hour Day (Industrial: 15 x 22) | Unorganized | 6.0 | -329 | -239 |  |
|  | Serfdom | 6.1 | 388 | 479 |  |
|  | Capitalist | 20.0 | 225 | 525 |  |
|  | Collectivist | 5.8 | 43 | 130 |  |
|  | Centralized | 6.0 | 84 | 174 |  |
|  | **Eight-Hour Day** | 6.0 | 10 | 100 |  |
|  | Remote Work | 13.0 | 37 | 232 |  |
| Remote Work (Information: 20 x 34) | Unorganized | 6.0 | -436 | -316 |  |
|  | Collectivist | 5.8 | 10 | 126 |  |
|  | Centralized | 6.0 | 65 | 185 |  |
|  | Eight-Hour Day | 6.0 | -11 | 109 |  |
|  | **Remote Work** | 13.0 | 27 | 287 |  |
|  | Automated | 42.0 | -20 | 820 |  |
|  | Engineered | 5.4 | 358 | 466 |  |

### Education

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Ignorance | none (default) | -, 0 | happy +1; C -5/-5/-10; capital C -5/-5/-5/-5 |
| Oral Tradition | ORAL_TRADITION (Prehistoric, x3) | -, 0 | C -1/-1/0/-1; capital C -2/-1/-1/0; education +2; build% +20 storyteller, +20 knowledge inheritance, +20 school of scribes, +20 library, +20 lyceum, +20 elementary school ... (7) |
| Written Tradition | WRITING (Ancient, x28) | LOW, 0 | Y 2/2/1; C 0/5/3/0; capital C 2/5/5/0; education +3; build% +20 library, +20 school of scribes, +20 university |
| **Tablet Houses** | HZ_SCRIBAL_SCHOOLS (Ancient, x31) | LOW, 0 | GP -5%; dist -5; cities -10; C 5/2/0/2; education +2; build% +20 school of scribes |
| Martial | MILITARY_TRAINING (Classical, x33) | MEDIUM, 0 | GG +10%; GG at home +10%; XP +5; mil prod +20%; free mil upkeep +15/100 pop; WW -10%; Y 2/3/1; C 3/5/5/5; capital C 5/3/5/3; education +4 |
| **Liberal Arts** | HZ_ACADEMIES (Classical, x38) | MEDIUM, 0 | GP +20%; mil prod -5%; C 0/5/5/0; unlimited artist/scientist; education +5 |
| Religious | THEOLOGY (Medieval, x42) | MEDIUM, 0 | state-rel GP +5%; health +1; workers +5%; WW +5%; state-rel happy +1; Y 4/4/2; C 0/5/5; capital C 5/7/5/3; education +5; build% +20 jewish monastery, +20 christian monastery, +20 islamic monastery, +20 hindu monastery, +20 buddhist monastery, +20 confucian monastery ... (21) |
| Apprenticeship | GUILDS (Medieval, x45) | LOW, 0 | workers +5%; free specialists +3; Y 2/4/5; C 5/3/1; capital C 5/3/5/0; education +6 |
| Corporate | CORPORATION (Renaissance, x54) | HIGH, 0 | corp -20; happy -1; Y 3/5/5; C 4/3/0/5; education +5 |
| **Academic Freedom** | HZ_RESEARCH_UNIVERSITIES (Industrial, x67) | MEDIUM, 0 | GP +10%; WW +10%; C 0/7/2/-3; per specialist C 0/1/0/0; education +5 |
| Compulsory | COMPULSORY_EDUCATION (Industrial, x70) | HIGH, 0 | GP +5%; GG +5%; workers +10%; upgrades +10%; Y 5/4/2; C 5/4/3/3; education +7; build% +20 elementary school, +20 holographic school, +20 university |
| Propaganda | PROPAGANDA (Atomic, x72) | HIGH, 0 | XP +1; mil prod +10%; WW -10%; Y 0/3/-1; C 0/0/-2/5; happy +1 press agency, +1 broadcast tower, +1 communication tower, +1 network node, +1 advertising agency, +3 madison avenue; capture +15%; capture resist +25%; education +2 |
| Online | VIRTUAL_SOCIETY (Information, x93) | MEDIUM, 0 | health -1; C 5/7/1/-5; education +7; build% +20 computer network, +20 info net, +20 design studio, +20 electronics manufacturing district |
| **Open Learning** | HZ_OPEN_KNOWLEDGE (Information, x100) | LOW, 0 | AI weight 6; GP +5%; C -2/4/2/0; education +10 |
| Fast | EXOCORTEX_NETWORKS (Nanotech, x106) | EXTREME, 0 | C 2/7/0; education +12 |
| Instant | KNOWLEDGE_MERCANTILISM (Transhuman, x116) | HIGH, 0 | Y 5/5/5; C 3/12/2/3; education +20 |
| Total Archive | DATA_ARCHIVAL (Galactic, x129) | HIGH, 1 | GP +10%; cities +10; Y 0/0/3; C 2/10/3/0; education +25; crime -5 |
| Omniscience | PLANET_SCANNING (Galactic, x132) | EXTREME, 0 | cities +60; Y 5/5/0; C 0/25/0; education +25; crime -10; build% +20 universal library, +20 encyclopedia galactica |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Tablet Houses (Ancient: 6 x 8) | Ignorance | 6.0 | -38 | -2 |  |
|  | Oral Tradition | 6.0 | 50 | 86 |  |
|  | Written Tradition | 6.0 | 74 | 110 |  |
|  | **Tablet Houses** | 5.5 | 26 | 59 |  |
|  | Martial | 11.2 | 196 | 264 |  |
|  | Liberal Arts | 6.8 | 11 | 51 |  |
|  | Religious | 5.9 | 258 | 294 |  |
|  | Apprenticeship | 42.0 | 84 | 336 |  |
| Liberal Arts (Classical: 8 x 11) | Ignorance | 6.0 | -48 | -0 |  |
|  | Oral Tradition | 6.0 | 48 | 96 |  |
|  | Written Tradition | 6.0 | 88 | 136 |  |
|  | Tablet Houses | 5.5 | 32 | 76 |  |
|  | Martial | 11.2 | 253 | 343 |  |
|  | **Liberal Arts** | 6.8 | 11 | 65 |  |
|  | Religious | 5.9 | 283 | 330 |  |
|  | Apprenticeship | 42.0 | 109 | 445 |  |
|  | Corporate | 6.0 | 105 | 153 |  |
| Academic Freedom (Industrial: 15 x 22) | Ignorance | 6.0 | -84 | 6 |  |
|  | Religious | 5.9 | 358 | 447 |  |
|  | Apprenticeship | 42.0 | 192 | 822 |  |
|  | Corporate | 6.0 | 163 | 253 |  |
|  | **Academic Freedom** | 6.8 | 31 | 133 |  |
|  | Compulsory | 6.7 | 255 | 355 |  |
|  | Propaganda | 8.7 | 11 | 142 |  |
|  | Online | 6.0 | 60 | 150 |  |
|  | Open Learning | 12.5 | -1 | 187 |  |
| Open Learning (Information: 20 x 34) | Ignorance | 6.0 | -110 | 10 |  |
|  | Academic Freedom | 6.8 | 35 | 171 |  |
|  | Compulsory | 6.7 | 273 | 407 |  |
|  | Propaganda | 8.7 | 3 | 177 |  |
|  | Online | 6.0 | 46 | 166 |  |
|  | **Open Learning** | 12.5 | -13 | 237 |  |
|  | Fast | 6.0 | -206 | -86 |  |
|  | Instant | 6.0 | 295 | 415 |  |

### Language

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Nonverbal | none (default) | -, 0 | health -1; workers -5%; upgrades -5%; mil prod -10%; Language attitude block |
| Native Language | LANGUAGE (Prehistoric, x1) | -, 0 | C 1/1/1/0; capital C 2/2/2/0; Language attitude block |
| Trade Language | TRADE (Ancient, x25) | LOW, 0 | dist +5; cities +5; C 3/3/3/0; capital C 3/3/3/0; Language attitude block |
| Interpreters | WRITING (Ancient, x28) | LOW, 0 | dist +5; cities +7; C 4/4/4/1; capital C 4/4/4/2; Language attitude block |
| **Sacred Language** | HZ_THE_CODEX (Classical, x38) | LOW, 0 | state-rel GP +10%; state-rel happy +1; C 0/3/5/0; share attitude +1; Language attitude block |
| **Vernacular Literature** | HZ_WOODBLOCK_PRINTING (Medieval, x50) | LOW, 0 | GP +5%; happy +1; C 1/2/5/0; education +3; Language attitude block |
| Codified | COMPULSORY_EDUCATION (Industrial, x70) | HIGH, 0 | C 5/5/5/0; Language attitude block |
| World Language | GLOBALIZATION (Atomic, x77) | HIGH, 0 | C 7/7/7/-2; Language attitude block |
| **Multilingualism** | MINORITY_RIGHTS (Atomic, x82) | MEDIUM, 0 | cities +5; happy +2; C 4/4/8/0; Language attitude block; foreign trade +15% |
| Universal Translator | UNIVERSAL_TRANSLATOR (Nanotech, x108) | EXTREME, 0 | happy +1; C 10/10/10/-3; Language attitude block |
| Telepathic | MIND_UPLOADING (Transhuman, x114) | EXTREME, 0 | happy +2; C 15/15/15/-10; Language attitude block |
| Pansemiotics | ASTROANTHROPOLOGY (Galactic, x132) | EXTREME, 0 | GP +5%; dist +5; happy +1; capital Y 0/0/5; C 10/20/20/-5; build% +20 galactic cantina; Language attitude block |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Sacred Language (Classical: 8 x 11) | Nonverbal | 3.4 | -3 | 25 |  |
|  | Native Language | 6.0 | 10 | 58 |  |
|  | Trade Language | 6.0 | 13 | 61 |  |
|  | Interpreters | 6.0 | 21 | 69 |  |
|  | **Sacred Language** | 6.0 | 18 | 66 |  |
|  | Vernacular Literature | 6.5 | 10 | 62 |  |
| Vernacular Literature (Medieval: 10 x 14) | Nonverbal | 3.4 | -3 | 31 |  |
|  | Trade Language | 6.0 | 13 | 73 |  |
|  | Interpreters | 6.0 | 22 | 82 |  |
|  | Sacred Language | 6.0 | 20 | 80 |  |
|  | **Vernacular Literature** | 6.5 | 11 | 76 |  |
|  | Codified | 6.0 | 14 | 74 |  |
| Multilingualism (Atomic: 18 x 28) | Nonverbal | 3.4 | -6 | 55 |  |
|  | Codified | 6.0 | -25 | 83 |  |
|  | World Language | 6.0 | 5 | 113 |  |
|  | **Multilingualism** | 6.0 | 12 | 120 |  |
|  | Universal Translator | 6.0 | -47 | 61 |  |

### Immigration

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Borderless | none (default) | -, 0 | crime +4; disease +4 |
| Open Borders | ALPHABET (Classical, x33) | LOW, 0 | routes +2; trade Y 2/3/4; happy +1 department of foreign policy, +1 ambassadors house, +1 emporium, +1 hypermarket; crime +4; disease +4 |
| Closed Borders | ALPHABET (Classical, x33) | MEDIUM, 0 | health +1; happy +1; WW +5%; no foreign corporations; food to grow +20%; fixed borders (option); crime -2; disease -2 |
| **Resident Aliens** | HZ_CITIZENSHIP (Classical, x40) | LOW, 0 | AI weight -1; Y 0/3/0; C 4/0/0/0; unlimited merchant; crime +2; disease +2 |
| **Settler Charters** | HZ_FULL_RIGGED_SHIPS (Renaissance, x54) | MEDIUM, 0 | dist -10; C -2/0/0/0; train% +20 settler; food to grow -10% |
| Secured Borders | FOREIGN_POLICY (Industrial, x69) | HIGH, 0 | mil prod +5%; happy +1; Y 2/2/2; trade Y 5/5/5; happy +3 department of foreign policy; crime -3; disease -2; foreign trade +20%; fixed borders (option) |
| Skilled Workers | GLOBALIZATION (Atomic, x77) | MEDIUM, 0 | workers +10%; upgrades +10%; routes -1; Y 5/5/5; trade Y 5/5/5; C 5/5/0; happy +2 department of foreign policy; crime -6; disease -3; food to grow +10%; fixed borders (option) |
| **Guest Workers** | HZ_CONTAINERIZATION (Atomic, x83) | MEDIUM, 0 | workers +15%; happy -1; Y 0/6/0; crime +3; food to grow -10% |
| **Right of Asylum** | HZ_HUMAN_RIGHTS (Atomic, x85) | HIGH, 0 | GP +15%; C -2/3/6/0; food to grow -15% |
| Virtual Citizenship | CYBERSOCIAL_INTEGRATION (Nanotech, x109) | HIGH, 0 | Y 0/5/0; trade Y 0/5/5; C 5/5/0; crime -10; disease -4; food to grow +10%; fixed borders (option) |
| Post-Borders | COLONY_GOVERNANCE (Galactic, x127) | EXTREME, 0 | GP +10%; routes +1; Y 5/7/5; crime -15 |
| Open Habitats | TELEPORTATION (Galactic, x129) | HIGH, 0 | dist +20; routes +2; Y 0/0/5; trade Y 5/5/10; C 5/5/5/-5; crime +5; disease +5; food to grow -20% |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Resident Aliens (Classical: 8 x 11) | Borderless | 6.0 | 0 | 48 |  |
|  | Open Borders | 10.0 | 8 | 88 |  |
|  | Closed Borders | 5.9 | -94 | -47 |  |
|  | **Resident Aliens** | 5.0 | 30 | 70 |  |
|  | Settler Charters | 6.0 | 46 | 94 |  |
| Settler Charters (Renaissance: 12 x 18) | Borderless | 6.0 | 0 | 72 |  |
|  | Open Borders | 10.0 | 7 | 127 |  |
|  | Closed Borders | 5.9 | -155 | -85 |  |
|  | Resident Aliens | 5.0 | 40 | 100 |  |
|  | **Settler Charters** | 6.0 | 59 | 131 |  |
|  | Secured Borders | 7.2 | 65 | 152 |  |
|  | Skilled Workers | 4.2 | 185 | 235 |  |
|  | Guest Workers | 6.0 | 127 | 199 |  |
|  | Right of Asylum | 7.5 | 71 | 161 |  |
| Guest Workers (Atomic: 18 x 28) | Borderless | 6.0 | 0 | 108 |  |
|  | Settler Charters | 6.0 | 57 | 165 |  |
|  | Secured Borders | 7.2 | 62 | 193 |  |
|  | Skilled Workers | 4.2 | 269 | 344 |  |
|  | **Guest Workers** | 6.0 | 163 | 271 |  |
|  | Right of Asylum | 7.5 | 57 | 192 |  |
|  | Virtual Citizenship | 6.0 | -13 | 95 |  |
| Right of Asylum (Atomic: 18 x 28) | Borderless | 6.0 | 0 | 108 |  |
|  | Settler Charters | 6.0 | 57 | 165 |  |
|  | Secured Borders | 7.2 | 62 | 193 |  |
|  | Skilled Workers | 4.2 | 269 | 344 |  |
|  | Guest Workers | 6.0 | 163 | 271 |  |
|  | **Right of Asylum** | 7.5 | 57 | 192 |  |
|  | Virtual Citizenship | 6.0 | -13 | 95 |  |

### Agriculture

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Hunter-Gathering | none (default) | -, 0 | Y -5/-5/0; C -5/-3/-3/0; food to grow +50% |
| Smallholding | AGRICULTURE (Ancient, x20) | LOW, 0 | Y 1/1/1; C -1/-2/-2/0; capital C 0/2/2/0; vertical farm +1/+0/+0; food to grow +25% |
| **Pastoralism** | HZ_DAIRYING (Ancient, x22) | LOW, 1 | health +1; pasture +1/+0/+1; nomadic herd +1/+0/+1; train% +20 mounted; food to grow +30% |
| Agricultural Guilds | GUILDS (Medieval, x45) | MEDIUM, 1 | Y 2/2/3; trade Y 3/2/4; C 3/2/0/0 |
| **Open-Field System** | HZ_HORSE_COLLAR (Medieval, x45) | LOW, 1 | upgrades -5%; Y 2/0/0; C 0/-2/0/0; farm +1/+0/+0 |
| Private Owned | ECONOMICS (Renaissance, x58) | LOW, 1 | happy +1; Y 5/3/3; trade Y 5/5/5; C 4/3/3/0; food to grow -10% |
| Incentivized | REPRESENTATIVE_DEMOCRACY (Renaissance, x60) | HIGH, 1 | dist +10; cities +10; Y 6/2/4; trade Y 7/2/7; C 5/2/1/0; food to grow -20% |
| **Improving Landlords** | HZ_SELECTIVE_BREEDING (Renaissance, x64) | MEDIUM, 1 | upgrades +15%; happy -1; Y 5/3/2; pasture +1/+0/+1; food to grow -10% |
| Corporate Owned | AGRICULTURAL_ENGINEERING (Industrial, x66) | HIGH, 1 | dist +10; cities +10; corp -25; Y 5/5/5; trade Y 7/3/5; C 6/2/-2/-1; farm +2/+0/+0; vertical farm +2/+0/+0; food to grow -15%; air pollution +3; water pollution +3 |
| State Owned | COMMUNISM (Atomic, x73) | EXTREME, 1 | dist +10; cities +15; Y 2/2/2; trade Y 3/0/3; C 5/0/-1/0; farm +0/+2/-1; vertical farm +0/+3/-1; food to grow -30% |
| Organic Farming | ECOLOGY (Atomic, x80) | MEDIUM, 1 | health +3; largest cities happy +2; happy +1; Y 6/2/4; trade Y 10/0/5; C 3/3/2/0; food to grow +20%; air pollution -5; water pollution -5 |
| **Precision Farming** | HZ_PRECISION_AGRICULTURE (Information, x103) | HIGH, 1 | cities +5; Y 4/0/2; farm +1/+0/+0; vertical farm +1/+0/+0; water pollution -8; build% +20 precision farm |
| Lab-Grown Food | AUGMENTED_CONSUMABLES (Nanotech, x102) | HIGH, 1 | cities +5; largest cities happy +2; Y 5/0/0; trade Y 5/0/0; C 3/0/-2/0; food to grow -5%; air pollution -10; water pollution -10; build% +10 meat industry conglomerate, +10 food manufacturing district |
| Nutrient Replication | MOLECULAR_ASSEMBLY (Galactic, x129) | EXTREME, 1 | cities +5; Y 10/0/0; trade Y 7/0/0; C 5/0/0/0; air pollution -30; water pollution -30 |
| Ecosynthetic Farming | ECOSYNTHESIS (Galactic, x132) | EXTREME, 1 | cities +5; health +2; Y 10/0/0; trade Y 5/0/0; C 3/0/0/0; air pollution -20; water pollution -20 |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Pastoralism (Ancient: 6 x 8) | Hunter-Gathering | 6.0 | -245 | -209 |  |
|  | Smallholding | 6.0 | -51 | -15 |  |
|  | **Pastoralism** | 6.0 | -20 | 16 |  |
|  | Agricultural Guilds | 6.0 | 57 | 93 |  |
|  | Open-Field System | 5.9 | 92 | 127 |  |
| Open-Field System (Medieval: 10 x 14) | Hunter-Gathering | 6.0 | -428 | -368 |  |
|  | Smallholding | 6.0 | -100 | -40 |  |
|  | Pastoralism | 6.0 | -57 | 3 |  |
|  | Agricultural Guilds | 6.0 | 88 | 148 |  |
|  | **Open-Field System** | 5.9 | 150 | 209 |  |
|  | Private Owned | 6.0 | 229 | 289 |  |
|  | Incentivized | 6.0 | 254 | 314 |  |
|  | Improving Landlords | 6.3 | 222 | 285 |  |
|  | Corporate Owned | 6.0 | 564 | 624 |  |
| Improving Landlords (Renaissance: 12 x 18) | Hunter-Gathering | 6.0 | -519 | -447 |  |
|  | Agricultural Guilds | 6.0 | 101 | 173 |  |
|  | Open-Field System | 5.9 | 177 | 248 |  |
|  | Private Owned | 6.0 | 274 | 346 |  |
|  | Incentivized | 6.0 | 297 | 369 |  |
|  | **Improving Landlords** | 6.3 | 263 | 338 |  |
|  | Corporate Owned | 6.0 | 668 | 740 |  |
|  | State Owned | 6.0 | 380 | 452 |  |
|  | Organic Farming | 6.0 | 78 | 150 |  |
| Precision Farming (Information: 20 x 34) | Hunter-Gathering | 6.0 | -825 | -705 |  |
|  | Corporate Owned | 6.0 | 1034 | 1154 |  |
|  | State Owned | 6.0 | 478 | 598 |  |
|  | Organic Farming | 6.0 | 114 | 234 |  |
|  | **Precision Farming** | 6.0 | 324 | 444 |  |
|  | Lab-Grown Food | 6.0 | 101 | 221 |  |

### Garbage

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| Garbage Anywhere | none (default) | -, 0 | health -1; happy -1; WW +2%; food to grow +25%; Garbage attitude block; disease +1 |
| Burn Garbage | FIRE_MAKING (Prehistoric, x10) | LOW, 0 | ocean +0/+0/+0; coast +0/+0/+0; food to grow +10%; Garbage attitude block; air pollution +2 |
| **Night Soil Collection** | HZ_TERRACE_FARMING (Ancient, x28) | LOW, 0 | Y 2/0/0; water pollution -2; disease +2; Garbage attitude block |
| Waste to Sea | SEAFARING (Ancient, x30) | MEDIUM, 0 | health -1; food to grow +5%; Garbage attitude block; water pollution +2 |
| Landfills | SANITATION (Classical, x39) | MEDIUM, 0 | build% +20 landfill; Garbage attitude block; air pollution +1; water pollution +2 |
| **Rag-and-Bone Trade** | HZ_SPINNING_WHEEL (Medieval, x48) | LOW, 0 | AI weight -4; Y 0/2/0; C 2/0/0/0; disease +1; build% +20 paper maker, +20 soap maker; Garbage attitude block |
| Waste Exportation | ECONOMICS (Renaissance, x58) | MEDIUM, 0 | dist +5; cities +5; health +5; happy +3; C -5/0/0/-2; Garbage attitude block |
| Waste Importation | ECONOMICS (Renaissance, x58) | MEDIUM, 0 | health -5; happy -1; C 7/2/1/3; capital C 4/1/0/1; food to grow +10%; Garbage attitude block; air pollution +3; water pollution +5 |
| Waste to Energy | INDUSTRIALISM (Atomic, x72) | MEDIUM, 0 | health +1; happy +1; Y 2/7/5; C 7/2/1/0; Garbage attitude block; air pollution +2 |
| Recycled | RECYCLING (Atomic, x82) | HIGH, 0 | health +2; upgrades +5%; mil prod +5%; happy +1; Y 2/3/5; C 5/2/0/0; Garbage attitude block; air pollution -15; water pollution -15 |
| Off-Planet Dumping | LEVITATION (Nanotech, x108) | EXTREME, 0 | health +3; happy +1; food to grow -15%; Garbage attitude block |
| Closed Loop | CLOSED_ECONOMIES (Galactic, x126) | HIGH, 1 | health +3; upgrades +5%; happy +1; Y 3/5/3; C 5/2/0/0; air pollution -20; water pollution -20; Garbage attitude block |
| Atomized | ATOMIZATION_FIELD (Galactic, x128) | LOW, 0 | happy +1; Y 5/0/0; food to grow -15%; Garbage attitude block |
| Dematerialized | MATERIALIZATION (Transcendent, x151) TECH DISABLED | EXTREME, 0 | health +2; happy +1; Y 5/0/0; food to grow -10%; air pollution -15; water pollution -15 |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Night Soil Collection (Ancient: 6 x 8) | Garbage Anywhere | 6.0 | -75 | -39 |  |
|  | Burn Garbage | 6.0 | -33 | 3 |  |
|  | **Night Soil Collection** | 6.0 | 15 | 51 |  |
|  | Waste to Sea | 6.0 | -20 | 16 |  |
|  | Landfills | 6.0 | 3 | 39 |  |
|  | Rag-and-Bone Trade | 2.0 | 29 | 41 |  |
| Rag-and-Bone Trade (Medieval: 10 x 14) | Garbage Anywhere | 6.0 | -135 | -75 |  |
|  | Night Soil Collection | 6.0 | 22 | 82 |  |
|  | Waste to Sea | 6.0 | -43 | 17 |  |
|  | Landfills | 6.0 | -8 | 52 |  |
|  | **Rag-and-Bone Trade** | 2.0 | 35 | 55 |  |
|  | Waste Exportation | 6.0 | -42 | 18 |  |
|  | Waste Importation | 6.0 | -34 | 26 |  |

### Foreign Affairs (New)

| Civic | Technology (era, x) | Upkeep, anarchy | Effects |
|---|---|---|---|
| **Isolation** | none (default) | -, 0 | (nothing) |
| **Tribute** | SLAVERY (Prehistoric, x15) | LOW, 1 | AI weight -3; GG +5%; mil prod +5%; C 1/0/0/0; capital C 3/0/0/0; capture +10%; share attitude -1; foreign trade -15% |
| **Marriage Alliances** | MONARCHY (Ancient, x31) | LOW, 1 | WW -20%; C -1/0/3/1; happy +1 palace; attitude +2 marriage alliances |
| **Treaty Diplomacy** | HZ_TREATIES (Ancient, x32) | MEDIUM, 1 | WW +10%; routes +1; build% +20 ambassadors house; attitude +1 treaty diplomacy, +1 soft power, -1 tribute, -1 gunboat diplomacy; foreign trade +10% |
| **Balance of Power** | HZ_LAW_OF_NATIONS (Renaissance, x60) | HIGH, 1 | AI weight -2; GG +10%; mil prod +5%; WW -10%; C 0/0/0/5; attitude -1 tribute, -1 gunboat diplomacy; foreign trade -10% |
| **Gunboat Diplomacy** | IMPERIALISM (Industrial, x68) | HIGH, 1 | mil prod +10%; WW +10%; routes +1; train% +20 steam ships, +20 diesel ships; attitude -1 isolation, -1 gunboat diplomacy; foreign trade +20% |
| **Collective Security** | HZ_HUMANITARIAN_LAW (Industrial, x74) | MEDIUM, 1 | free mil upkeep +30/100 pop; XP in borders +25%; WW -20%; capture -15%; capture resist +15%; attitude +2 collective security, +1 soft power, -2 tribute, -2 gunboat diplomacy |
| **Non-Alignment** | GLOBALIZATION (Atomic, x77) | LOW, 1 | mil prod -5%; WW +15%; routes +1; C 4/0/0/0; attitude +1 non alignment, +1 soft power, -1 gunboat diplomacy; foreign trade +15% |
| **Soft Power** | MASS_MEDIA (Atomic, x77) | MEDIUM, 1 | GP +15%; mil prod -5%; C 3/3/8/-5; attitude +1 soft power, -1 isolation; foreign trade +10% |
| **Solar Compact** | HZ_SPACE_LAW (Information, x105) | MEDIUM, 1 | AI weight 2; dist -15; cities -15; mil prod -10%; routes +1; C 0/5/0/0; attitude +2 solar compact, +1 soft power, -1 tribute, -1 gunboat diplomacy |

AI estimate (see the head of `compare_ti.py`: my arithmetic, not a run). Each new civic and the live civics within two eras,
all rated for the same made-up empire of the NEW civic's era; `per city x cities + flat = total`; a non-zero `iInflation`
is flagged because that one term can outweigh the rest in a large empire (ENGINE_FACTS trap 10).

| New civic (era: cities x size) | Civic | per city | flat | total | note |
|---|---|---|---|---|---|
| Tribute (Prehistoric: 3 x 5) | Isolation | 6.0 | 0 | 18 |  |
|  | **Tribute** | 4.2 | 21 | 34 |  |
|  | Marriage Alliances | 6.4 | -0 | 19 |  |
|  | Treaty Diplomacy | 7.8 | 7 | 30 |  |
| Marriage Alliances (Ancient: 6 x 8) | Isolation | 6.0 | 0 | 36 |  |
|  | Tribute | 4.2 | 29 | 54 |  |
|  | **Marriage Alliances** | 6.4 | -2 | 37 |  |
|  | Treaty Diplomacy | 7.8 | 3 | 49 |  |
| Treaty Diplomacy (Ancient: 6 x 8) | Isolation | 6.0 | 0 | 36 |  |
|  | Tribute | 4.2 | 29 | 54 |  |
|  | Marriage Alliances | 6.4 | -2 | 37 |  |
|  | **Treaty Diplomacy** | 7.8 | 3 | 49 |  |
| Balance of Power (Renaissance: 12 x 18) | Isolation | 6.0 | 0 | 72 |  |
|  | **Balance of Power** | 5.5 | 35 | 100 |  |
|  | Gunboat Diplomacy | 10.3 | -19 | 105 |  |
|  | Collective Security | 6.4 | -2 | 75 |  |
|  | Non-Alignment | 6.5 | 4 | 82 |  |
|  | Soft Power | 6.2 | 16 | 91 |  |
| Gunboat Diplomacy (Industrial: 15 x 22) | Isolation | 6.0 | 0 | 90 |  |
|  | Balance of Power | 5.5 | 16 | 98 |  |
|  | **Gunboat Diplomacy** | 10.3 | -42 | 113 |  |
|  | Collective Security | 6.4 | -2 | 94 |  |
|  | Non-Alignment | 6.5 | 2 | 99 |  |
|  | Soft Power | 6.2 | 14 | 107 |  |
|  | Solar Compact | 7.5 | 37 | 150 |  |
| Collective Security (Industrial: 15 x 22) | Isolation | 6.0 | 0 | 90 |  |
|  | Balance of Power | 5.5 | 16 | 98 |  |
|  | Gunboat Diplomacy | 10.3 | -42 | 113 |  |
|  | **Collective Security** | 6.4 | -2 | 94 |  |
|  | Non-Alignment | 6.5 | 2 | 99 |  |
|  | Soft Power | 6.2 | 14 | 107 |  |
|  | Solar Compact | 7.5 | 37 | 150 |  |
| Non-Alignment (Atomic: 18 x 28) | Isolation | 6.0 | 0 | 108 |  |
|  | Balance of Power | 5.5 | -16 | 82 |  |
|  | Gunboat Diplomacy | 10.3 | -77 | 109 |  |
|  | Collective Security | 6.4 | -3 | 113 |  |
|  | **Non-Alignment** | 6.5 | -3 | 114 |  |
|  | Soft Power | 6.2 | 6 | 118 |  |
|  | Solar Compact | 7.5 | 36 | 171 |  |
| Soft Power (Atomic: 18 x 28) | Isolation | 6.0 | 0 | 108 |  |
|  | Balance of Power | 5.5 | -16 | 82 |  |
|  | Gunboat Diplomacy | 10.3 | -77 | 109 |  |
|  | Collective Security | 6.4 | -3 | 113 |  |
|  | Non-Alignment | 6.5 | -3 | 114 |  |
|  | **Soft Power** | 6.2 | 6 | 118 |  |
|  | Solar Compact | 7.5 | 36 | 171 |  |
| Solar Compact (Information: 20 x 34) | Isolation | 6.0 | 0 | 120 |  |
|  | Gunboat Diplomacy | 10.3 | -111 | 95 |  |
|  | Collective Security | 6.4 | -3 | 125 |  |
|  | Non-Alignment | 6.5 | -9 | 120 |  |
|  | Soft Power | 6.2 | -5 | 120 |  |
|  | **Solar Compact** | 7.5 | 30 | 180 |  |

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
