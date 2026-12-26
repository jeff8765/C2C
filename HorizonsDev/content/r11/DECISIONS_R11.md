# Round 11 - standing decisions (read before you ask; newest at the end)

The player's brief, 2026-11-28, in full:

> "Let's build an update greater than any so far! First the language civics should go back to where they were
> before this version on the svn, a new one should be a win! Second, let's do whatever we can to make the mod
> grand! New techs, civics, units, buildings, wonders, all of it!! Nothing before the current save but other than
> that I want you to go wild!!!"

Asked what the language sentence should mean (the nine core language civics are unchanged in the SVN since 2020),
the player answered: "Let's bump the commerce/science a lot. At least +5/5 for each baseline tech, more if you
need for balance".

## 1. The language ladder (coordinator, 2026-11-28)

Every language civic becomes a clear step up from the one before it. `CommerceModifiers` are
gold / research / culture / espionage, in percent, empire-wide. Rule for the nine core ("baseline") civics:
gold and research = old value + 5 x rung number, Codified and later rounded up so that they also beat the pack's
own civics that sit between them. Everything else on the civics (upkeep, maintenance lines, capital modifiers,
happiness, attitudes, Nonverbal's penalties, technologies) stays as it is.

| rung | civic | technology (column) | old G/R/C/E | new G/R/C/E | other change |
|---|---|---|---|---|---|
| 0 | CIVIC_NONVERBAL | - | 0/0/0/0 | unchanged | - |
| 1 | CIVIC_NATIVE_LANGUAGE | TECH_LANGUAGE (1) | 1/1/1/0 | 6/6/1/0 | - |
| 2 | CIVIC_TRADE_LANGUAGE | TECH_TRADE (25) | 3/3/3/0 | 13/13/3/0 | - |
| 3 | CIVIC_INTERPRETERS | TECH_WRITING (29) | 4/4/4/1 | 19/19/4/1 | - |
| 4 | CIVIC_HZ_SACRED_LANGUAGE | TECH_HZ_THE_CODEX (39) | 0/3/5/0 | 22/23/5/0 | - |
| 5 | CIVIC_HZ_VERNACULAR | TECH_HZ_WOODBLOCK_PRINTING (52) | 1/2/5/0 | 24/26/5/0 | - |
| 6 | CIVIC_HZ_LANGUAGE_ACADEMIES | TECH_HZ_ENCYCLOPEDISM (65) | 0/2/6/0 | 26/28/6/0 | happiness -1 removed |
| 7 | CIVIC_CODIFIED | TECH_COMPULSORY_EDUCATION (80) | 5/5/5/0 | 30/30/5/0 | - |
| 8 | CIVIC_WORLD_LANGUAGE | TECH_GLOBALIZATION (92) | 7/7/7/-2 | 37/37/7/-2 | - |
| 9 | CIVIC_HZ_MULTILINGUALISM | TECH_MINORITY_RIGHTS (98) | 4/4/8/0 | 41/41/8/0 | - |
| 10 | CIVIC_HZ_PLAIN_LANGUAGE | TECH_DIGITIZATION (112) | 3/3/-3/0 | 45/45/0/0 | culture -3 removed |
| 11 | CIVIC_UNIVERSAL_TRANSLATOR | TECH_UNIVERSAL_TRANSLATOR (133) | 10/10/10/-3 | 50/50/10/-3 | - |
| 12 | CIVIC_TELEPATHIC | TECH_MIND_UPLOADING (141) | 15/15/15/-10 | 60/60/15/-10 | - |
| 13 | CIVIC_XENOSEMIOTIC | TECH_ASTROANTHROPOLOGY (159) | 10/20/20/-5 | 70/80/20/-5 | - |

Xenosemiotic stays on TECH_ASTROANTHROPOLOGY (its SVN technology TECH_SPECIES_AMALGAMATION went with the
faster-than-light branch in July 2026). The five pack civics stay in the game (a civic removed from a running
game would have to be migrated in the save). Core civics are edited in the core file by a tool with `--undo`
(civics never merge from module files); the five pack civics through their generators (`staging\TI`, `staging\VB`).
Any language civic that round 11 adds must fit this ladder: more gold and research than every earlier rung.

STATUS 2026-11-28 11:44: decision 1 is INSTALLED (core tool `tools\language_ladder.py`, `--undo`; pack civics
through `gen_ti.py` / `gen_vb.py`, four files; record `research\LANGUAGE_LADDER.md`). Accepted with it: the
round-7 validator's "above the sane 5/7/10" warnings for these civics; the AI weights of Vernacular (-7) and
Multilingualism (-17) stay as they are (the AI is meant to climb the ladder). Old errors of `verify_ti` /
`verify_vb` that predate this change are not round 11's to fix.

## 2. "Nothing before the current save"

New content of round 11 may only become available at technologies the player does NOT yet have in the current
game (`content\r11\research\SAVE_FRONTIER.md`). The binding cut-off column is decision 3 (written when the save
has been read). New technologies are placed in columns after the cut-off only.

## 3. The cut-off column is 24 (coordinator, 2026-11-28, from the save read in the real game)

The player's game (autosave "August 7, BC-8592", turn 1500, Snail speed, C2C_Sol at Giant size, America under
Lincoln, 16 cities, Ancient era): every technology up to column 20 is known, columns 21-24 partly (9/10, 8/9,
7/10, 2/10), columns 25 and later are untouched. Full table: `research\SAVE_FRONTIER.md`, `research\save_techs.tsv`.

- **No new technology at column 24 or earlier** (columns as they are in the live grid today; the weave never
  moves or inserts columns at or before 24). The earliest new technology sits in column 25 or later.
- **No new content on a technology at column 24 or earlier**, even one the player still lacks. Content of round
  11 names only technologies of column 25 and later (live ones or new ones) as its main technology.
- A new technology's `from` / `also` prerequisites MAY lie at or before column 24.
- A scout who worked with the provisional "nothing before column 30" loses nothing: columns 25-29 are allowed
  but not required.
- Re-homes: a live building, unit or civic that the player can already build or has (its technology is at
  column 24 or earlier, or the player owns its technology) is never moved to a new technology. Re-homes are only
  allowed for live content whose technology is at column 25 or later.
- The AIs are all behind the player (best: column 17), so the same cut-off is safe for them.

## 4. The threads and the technology draft (coordinator, 2026-11-28)

All 30 scouted domains become threads (codes in `BATCHES_R11.tsv`). The coordinator's picks are
`TECH_DRAFT_R11.tsv` (built by `scout\build_draft.py` from the scouts' rows): **212 `must` technologies and 64
`spare`**. Names and Types in the draft are final; cells, costs and the exact prerequisites are the architect's
(`TECH_PLAN_R11.tsv` is authoritative once it exists). Rulings on the scouts' overlaps: Trade Fairs -> the
Bazaar; Street Lighting and Lighthouse Optics -> the Beacon; New Towns -> the Street; Operations Research -> the
Courier; Offshore Engineering -> the Fathom; Numerical Control -> the Gear; Telerobotics -> the Guild (the
Nanotech space-work step); Diving Bell -> the Fathom (matter scout's row); Underwater Habitats (the science
scout's row) -> the Fathom, Aquanaut Habitats dropped; Analog Missions -> the Quest; Royal Manufactories -> the
Jewel; Market Wardens (Bazaar) stays, Market Inspection (Ledger) dropped; Social Insurance, Basic Income as techs
dropped or spare (the Alms carries Welfare State); Court Pageantry dropped (the Crown has the court).
The Beast thread of round 8 keeps animal welfare; the Saddle's Veterinary Schools stays with the Saddle.

Threads own their scout page (`scout\<domain>.md`) as the starting point for content; dates marked VERIFY or
"from memory" on those pages must be checked before a text states them.

## 5. Scope rulings (coordinator, 2026-11-28)

- No new civilizations, leaders or natural wonders in round 11 (they cannot appear in the player's running game).
- No new religions. Corporations ("great companies"), projects, map resources, improvements: yes.
- Memory: the player's Giant Sol game starts at about 3.0 GB of the 4 GB a 32-bit game can use. The bench
  measures the virtual size with and without round 11 before the install; content that costs memory without
  being seen (unused art, duplicate defines) is avoided.
- The tech screen has only been drawn with 164 columns; round 11 needs about 20 more. A real-game picture test of
  the widened tree comes before any author depends on it.

## 6. Civics plan accepted, with rulings (coordinator, 2026-11-28)

`civics\CIVICS_PLAN_R11.tsv` + `civics\CIVICS_NOTES_R11.md` are the plan for batches IA IB IC ID IE. Rulings:

1. The category `CIVICOPTION_HZ_CITIES` is DISPLAYED as "Urbanism" (the pedia has a concept "Cities"). The Type
   stays.
2. Switching cost (`iAnarchyLength`): Family 0 (its two Ancient sidegrades 1), Urbanism 1, Doctrine 1 - as planned.
3. Government, Rule and Economy stay at 21 civics each: the authors of ID drop the weakest planned civic of each
   (66 civics in all) and say which.
4. **The language ladder is re-spaced** so that every rung, old or new, is at least +3 gold and +3 research over
   the rung before it. This table REPLACES the "new" column of decision 1 for the rungs it names (gold / research;
   culture and espionage as decision 1; new rungs marked NEW get culture / espionage from the civics plan):

   | order | civic | G / R |
   |---|---|---|
   | 1 | Native Language | 6 / 6 |
   | 2 | Trade Language | 13 / 13 |
   | 3 | Interpreters | 19 / 19 |
   | 4 | Sacred Language | 22 / 23 |
   | 5 | Vernacular Literature | 25 / 26 |
   | 6 | NEW rung at Standard Languages | 28 / 29 |
   | 7 | Language Academies | 31 / 32 |
   | 8 | NEW rung at Constructed Languages | 34 / 35 |
   | 9 | Codified | 38 / 38 |
   | 10 | World Language | 44 / 44 |
   | 11 | Multilingualism | 47 / 47 |
   | 12 | NEW rung at Machine Translation | 50 / 50 |
   | 13 | Plain Language | 53 / 53 |
   | 14 | NEW rung between Plain Language and Universal Translator | 56 / 57 |
   | 15 | Universal Translator | 61 / 61 |
   | 16 | Telepathic | 70 / 70 |
   | 17 | NEW rung at Interspecies Communication | 76 / 80 |
   | 18 | Xenosemiotic | 82 / 90 |

   The order follows the technologies' columns in the final plan; if the architect's cells put a new rung on the
   other side of a neighbour, the two SWAP VALUES (the ladder is by column, the table by position). The author of
   IE writes the new rungs with these numbers. The moved values of existing civics (Vernacular, Academies,
   Codified, World Language, Multilingualism, Plain Language, Universal Translator, Telepathic, Xenosemiotic) are
   applied at the round's install by the install engineer: core through a second version of
   `tools\language_ladder.py`, pack civics through `gen_ti.py` / `gen_vb.py`. Until then the installed game has
   decision 1's values and the validator's R11-LANG judges against decision 6's table.
5. AI weights in the plan are starting values; the reviewer of the civic batches checks them against the per-city
   rules, and the AI soak decides.
6. Foreign Advisor: the two-line icon-shrink fix in the civics notes goes into batch LG.

## 7. Units plan accepted (coordinator, 2026-11-28)

`units\UNITS_PLAN_R11.tsv` (142 slots: UB 21, UC 14, UD 25, UE 18, UR 32, UM 32, plus four merge-only upgrade
edges) + `units\UNITS_BRIEF_NOTES_R11.md` + `units\LINES_R11.md` are the plan. No filler is added; the threads
bring about 75 more units. Rulings:

1. UB and UC are written by ONE author (two batch folders, two generators).
2. A slot whose `why` says `prefers TECH_HZ_<X>`: the generator uses the draft technology only if
   `TECH_PLAN_R11.tsv` holds it AND its column lies strictly between the columns of the unit's upgrade
   neighbours; otherwise the live `tech` of the plan. The author re-runs the role scan after any such move.
3. UM formations are world-unique and never upgrade (the convention of the live heroes); regiments that still
   serve today stay out. Confirmed.
4. The hiding simulation used technology columns only: each unit author checks the resource and building gates
   of every new upgrade edge by hand (a target that needs a resource the source does not is not "available" in
   the engine's sense - say so per edge in the notes).
5. A thread author may not write a unit that the plan holds; a thread unit must also pass the role scan.

## 8. Art (coordinator, 2026-11-28)

The art lead's kit `art\r11kit.py` and `content\r11\ART_BRIEF_R11.md` are accepted (the coordinator looked at the
sample sheets `art\out\r11_sample\`). Painting runs in two waves of seven painters AFTER the content batches are
written, split by kind as the brief says. The small thread seal on round-11 technology icons STAYS ON. Every
World Wonder's main subject is drawn as itself (a hand-written motif where the kit has none); ordinary buildings
may use the parametric building but two buildings of one thread must differ in silhouette. Authors: the `brief`
cell of `art_<B>.tsv` says what the thing looks like in one line - shape, material, setting.

## 9. Working rules while the plan is being built (coordinator, 2026-11-28)

- The architect saves partial plans. Until the marker file `content\r11\TECH_PLAN_R11.final` exists, the tools
  treat a `must` technology of the draft that the plan does not hold yet as a known DRAFT technology (warning,
  provisional price). After the marker, only the plan counts.
- `PROMOTION_HZ_TRADITION_<THREAD>` unknown on a capstone is accepted until batch NA is staged; thread authors keep
  the tag in the generator behind a switch and the reviewer turns it on.
- Names: the first batch that stages a subject keeps it (`names_r11.py` sees staged batches). A wonder batch that
  put a wonder on another thread's draft technology keeps the wonder.

## 10. Rulings on handed-back batches (for the reviewers; appended as batches come in)

- RW (the Sword): Sun Tzu's Art of War re-home to Military Treatises accepted if `rehome_check` says SAFE once the
  plan is final. Line Infantry: if Military Drill lands at column 66 or later, move the unit to the live
  Flintlock technology; if that also fails the hiding rule, drop it. The Svechin and Cebrowski quotations are
  re-checked by the reviewer; an unverifiable one becomes an honest epigraph.
- RY (the Street): the Habitat Planning Office keeps its per-citizen happiness under round 9's BH exception. The
  Locator (a settler open for one column) is dropped; the thread keeps Candangos and may add one honest unit or
  stay at one. Re-homes Garden City, Arcosanti, Kalpana One: accepted if SAFE on the final plan.
- PC / RZ: FAST stays with PC (first staged); RZ does not duplicate it.
- PF: Tallinn Song Festival Grounds on Self-Determination (fallback Minority Rights) confirmed. Tower of
  Hercules: the reviewer compares its trade-route effect with the core Great Lighthouse and trims if it is the
  same line. The six single-source details in `factcheck_PF.md` go to the reviewer.
- PH (Solar System): named-world map categories (LUNAR, MARTIAN, VENUSIAN, TITANIC ...) ARE allowed in round 11
  for wonders and for a thread's space buildings where the thing belongs to that world (round 9's rule R9-M2 was
  for its orbital-parity content only); never GALACTIC, never a new colony core. The Earth Ring may stay
  near-Earth only without a terrain gate. Space WONDERS that are real proposals may have pedia texts of 90-160
  words. The 8 single-source facts go to the reviewer.
- PA: gateway-technology homes accepted where the reviewer finds no better thematic home at the same era; the
  Hejaz Railway's trade route in every city is trimmed unless a live wonder of its era does the same; the 17
  memory-only facts go to the reviewer.
- PB: accepted as handed back.
- RR (the Gear): the Elephant Clock stays with RR. Re-homes if SAFE on the final plan (Repair Tender withdrawn if
  Self-Repairing Machines lands after new-grid column 155).
- RZ (the Dome): six re-homes re-checked on the final plan; Kepler may stay on Exoplanet Discovery if its move is
  not SAFE.
- RD (the Cradle): growth percent counts as the one percent modifier of a space building (accepted). Capstone
  name accepted. Two re-homes if SAFE.
- RC (the Crown): Musketeers of the Guard keep their clone's links (no edge into UC). Yeomen of the Guard: dropped
  or re-timed if the final plan leaves them fewer than 8 columns.
- RL (the Tongue): the three re-homes (two round-8 schools for the deaf onto Sign Languages together; the Rosetta
  Stone onto Decipherment) if `rehome_check_r11.py` says SAFE on the final plan.
- RP (the Powder): the capstone Royal Arsenal is trimmed to the capstone rule (1.5 x its unlock investment; the
  author measured 55 against a target of 12.5). The Mitrailleuse: dropped or re-timed if its window is under 8
  columns. The architect is asked to put Cannon Founding before Gunnery.
- RH (the Saddle): Palmyra stays with RH. The Herodotus, Xenophon, Roosevelt and Darwin quotations are verified
  or replaced by the reviewer.
- RX (the Helix): the Seed Collecting Expedition is dropped unless the final plan gives it at least 8 columns;
  the Perchlorate Bioremediation Plant becomes Mars-only.
- RG (the Guild): both re-homes accepted if still SAFE on the final plan.
- NA / NB: accepted (Diplomatic Protocol keeps its first-rank unit list; +1 move traditions accepted).
- UR, UD, UE: the authors' cost, strength and upgrade-target changes against the plan are accepted (UE: Plasma
  Armor -> Dreadnought Armor). The four UR merge edges into earlier pack units are a bench test item.
- UM: "regiments that still serve today stay out" means the historical FORMATION itself; a formation whose
  lineage is carried by a later unit may stay (Harlem Hellfighters, Tuskegee Airmen, Buffalo Soldiers, Lafayette
  Escadrille stay). Tenth Legion's strength 12 accepted (1.2 x the line unit of its column).
- General rule for every unit of the round: a unit must be trainable for at least 8 columns of the new grid
  before all its upgrade targets are available; the reviewers enforce it on the final plan.
- RF (the Forum): the Pamphleteer is dropped (a copy of the Entertainer keeps the action label "Entertain"); the
  thread has no unit. The Althing re-home accepted if SAFE; the National Citizens' Assembly only if Citizens'
  Assemblies lands at cost column 94 or later.
- RJ, RK, RT, RA, RE, LQ-type threads: a thread may have no unit. Capstones are trimmed by the reviewer to the
  capstone rule exactly (several authors stopped at 1.7-2 x).
- RT (the Tomb): the Terracotta Army is NOT re-homed (it would move 12 columns later while the player is close
  to it); the other four proposals if SAFE on the final plan. RK: Jingdezhen is NOT re-homed (22 cost columns
  later). General: no re-home moves a live WONDER more than 9 columns later in round 11.
- RA (the Alms): its author ran RD's generator once by mistake; RD's reviewer confirms RD's staged files are
  what RD's own generator writes. RB: the names of defunct houses and of Minitel are accepted.
- RK: the reviewer checks the Kiln's texts against its saved helper reports (Odeillo 1969 / 9,600 mirrors,
  Benediktbeuern 1805).

## 11. Stories (batches EA EB EC) and the pacer (coordinator, 2026-11-28)

Sixty stories, two per thread, six per era for the ten eras Ancient (01) to Stellar (10). Each batch writes
twenty: exactly two per era. Ranks within an era: EA 0 and 1, EB 2 and 3, EC 4 and 5. Threads: EA = RW RP RH RC
RF RM RG RB RU RJ; EB = RK RO RD RA RT RE RL RY RN RZ; EC = RX RR RV RQ LB LF LQ LE LM LA. A story belongs to a
thread by its subject; its required technology is a technology of that thread in the story's era where one
exists, else a fitting LIVE technology of that era at column 25 or later. Every trigger carries
`<PythonCanDo>hzGrandeurStoryTurn</PythonCanDo>` and `iWeight -1`; the pacer (batch LG) opens a story's slot when
`game turn % 48 == 8 x rank` for a player who is in the story's era window, exactly as round 8's pacer does with
its own table. Each story batch delivers `stories_<B>.tsv` (`trigger era rank thread tech`) for LG's data file.

## 12. Era moves by the architect are accepted (coordinator, 2026-11-28)

The Renaissance was over-subscribed, so the plan places a number of "Renaissance" technologies in the last
Medieval columns (Price Theory, Gem Cutting, Public Post, Diasporas, Putting-Out System, Dentistry ...), and
moves others by one era elsewhere. That stands: a technology's era is judged by its neighbours in the tree, not
by the calendar. Texts keep their TRUE dates and places (a pedia may say "in the sixteenth century" on a
technology the game files under Medieval); nobody "corrects" a date to fit the era label, and nobody moves a
wonder off its thread technology only because of the label. Reviewers check only that no text calls its own
technology by an era name that the plan contradicts.

## 13. Reviews (coordinator, 2026-11-28)

Reviewers work from `REVIEW_BRIEF_R11.md` and fix through the generators. General rulings added with the last
threads: every round-11 capstone handles map-size scaling of its `PrereqAmountBuildings` the way round 8's
capstones do (the reviewer looks at one installed round-8 capstone and matches it), so that the requirement
stays the stated two or three buildings on the player's Giant map; the Quest's Callisto terrain gate is kept
(live Callisto buildings use the same); the Screen's two orbital buildings on Atomic / Information technologies
are moved to the thread's latest technology or made Earth buildings (no space city exists that early); the
Beacon's +5 percent foreign trade on Lighthouse Optics needs a live precedent of its era or becomes local;
nobody took an Antarctic station (the Quest and the Frost each left it to the other) - it stays out.

## 14. Civics and their threads (coordinator, 2026-11-28)

- A civic of round 11 MAY name buildings of its paired thread batch in `BuildingProductionModifiers`,
  `BuildingHappinessChanges` and the like (IA <-> RD the Cradle, IB <-> RY the Street, IC <-> RW the Sword, the
  Language rungs <-> RL the Tongue, the civics of ID / IE <-> the thread their plan row names), by the exact
  staged Type. The validator's R11-F4 warning for these references is accepted; the civics reviewer checks every
  such name against the staged thread batch after the threads' reviews (an unknown name silently hits another
  building - PRIMER 4.6).
- IC (Doctrine): the whitelist version stands (no domestic great-general line); the author's upkeep and unit-class
  changes against the plan are accepted. The reviewer adds the RW building pairings the author proposed.
- For the four ladder categories the test of "a later rung is a win" is made for a 16-city empire (the player
  today) AND for a 160-city empire (the player's last game): the civics reviewer computes upkeep against gain
  for both with the engine's upkeep formula and re-spaces upkeep where a later rung loses in either.
- JB (projects): accepted; its three `AnyonePrereqProject` chains are a bench test item (the tag's first use).
- IB (Urbanism): the capital-culture carry-over and the other changes against the plan are accepted. Two display
  names differ from existing names only by a plural ("Grand Boulevards" / the Street's building "Grand
  Boulevard"; "Habitat Clusters" / the improvement "Habitat Cluster"): the civics reviewer renames both civics
  (display name and text only - Types stay) to names that share no head word with an existing item.

## 15. Improvements and the round's worker units (coordinator, 2026-11-28)

Batch WN (nine primary improvements, each drawn from a tag-for-tag copy of a live donor's art define) is
accepted. Round-11 worker units are full COPIES of live workers, so they carry WN's builds only if their own
generators add them (`staging\WN\notes_WN.md` section 7 has the exact list). Reviewers add them through the
generators: the six LAND builds to UD's Tunnel Boring Crew, RG's Fabri, RY's Candangos, UB's Corvee Labourers,
UC's Steam Shovel Crew, UE's Swarm Builders, Utility Fog Crew and Nanofactory Crew; the two SEA builds
(Breakwater, Hydrophone Array) to RN's Gaditan Hippos and Steam Trawler and UR's Urinatores, Bucket Dredger and
Platform Supply Vessel; none to UD's Combat Engineer Vehicle. Each build only where the unit's era can reach the
build's technology. A real game picture of one WN tile is owed before the install (bench).
JC (corporations): accepted; its headquarters keep `iCost -1` (founded by a Great Person, as round 8).
- IA (Family): all four changes against the plan are accepted (Filial Duty on TECH_PHILOSOPHY instead of the
  religion-founding TECH_CONFUCIANISM; Patrilineal Clans' great-people line; the upkeep and AI-weight changes that
  keep the ladder for 160 cities; the six RD building names - IA and RD install and remove together). If the
  civics reviewer finds health or happiness above the best live civic of an era by more than one point, health
  is cut first.
- **Religion-founding technologies (`bGlobal`) are not homes for round-11 content**: only one team in the world
  can ever research one. The validator gets rule R11-GLOBAL; reviewers move any item it hits to a neighbouring
  ordinary technology of the same column band.

## 16. Map resources on the running map (coordinator, 2026-11-28)

Batch WM (14 map resources, glyph indexes -75 to -62) is accepted. On a running map they are placed by batch
LG's prospectors: the human player is asked ONE question first, once, as in rounds 7 and 9; AIs get theirs
without a question; placement is paced and never under an existing resource or improvement. Round 7's own
placement list must not pick up WM's Types (LG closes that). The validator gets WM the exemption round 9 gave
BR; the install path paints WM's glyph cells and JC's corporation glyphs. ID (civics, part 1): accepted with its
three drops and its changes against the plan; the RF "Campaign Committee Room" pairing is not added.

## 17. Rulings after the wonder reviews (coordinator, 2026-11-28)

- PA PB PC PF PG PH are REVIEWED (review files in each batch's `_work`). Open only: the handful of wonders on
  round-11 technologies are re-run when the plan is final (Pyramids of Meroe, Tersane-i Amire, FAST, Tallinn Song
  Festival Grounds, Great Law of Peace).
- PB: "Gross National Happiness" keeps +1 happiness in all cities (five buildings of the era before do the same).
- PH: its seven Nanotech space wonders stay at 2.8-4.1 times the core Nanotech median. The core median dips at
  Nanotech (1.64 between Information 3.49 and Transhuman 5.50); they sit at 1.03-1.50 times the pack's own
  installed Nanotech space wonders, which is the comparison that counts. For SPACE wonders the 1.6 ceiling of
  the review brief is measured against the pack's installed space wonders of the same era, not the core median.
- General, from these reviews: "a trade route in every city" on a wonder was made local in two batches; thread
  reviewers apply the same to any thread wonder that has it without a live precedent of its era.
- LG: the story slot shift (8 x rank + 2, because round 7's stories own the multiples of 8) is accepted.

## 18. The weave is accepted (coordinator, 2026-11-28 16:05 UTC)

`TECH_PLAN_R11.tsv` holds **202 round-11 technologies** (201 of the 212 `must` rows and the spare Guest Work) in
**181 columns** (17 new; none at the Information or Nanotech era ends; columns 1-24 untouched; no gateway
changed); `check` 0 violations. Report: `TECH_WEAVE_REPORT_R11.md`; per thread: `weave\plan_by_thread_r11.tsv`.
Per era: Ancient 6, Classical 15, Medieval 30, Renaissance 31, Industrial 35, Atomic 39, Information 16,
Nanotech 11, Transhuman 17, Stellar 2. 34 rows moved by one era (decision 12).

**Dropped - these eleven technologies do not exist in round 11:** Operational Art (RW), Remembrance (RT),
Mass Emigration and Refugee Protection (RM), Materials Handling (RU), Steam Dredging (RO), Interspecies
Communication (RL), Swarm Robotics (RR), Induced Torpor and Cryogenic Depots (LF), Crewed Outer-Planet
Expeditions (RQ). For each: the thread's reviewer moves its content to the nearest technology of the same
thread (same era where one exists, else the next earlier one that the content can honestly sit on; space
buildings go to the thread's latest remaining technology), removes the technology's four texts and its row in
`techs_<B>.tsv`, and re-points anything else that named it (a capstone, a unit's technology, an event). Other
batches that named a dropped technology take their live fallback (their generators do this by themselves once
the plan is final): civics, stories, wonders, units, projects, corporations, improvements. The Language rung on
Interspecies Communication is dropped with it unless the civics reviewer finds it an honest home on the
remaining ladder (decision 6.4's positions close up).

About half the new arrows are LAYOUT arrows (the true predecessor is an AND icon or absent): no text may say a
technology "grew out of" or "leads to" its arrow neighbour. The architect makes one last bounded pass that swaps
cells WITHIN a thread where two of its technologies sit in the wrong historical order, and then creates the
marker `TECH_PLAN_R11.final`. Until the marker exists reviewers do everything that does not depend on cells and
run the generators last.

The 181-column tech screen is unproved in the game: its picture test is the first item of the bench run.

## 19. The plan is final; leftovers for the integration pass (coordinator, 2026-11-28 16:15 UTC)

`TECH_PLAN_R11.final` exists since 16:11 UTC. Batches reviewed BEFORE the marker (PA PB PC PF PG PH, UR UD UE,
NA NB, and whatever else a review file says) are re-run on the final plan by the integration pass at the end:
every generator, names check, validator, the batch's verifier and its scan (unit windows, role scan), in
`BATCHES_R11.tsv` order, with the result in `content\r11\review\INTEGRATION_R11.md`.

Rulings from the second unit review:
- UR, UD, UE name WN's builds: they install and remove together with WN (as IA with RD). The round installs
  and is removed as a whole in any case.
- Ship traditions: the capstones of the Net (RN) and the Beacon (LB) get the coastal requirement (`bWater`), so
  that their city trains the ships their tradition is for - their thread reviewers do it. The QUANTUM tradition
  (NA) is re-targeted to unit kinds an inland capstone city trains (the integration pass does it through NA's
  generator: high-technology land and air units of the capstone's era and later; no ships).
- The units planner's `plan_rows.py` is NOT updated (the staged batches are the truth; the plan is history).

## 20. After the review of WN WM JC JB (coordinator, 2026-11-28 16:40 UTC)

- **WM's glyph indexes are -68 to -55** (decision 16's "-75 to -62" is superseded: cells -75 to -69 hold live
  glyphs). Every tool and painter reads the indexes from `staging\WM\glyphs_WM.tsv`; a glyph is painted only
  into a cell that is empty in BOTH font textures (a hard refusal). The PRIMER's "free: -75..-51" is wrong for
  -75..-69.
- WN: the Summer Pasture now needs a hill that yields food by nature. WM: about 70 copies in all on a Giant map.
  JC: "Pony Express" is displayed as "Russell, Majors and Waddell" with an "Express Rider" (a living firm trades
  under the old name); the other five historical company names stand. JB: `AnyonePrereqProject` reading
  confirmed from the engine source; names of living research PROGRAMMES (Human Cell Atlas, Seabed 2030) are
  allowed as names of undertakings - the rule is against brands and organisations as items, not against naming
  a real programme a project depicts (the game already has ITER and the Hubble Space Telescope).
- WN, WM, JC, JB are REVIEWED; the integration pass re-runs them on the final plan (decision 19).

## 21. The Python batch LG is reviewed (coordinator, 2026-11-28 16:45 UTC)

`staging\LG\_work\review_LG.md`: no crash path; nine behaviour faults and one cost fault found and fixed (among
them: under AI autoplay all 14 resources were placed without the question; a story missing from the pacer's
table fired unpaced - it now never fires; the generator now REFUSES to write a table when a story row is out of
scheme). Rulings on the reviewer's design questions:
- Rounds 7 and 8 keep their own pacers as they are (not round 11's to change).
- Two stories of the same rank in adjacent eras may share a turn slot: accepted (at most two popups).
- Ages of Glory: announced to everyone who has met the builder, for all 69 capstones; the golden-age turns add
  up over a game: accepted as designed.
- The surveyors' question: it comes while AT LEAST ONE of WM's 14 resources has no copy on the map (not "two
  thirds missing") - the integration pass changes that constant through LG's source and re-runs LG's proofs and
  the reviewer's tests.
- `gen_lg.py` is re-run by the integration pass once EA / EB / EC are clean; it must end without a refusal and
  with 60 stories in the table.
Only the real game can show: the list in review_LG.md's last section is the bench's LG checklist.

## 22. Civics and stories are reviewed; the final language ladder (coordinator, 2026-11-28 21:55 UTC)

EA EB EC (stories) and IA IB IC ID IE (civics) are REVIEWED on the final plan (`content\r11\review\LADDER_R11.md`,
`ladder_r11.py`, `pairings_r11.py`, `stories_scan_r11.py`). Accepted as reviewed, including: all Family and all
Doctrine upkeep LOW; the two renamed Urbanism civics ("Great Renovation", "Orbital Megalopolis"); two Ancient
rungs (Patrilineal Clans, Heroic Warfare) fall just below their category's effect-free default in a 161-city
empire - accepted (an empire of that size is never in the Ancient era).

**The language ladder, final** (gold / research; 17 rungs after Nonverbal; this REPLACES decision 6.4's table):
Native 6/6, Trade 13/13, Interpreters 19/19, Sacred 22/23, Vernacular 25/26, Standard Tongue (new) 28/29,
Language Academies 31/32, **Codified 34/35**, **Auxiliary Language (new) 38/38**, World Language 44/44,
Multilingualism 47/47, Machine-Aided Translation (new) 50/50, Plain Language 53/53, Universal Translator 61/61,
Telepathic 70/70, Habitat Creoles (new) 76/80, the top core rung (CIVIC_XENOSEMIOTIC) 82/90. Interspecies Accord
is dropped with its technology. The install applies the existing rungs' values exactly as `LADDER_R11.md`
"For the install engineer" lists them (Codified 34/35, not 38/38).

The integration pass re-runs the civics generators and `pairings_r11.py` after the thread reviews (civics name
thread buildings), and makes batch KZ's guide text use the new Urbanism names.

## 23. One capstone rule for all thirty threads (coordinator, 2026-11-28 22:20 UTC)

Thread reviewers read the capstone rule in two ways. The ruling: a round-11 capstone's **unlock investment** =
its own iCost + the iCost of the buildings its `PrereqAmountBuildings` really demands (stated count x each
building's cost; `bForceNoPrereqScaling` 1 on every round-11 capstone, so the count is the stated one on every
map size). Target value = 1.5 x that investment x the era's core World Wonder value per 1,000 hammers
(`tools\capstone_plan.py`'s model and era table). The player asked for capstones worth a lot (the capstone buff
of 2026-11-18), so the fuller reading is the right one. The INTEGRATION PASS sets all thirty capstones to this
target with ONE script (`content\r11\review\capstones_r11.py`: reads each staged capstone, computes investment
and target, prints old value / target, and names the generator line to change), through the generators, to
within 5 percent - whatever the thread reviewer left. Reviewed so far: RM RU RG RB RJ (review files in `_work`).

## 24. After the review of LF LA LQ LE LM (coordinator, 2026-11-28 22:25 UTC)

Reviewed (review files in `_work`). Rulings: a space building that waits on an early technology is priced BY
ITS TECHNOLOGY (the validator's R9-C1 stands; decision 13's "price by the first space-city era" is withdrawn);
Gran Sasso stays at 2.6 times the dipped core Nanotech median (same reasoning as decision 17 for PH); the Titan
Submarine's cost stands; a quotation given in the reviewer's own literal translation of a VERIFIED original is
allowed when the quote line says so ("translated from the Spanish") - the Azpilcueta line stays. LA's wonder is
displayed as "Winchester Diving Works". Dropped by this review: LF's Hydrogen Sphere, Torpor Ward and Ice Ship,
LA's Helmet Diver; withdrawn re-homes: Standard Model, Quantum Lab, Game Theory Research Center, Plastic Surgery
Clinic, Offshore Platform. All capstones go through decision 23's script in the integration pass.

## 25. After the reviews of RR RQ RX RV LB and RT RO RD RA RK (coordinator, 2026-11-28 22:30 UTC)

Reviewed (review files in `_work`). Rulings:
- **Space buildings give no growth percent** (the validator's R9-E8 counts growth as food and stands; the
  earlier acceptance for RD is withdrawn): the integration pass switches `SPACE_GROWTH` off in `gen_rd.py`
  (health instead, under the caps) so that RD ends at 0 errors.
- A technology that absorbed a dropped technology's content may hold TWO World Wonders (RT's Garden Cemeteries
  keeps Mount Auburn and the Soldiers' National Cemetery). No wonder is dropped only for the quota.
- Refused or withdrawn re-homes stay withdrawn (Free Port, Suez Canal, Spin Nursery, Jingdezhen, Terracotta
  Army, CRISPR Toolkit, Repair Tender).
- Capstones: decision 23's script decides for all thirty, whatever a reviewer set.

## 26. After the review of RL RY RN RZ RE (coordinator, 2026-11-28 22:35 UTC)

Reviewed (review files in `_work`). Rulings: the Tongue's capstone is displayed as "New English Dictionary" (the
Philological Society still exists); RZ's Geodesic Mission is DROPPED in the integration pass (it and RL's
Epigraphic Expedition are both copies of the Survey Party at new-grid column 75; RZ keeps its Eclipse
Expedition); the reviewers' overrides of the skewed unit-price table at cost column 60 stand; refused re-homes
stay refused (Garden City, Arcosanti, Kalpana One, Lunar Fish Farm, LIGO, Kepler). The integration pass re-runs
RN's validator (its closing re-check timed out) and regenerates batch KZ (it still lists dropped technologies
and old names). The Language rung Habitat Creoles sits on Colony Dialects (new-grid column 170), between
Telepathic (156) and the top core rung (176): the ladder of decision 22 holds.

## 27. All reviews are done; the integration pass (coordinator, 2026-11-28 22:40 UTC)

Every batch of the round is REVIEWED (58 review files; the last: RW RP RH RC RF). Rulings on the last review:
the Frunze academy (RW) and the Altar of the Fatherland (RC) keep +1 experience in every city (precedents in
the eras on both sides); the Cebrowski sentence as the archived article prints it stands.
**The Sword must not end without a unit**: the review dropped all three for windows of 5 to 7 columns. The
integration pass RESTORES Mechanized Corps and Condottieri by re-timing each to an earlier technology (a live
one or a Sword one) that gives at least 8 columns before all upgrade targets arrive and still fits the unit's
history; Line Infantry stays dropped. If neither can be re-timed honestly, say so.

The integration pass (one agent) makes the round whole on the final plan and writes
`content\r11\review\INTEGRATION_R11.md`. Its list: decisions 19 (QUANTUM tradition re-targeted), 21 (LG's
question constant; `gen_lg.py` with 60 stories; LG's proofs), 22 (civics re-run, `pairings_r11.py`, KZ names),
23 (all thirty capstones by ONE script), 25 (`SPACE_GROWTH` off in RD), 26 (Geodesic Mission dropped; RN
re-validated; KZ regenerated), this decision's Sword units, the prepared language-ladder tool (Codified 34/35),
one role scan and one window check over ALL units of the round together, the final re-home table, the weave's
emit / verify without author-row rejections, and a table of every picture id requested against every id
painted.

## 28. The integration pass is done (coordinator, 2026-11-29 00:50 UTC)

`content\r11\review\INTEGRATION_R11.md`: all 58 batches regenerate on the final plan; validator ERRORS 0 in all
58; verifiers and unit scans clean; no PROVISIONAL line. **The round as staged:** 202 technologies; 572
buildings (235 World Wonders, 30 capstones, 24 other National Wonders, 274 ordinary, 9 company headquarters);
180 units; 58 promotions; 65 civics; 60 stories; 26 projects; 9 corporations; 14 map resources; 9
improvements; 33 re-homes, all SAFE. All thirty capstones at 0.97-1.04 of decision 23's target. Rulings:
Mechanized Corps stays out (Condottieri are restored on Banking); LG's 13 name matches are message texts, not
items - accepted; WN's Hydrophone Array stays on its fallback technology; the 14 WM glyphs are NOT missing (the
28 files are in `art\prod\glyph\`; the picture table does not read the glyph tables). Truly missing pictures:
`hz_lg_surveyors`; the QUANTUM tradition icon needs repainting (its brief changed) - both go to the art fix pass.
Next: the sandbox proof (tools engineer), the art fix pass (after the last painters), then the bench.

## 29. The sandbox proof passed; the bench (coordinator, 2026-11-29 03:10 UTC)

`tools\INSTALL_PLAN_R11.md` section 0: emit, assemble (58 batches together, ERRORS 0), test stage (1,698 files)
and its removal (5,063 files identical), install (6,383 files byte for byte), `check --deep` 0, second install 0
files, ladder v2 (10 numbers), removal of round 11 back to round 10 byte for byte - all proved on a clone. Six
tool faults the real assembly would have hit are fixed. Rulings: (a) the 7 buildings whose replacement chain
ends in disabled FTL content never go obsolete - a warning, accepted; (b) round 7's re-home of Blockchain
Financial Services is RISKY on the round-11 grid (the Crowdfunding Platform it replaces now arrives at column
93, after it at 90.5): the bench owner looks at it in the game's data (can a city still build the Crowdfunding
Platform before its replacement?) and, if not, the install withdraws that one round-7 re-home row. Next: the
bench in the real game (`content\r11\BENCH_BRIEF_R11.md`), in two phases: preparation and baseline now; the
test stage after the art fix pass has ended and `art\build_art.py promote` has run.

## 30. The art fix pass is done (coordinator, 2026-11-29 03:20 UTC)

`content\r11\review\ART_FIX_R11.md`, `ART_IDS_FINAL_R11.tsv`: 1,534 pictures requested, 1,534 present, 0
missing. Four more red crosses found and removed by an image scan; riding pose and dish fixed in the kit with a
pixel proof (7 of 1,137 icons changed, all intended); 25 repaints. Ruling: historical national markings ON
VEHICLES of historical formations (roundels, a red star on an aircraft or on the Frunze academy) are not flags
and stay. Pictures are FROZEN from now on: the bench owner's step S1 (`art\build_art.py promote`) takes them.

## 31. Bench, first results (coordinator, 2026-11-29 05:30 UTC)

`content\r11\BENCH_R11.md` B1 / B2: the round loads clean on the test stage; memory +36 to +56 MB (margin about
800 MB); all 1,469 Types exist; the tree in the game = the weave output (1,462 techs, 181 columns, all reachable
from the save); no unit hidden at birth (2,415 units swept over 181 columns); 30 of 30 traditions granted; the
project chains hold. ONE content fault, ruled: the engine never gives aircraft the SENTRY / INTERCEPTION free
promotions (core recon aircraft lose them the same way). BEFORE THE INSTALL, through the generators: the
Stratospheric Balloon, the High-Altitude Pseudo-Satellite and the Scramjet Recon Drone lose their SENTRY lines
(texts must not promise them); UM's Lafayette Escadrille, Flying Tigers and No. 303 Squadron lose INTERCEPTION1
and get +10 interception probability in their own stats instead (texts say so). Ruling 29 (b) is closed: no change.

## 32. Bench verdict and the word for the install (coordinator, 2026-11-29 10:40 UTC)

`content\r11\BENCH_R11.md` VERDICT: install after the open items. B1-B6 and B8 PASS (35 runs, no crash, PythonErr
empty in every run, memory margin about 800 MB, stage off with fingerprint 0 / 0 / 0 and `check --deep` 0 -
re-verified by the coordinator). Rulings:
(a) Decision 31 stands as written (recon craft lose the SENTRY lines; the three UM squadrons lose INTERCEPTION1 and
    get +10 interception probability in their own stats; texts follow).
(b) Foreign Advisor, Info tab: LG's step formula becomes `(xRes - 46) // (iCivicOptions + 6)` (69 px at 1920). It
    goes in through LG's patch source / generator. Proof before the install: the arithmetic for 1366, 1600 and 1920
    (21 civic columns + the "Favorite Civics" title inside the panel) and a compile in the game's python24.dll; after
    the install: the screen opened in a background bench run without an exception. No foreground picture is owed
    for it - it goes on the smoke-test list.
(c) The Opera Company (115 trained by the AIs in 60 turns) is not a fault: without round 11 the same game trains
    27 Entertainers in 30 turns against 16 Opera Companies.
(d) Turn time with and without round 11 could not be measured (other programs loaded the PC): smoke-test list.
    Round-11 technologies cost exactly what their column's live technologies cost; the first ones the player meets
    are at column 33.
(e) THE WORD: the install engineer applies (a) and (b), re-validates, re-assembles, and runs
    `tools\INSTALL_PLAN_R11.md` section 3 with the language ladder v2 - only while no Civ4 process runs.

## 33. Installed (coordinator, 2026-11-29 12:45 UTC)

Round 11 is installed with language ladder v2 and both fixes of decision 32 (`content\r11\INSTALL_R11.md`):
1,720 files, generation r11, `integrate.py check --deep` exit 0 (re-verified by the coordinator), engine rebuilt14.
In the game after the install: all 1,469 Types = staging, the 18 language civics = decision 22, 68 of 68 units hold
their free promotions, Foreign Advisor opens at 1920 without an exception, a copy of the player's save loads and
plays, memory 2,921 / 3,043 MB. Open and accepted: the JB chain test was not repeated on the installed game (files
unchanged since the stage, where it passed); the removal is proved in the sandbox only; the by-hand checks are steps
N1-N8 of the smoke-test list. Staging and pictures stay frozen; a later change is a new round or a named fix.
