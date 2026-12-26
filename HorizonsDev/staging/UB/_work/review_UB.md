# Batch UB - review (r11-rev-u1, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; rulings DECISIONS_R11 7 and 10. Every change went through `_work\gen_ub.py`
(no generated XML touched by hand). Backups of the author's generator / notes: none kept in the batch (the diff is the
block marked `review:` in `gen_ub.py` and the TEXT table).

## 1. Rebuild and checks

| check | before (author's files, re-run 07:00) | after |
|---|---|---|
| `gen_ub.py` | 21 units, 21 art defines, 24 merge entries | 20 units, 20 art defines, 23 merge entries |
| `names_r11.py --batch UB` | 0 clashes | 0 clashes |
| `validate_r11.py staging\UB` (UC staged) | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `role_scan_ub.py` | 45 edges, 0 lost / 0 not later / 0 hidden-line faults | 43 edges, 0 / 0 / 0, **0 windows under 8 columns** (new check) |
| `verify_ub.py` | 0 errors (after the role scan was re-run) | 0 errors, 0 warnings |

`TECH_PLAN_R11.final` does not exist: the plan is partial (decision 9; the weave's last run placed 199 of 212 and is
inserting new era-end columns). Columns below are on `weave\grid_after.tsv` of 05:23. **Re-run after the plan is final:**
`gen_ub.py`, `role_scan_ub.py` (it now fails on any window under 8 columns), `verify_ub.py`, `validate_r11.py staging\UB`.
Every re-timing below went to a LIVE technology, and every window except the Velites' crosses at least one era end, so
the era-end columns the weave inserts can only widen them. Units on round-11 technologies that depend on the plan:
Fire-Pot Throwers, Fire Lancers, Thunderclap Trebuchet (TECH_HZ_FIRE_LANCES x51 via `prefer`; if the plan drops or moves
it, the generator falls back to Alchemy x50 - windows 19 / 13 / 12, all fine).

## 2. Rulings applied

**8-column rule** (decision 10, general rule). On the new grid six units had a short window; `role_scan_ub.py` now
prints the window of every new unit and counts those under 8 (`verify_ub.py` fails on any).

| unit | plan technology (x) -> target (x) | window | action |
|---|---|---|---|
| Velites | Military Training 36 -> Skirmisher 41 | 5 | re-timed to TECH_HZ_CENSUS 33 (round 8, last Ancient column; velites were the youngest and poorest citizens of the census rolls): window 8 |
| Legionary | Citizenship 42 -> Swordsman 48 | 6 | re-timed to TECH_CONSTRUCTION 38 (the legion entrenched and fenced its own camps): 10 |
| Huscarls | Vassalage 48 -> Heavy Axeman 53 | 5 | **dropped**: no earlier technology fits an 11th-century household guard of strength 10, and the Cultures module already has the subject as a live unit, `UNIT_HUSKARL` "Huskarl" (Goth culture, Iron Working x36, -> Swordsman; the planner's duplicate search looked for "huscarl"/"housecarl" only). The Axeman keeps its live edge alone |
| Ingeniators | Engineering 48 -> Gear Mechanic 54 | 6 | re-timed to TECH_MACHINERY 43 (master of machines, ingenia): 11 |
| Vigiles | Fire Brigades 48 -> Guard 55 | 7 | re-timed to TECH_SANITATION 43 (Augustan city services: water ready in every house against fire): 12 |
| Khabir Guides | Surveying 49 -> Adventurer 56 | 7 | re-timed to TECH_WEATHER_LORE 43 (the desert guide's knowledge of wind and sky): 13 |

All other windows: Corvee 50, Korynephoroi 12, Almogavars 17, Fire-Pot 18, Fire Lancers 12, Thunderclap 11, Frumentarii
10, Barid 11, Hippiatroi 10, Horse Leeches 15, Border Reivers 14, Ghulams 15, Epibatai 31, Midwives 11, Falconers 11.

**Role scan on the new grid**: 43 edges, no role lost, every target later, no live source hidden earlier than today
(23 merged live sources: same hiding column as before, the Ancient Rocketeer one column LATER through its second
target). 5 losses are inherited from the live line (the live source loses the same at the same target).

**Gate check** (decision 7.4). The author's gate line per edge (`role_scan_ub.txt`, notes 5) is right; three checked by
hand against the XML (live as merged / staged):
- Thunderclap Trebuchet -> Bombard: Bombard = `BonusType` iron wares, `PrereqBonuses` sulphur, `PrereqAndBuildings`
  cannon forge; the Trebuchet = sulphur + siege weapons workshop. The target needs iron wares and a cannon forge the
  source does not: the Trebuchet stays trainable in a city without them (hidden later or never, never earlier). As stated.
- Khabir (Caravan) Guides -> Adventurer: Adventurer = `BonusType` horse + `PrereqAndBuildings` horse trainer; the
  guides need nothing. Without horses or a trainer the guides never hide. As stated.
- Vigiles -> Guard: Guard's `PrereqOrBuildings` lack the Town Patrol that the Vigiles' list (copied from the Patrols)
  has; in a city with only a Town Patrol the Vigiles stay. As stated.
No edge has the reverse case (a source gate its target lacks that would hide the source where it could still train).

**Epibatai -> Sea Soldiers (UC)**: the UB side is sound (window 31, amphibious free promotion of the Marine, a gate the
target adds - sulphur and firearms - only lengthens the window). The UC side: see `staging\UC\_work\review_UC.md`;
the edge is kept.

## 3. Merge entries into EARLIER PACK units (never tried in the game) - bench test items

The zDepend file sorts after the `Horizons_*` module files, so these merge onto the pack units after they load
(UNVERIFIED in the game). Each restates only `FormationType` = FORMATION_TYPE_DEFAULT; none of the three units has
`CivilizationNames`, `ExtraHoverText` or `iAttack/DefenseCombatModifier` (`verify_ub.py` checks this against the live
entries), so nothing else is lost:
1. `UNIT_HZ_BEMATIST` (batch MA) + UnitUpgrades `UNIT_HZ_KHABIR_GUIDES` - test: the Bematist still shows its own
   pedia / art / formation and lists both the Adventurer and the Caravan Guides as upgrades.
2. `UNIT_HZ_HUNNIC_SIEGE_TOWER` (batch MU) + `UNIT_HZ_THUNDERCLAP_TREBUCHET` - same test; also its bombard and cargo.
3. `UNIT_HZ_HOUNDSMAN` (batch UA) + `UNIT_HZ_FALCONERS` - same test; its dog figures (extra mesh groups) unchanged.

## 4. Facts (step 3)

The helpers' saved reports for this batch: `research\factfetch\fetch_010_a23792e021.md` (fire lance, thunderclap
bomb, Greek fire, Hippiatrica, Jordanus Ruffus, farriers) and `fetch_011_affbdd73c8.md` (velites, vigiles,
frumentarii, almogavars, barid). Their author had not seen them. In addition I fetched (plain-text extracts, English
Wikipedia unless named; 2026-11-28): Velites, Vigiles, Polybius 6.21-22 (LacusCurtius, Paton), Excubitorium (Italian
Wikipedia), Pisistratus, Areithous, Marian reforms, Roman legion (+ search: Imperial Roman army, Veteran), Giza pyramid
complex, Shuihudi Qin bamboo texts, Mit'a, Fire lance, Siege of De'an, Heilongjiang hand cannon, Thunder crash bomb,
Wujing Zongyao, Greek fire, Frumentarii, Barid, Ibn Khordadbeh, Mamluk Sultanate, Hippiatrica, Giordano Ruffo, Dover
Castle, James of Saint George, Villard de Honnecourt, Border reivers, Ibn Battuta, Trans-Saharan trade, Ibn Battuta's
Rihla (Fordham Internet Medieval Sourcebook, Gibb's translation), Ghilman, Trireme, Decree of Themistocles, Battle of
Lade, Sicilian Expedition, Thucydides 6.43 (Perseus, Crawley), Kahun Gynaecological Papyrus, Soranus of Ephesus,
Midwifery, Women's medicine in antiquity, Shiphrah and Puah, Phaenarete, De arte venandi cum avibus, Falconry.

Every correction the helpers found is now in the texts:

| unit | was | now (source) |
|---|---|---|
| Velites | "Livy dates the name to Capua"; wolf skin "Polybius" (helpers: not on the page) | Capua 211 BC stated without Livy (Velites); the wolf's skin, sword, javelins, three-foot shield and the bending head confirmed in Polybius 6.21-22 itself |
| Vigiles | "seven cohorts of freedmen"; "their numbers grew to about seven thousand"; prefect judged cases; ladders | recruited at first from slaves, almost all freedmen by AD 22; the disputed 6,000 / 7,000 figure dropped; equipment as the page lists; sub-stations of 40-50 men; the Trastevere guard-house of the 7th cohort found 1865-66 with inscribed walls (Excubitorium) |
| Frumentarii | "as Aurelius Victor records"; "arrest suspects, carry out sentences"; "extortion" | Aurelius Victor and the unconfirmed duties dropped; Diocletian, castra peregrina, princeps peregrinorum, Hadrian's spying (Historia Augusta quoted on the page) confirmed; grain, messages, money as the page gives |
| Almogavars | "bread, water and wild herbs"; "rawhide sandals, leggings, short sword" | Desclot as the page quotes him: tunic or shirt, leather breeches and sandals, a good knife, a lance and two spears, two days without eating, herbs of the fields; 30 March 1282, Caltabellotta 1302, Roger de Flor's 4,000 in the Catalan Company, Muntaner |
| Barid Officers | Ibn Khurradadhbih "a director of posts"; Mamluk carrier pigeons | he headed the post and intelligence service in the Jibal, later at Samarra and Baghdad (Ibn Khordadbeh); pigeons not found anywhere - dropped from the pedia and from the art brief; "prices of grain" -> "prices of essential goods" (Barid) |
| Fire Lancers | silk banner of Mara (not found); "Heilongjiang hand-gun of about 1288" | "a painting from Dunhuang of about 950" (the helper read the caption); De'an 1132, Chen Gui, Li Heng's rebels, sky bridges, lances held by two men, towers burned (Siege of De'an); metal barrels by the late 13th century; the hand-gun "no later than 1288", found 1970 (Heilongjiang hand cannon) |
| Thunderclap Trebuchet | WZY bomb "of bamboo and paper" (helper: paper casing is the 1161 account); "heard more than thirty miles" | WZY: dry bamboo, gunpowder, thirty pieces of broken porcelain wrapped into a ball; Kaifeng 1126 at night; the 1129 order for trebuchets on warships; 1232 iron bomb heard a hundred li; cowhide screens (Thunder crash bomb) |
| Fire-Pot Throwers | "Byzantine writers of about 900"; "hand-thrown"; the scroll "shows a bomb bursting among the defenders" | Byzantine sailors threw pots and grenades of Greek fire; Leo VI's Tactica describes grenades (no date); WZY huoqiu launched by trebuchet, grenades and smoke bombs; Japanese accounts of iron bombs that left the defenders dizzy and confused; the scroll "depicts" a bomb |
| Hippiatroi | the Hippiatrica's date (author already fixed); Apsyrtus on the Danube, his letters, his subjects; "fullest body of veterinary knowledge" | Apsyrtus' service and the subject list removed (not confirmed); the seven sources, 5th-6th century, two more in the 10th, 22 manuscripts, incantations and Cheiron as on the page |
| Horse Leeches | "in the middle of the century"; "in the imperial stables" | dropped; six parts of the book; family in Frederick II's service; 173 manuscripts and the translations; farriers 1356 |
| Huscarls | Stamford Bridge / Bayeux axe from memory | unit dropped |
| Korynephoroi | Nestor remembers Areithous; "broke the ranks with a mace" | Areithous the club-bearer with an iron club, trapped in a narrow defile by Lycurgus (Areithous); Peisistratos as the page tells it ("attacked outside the town") |
| Legionary | pilum "shank bent" | dropped; Marius 107 BC and the capite censi, ten cohorts of about 5,000, Marius' mules (Marian reforms); camps entrenched and stockaded (Polybius 6); sixteen years in 13 BC, later twenty (search: Imperial Roman army, Veteran) |
| Corvee | "conscripted farmers working in rotation" (the page says the workers came of their own free will - disputed) | "organised crews of craftsmen and labourers"; Herodotus' three-month shifts stated as his; sleeping quarters, bakeries, breweries, cemetery; Shuihudi 1975; mit'a roads, bridges, terraces |
| Ingeniators | Ailnoth in the Pipe Rolls; "the word engineer comes from it"; Villard's trebuchet of c. 1230 | Ailnoth and the etymology dropped (the Ingeniator page is 404, nothing else found); Maurice built the keep while Henry II spent heavily on Dover 1179-1188; James of St George, Conwy / Harlech 1283, Beaumaris 1295, constable of Harlech 1290; Villard's sketchbook (13th century) draws lifting devices and a water-driven saw |
| Border Reivers | quilted jacks and steel caps; autumn raids; hangings | jacks of plate and steel bonnets, light lances, swords, later pistols; raiding in the early winter; after 1603 families broken up and banished, some to the Ulster plantation; families reduced to Armstrongs and Grahams (both on the page) |
| Khabir Guides | "each called a khabir"; "if the takshif died the caravan was lost" | the word khabir is on no fetched page: display name now "Caravan Guides" (Type and art id unchanged); well-paid Berber guides (Trans-Saharan trade); the takshif passage now follows Gibb's translation; February 1352, 25 days to Taghaza, Iwalatan / Oualata, water four days out, two months for the crossing |
| Ghulams | "freed into service"; "mail and lamellar, lance, mace and composite bow" | the word means boys or servants; taken in war or raids, above all Turkic; lance, hardiness and horsemanship; the 836 riots and Samarra, four caliphs killed in the 860s; Samanids, Ghaznavids, Seljuks, Mamluks, Safavid slave soldiers (Ghilman) |
| Epibatai | decree figures and Thucydides from memory; "armed at the expense of the state" | decree: ten marines aged twenty to thirty and four archers per ship, authenticity debated (Decree of Themistocles); 10-20 per ship, seated on deck, 40 at Lade for Chios (Trireme); 700 thetes as marines (Thucydides 6.43 itself); "armed at the state's expense" dropped |
| Midwives | Kahun "about 1800 BC, among the oldest"; Soranus' qualities from memory | c. 1825 BC, the oldest known Egyptian medical text; Soranus' qualities as the Midwifery page quotes his Gynaecology; Phaenarete and the Theaetetus; Shiphrah and Puah (Exodus 1.15-21) |
| Falconers | origin on the steppe; "corrected earlier writers" | the saker in Arabia since ancient times, the sport spreading through Europe; observations and experiments, contradicting Aristotle; UNESCO 2010 on the nomination of eleven countries |

No quotations in this batch (units carry no quote). No text names its own technology or an era; the two spy Help texts
("Spy of the Classical era" at x42, "of the Medieval era" at x52) agree with the plan's eras.

## 5. Text rules, engine sense, art

- Text rules: ASCII, no percent / markup, pedias 133-160 words (checked by `verify_ub.py`), museum-label tone for the
  bombs and fire lances; no living persons; no brand names.
- Engine sense: `diff_ub.txt` re-generated; every difference is the author's justified list (notes 2) plus the five new
  `PrereqTech` values. Spies are human-only as their clone and say so in Help. No food / population effects. Sulphur and
  iron wares gates are those of the target line.
- Art: 20 one-line briefs (shape, material, setting); the Barid brief's carrier pigeon replaced by a relay horse.

## 6. Open

1. Re-run the four checks after `TECH_PLAN_R11.final` (see 1). The Velites' window is exactly 8 on today's grid; if the
   final plan puts no column between the Census and Siege Warfare and moves either, re-check (fallback: drop the
   Velites, as the Huscarls).
2. Bench: the three pack-unit merge entries of section 3.
3. For the coordinator: the plan row UB05 (Huscarls) stays in `UNITS_PLAN_R11.tsv`; `verify_ub.py` knows it as DROPPED.
