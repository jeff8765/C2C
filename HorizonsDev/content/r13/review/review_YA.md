# Review of batch YA (Act II: 30 epoch stories, 12 epoch buildables) - r13-rev, 2026-12-05

**Verdict: shippable once three things are done; none of them is in the mechanics.**
1. Two stories retell content that already exists. They must be replaced (For the author 1 and 2).
2. A design decision is owed on epoch builds that are still in production when the epoch ends (section 3, For the author 3).
3. Everything else is sound: facts, gates, columns, event mechanics, wonder numbers and texts.

I made six simple fixes (Y1-Y6) through the generator and re-ran it: ERRORS 0, WARNINGS 0.
- The validator reports exactly the 4 known R13-EPOCH errors for the SEEN gates (output in `content\r13\review\validate_YA_after.txt`).
- These 4 errors are a validator issue, not a batch issue (section 2).

Files I wrote:
- this paper;
- `fix_ya.py`, which applies Y1-Y6 to `staging\YA\_work\gen_ya.py`;
- `gen_ya_before_review.py`, the generator before my fixes (to revert: copy it back and re-run the generator);
- `nw_values.py`, the National Wonder yardstick for section 4.

Nothing else was touched. I never started the game.

## 1. Facts

I fetched my own sources (Wikipedia extracts in `content\r13\review\src\`, 46 pages) for every story and pedia. For three subjects I could not fetch a page and read the author's copies in `staging\YA\_work\src` instead:
- Columella 1.1 (LacusCurtius);
- the Pederson 2014 Mongol paper (PMC);
- the swissinfo and physorg articles on the Fiesch vow.

### Fixes applied (through `gen_ya.py`)

| # | where | was | now | why (source) |
|---|---|---|---|---|
| Y1 | L2 Age named by a cave | "the drought of about 2200 BC, when the cities of the Indus thinned out and their people moved east" | "... which some link to the thinning of the Indus cities as their people moved east" | Meghalayan / 4.2-kiloyear event: the drought "may also have initiated" the Indus collapse, which is usually dated later, about 1900 BC. Told as disputed. |
| Y2 | W_THERA Century in dispute | "tree-ring scientists found an error of a few decades" | "reported a possible error of a few decades" | Minoan eruption: "reported a possible offset of a few decades" |
| Y3 | L6 Beam HH-39 | "cliff houses of Mesa Verde were built in the 13th century" | "built in the late 12th and the 13th centuries" | Mesa Verde NP: "toward the end of the 12th century, they began to construct the massive cliff dwellings" |
| Y4 | L7 Vow against the glacier | "and they kept it with a yearly procession" | "and since 1862 they have also held a yearly procession" | swissinfo 2009: the vow dates from 1678, but "Since 1862 the locals have also held an annual procession" |
| Y5 | Summit Station pedia | "the deepest yet recovered anywhere" | "at the time the deepest recovered anywhere" | GISP2: "the deepest ice core recovered in the world at the time" (Vostok and Dome C are deeper today) |
| Y6 | Help line of the 6 EPOCH-gated items | "Can only be begun while X lasts. Once built it stays when the epoch ends." | "Can only be built while X lasts. Work still unfinished when the epoch ends stops and waits; once built it stays." | Engine behaviour proven in section 3. "Begun" promised that a started build could be finished, and it cannot. If DT adopts the keep-while-queued rule (For the author 3), revert this line in `help_line()`. |

The SEEN-gated help lines now read "Can only be built once the world has known X", which is equally true.

All six fixes kept body words in range: 76-103 against the limit of 60-120.

### Confirmed against my sources

- **L1:**
  - Barth 1850, Murzuq petroglyphs;
  - Hassanein 1923, Gabal El Uweinat;
  - the African humid period ended 6,000-5,000 years ago;
  - people moved to the Nile and Mesopotamia;
  - abrupt (sea cores) against gradual (pollen);
  - Almasy, October 1933, and his editor's footnotes.
- **L2:**
  - the 180 km "Repeller of the Amorites";
  - refugees moving south about 2170 BC;
  - Akkad's fall due to drought is told as a hypothesis;
  - the Ankhtifi tomb text ("The whole of Upper Egypt died of hunger ... I refused to see anyone die ... gave to the north grain");
  - the Meghalayan stage ratified in 2018 at Mawmluh Cave.
- **W_THERA:**
  - Tempest Stele: Ahmose about 1550 BC, Thebes, "floating ... like the barks of papyrus", "no one able to light the torch", silver, gold, oil, clothing;
  - the Thera link is told as disputed;
  - the 1644 BC Greenland spike's ash matches Aniakchak, not Thera.
- **L3:**
  - Merneptah's letter quoting Ugarit ("severe hunger ... give grain to save my life");
  - Ammurapi to Alashiya: troops in Hatti, ships in Lukka, "seven ships of the enemy", and his towns burned (letter RS 18.147);
  - the threshing-floor letter;
  - juniper rings showing drought about 1198-1196 BC, and midwinter storms moving north of the Pyrenees and Alps.
- **L4:**
  - Saserna via Columella;
  - the Roman Warm Period as a warmth of Europe and the North Atlantic, not a global one;
  - Schnidejoch: hot summer of 2003, more than 400 objects, the yew bow, about six millennia;
  - Ptolemy's weather diary about 120 (rain every month but August, thunder all summer);
  - favourable Nile floods 30 BC to AD 155.
- **L5:**
  - the Procopius quote;
  - up to 2.5 degrees colder;
  - a second eruption in 539/540;
  - the source volcano is unsettled;
  - Cassiodorus in 538 (bluish sun, no noon shadows);
  - "a failure of bread" (Annals of Ulster, and Inisfallen to 539);
  - Baillie's Belfast oaks for 536 and 542;
  - the LALIA named in 2016;
  - the plague link "tenuous".
- **L6:**
  - Erik about 985 and the "favorable name";
  - the Eastern Settlement at about 4,000 at its peak;
  - HH-39 on 22 June 1929;
  - migration south by 1285 after droughts;
  - Mongolia: 1211-1225, fifteen consecutive wet years in a 1,112-year pine record (proposed as a cause, told as such).
- **W_SAMALAS:**
  - Matthew Paris on cold and rain to mid-August 1258;
  - 15,000-20,000 dead reported in London ("15,000 or more" is a fair lower bound);
  - grain imported from Germany and Holland;
  - a mass burial found in the 1990s;
  - the Crete core in 1980, Antarctica in 1988;
  - Samalas named in 2013;
  - the Babad Lombok on palm leaves, and Pamatan.
- **L7:**
  - the Hvalsey wedding, September 1408 (Thorstein Olafsson and Sigrid Bjornsdottir);
  - the Fiesch / Fieschertal vow in 1678 and the 2009 request to the pope;
  - Laki: June 1783, eight months, at least a fifth of Icelanders dead;
  - Gilbert White's "blank as a clouded moon";
  - Franklin's conjecture (he was in France at the time).
- **W_TAMBORA:**
  - April 1815;
  - June snow in New England;
  - the Gietro ice dam, Venetz, and the June 1818 flood that killed forty;
  - Drais, 12 June 1817: Mannheim to the Schwetzinger Relaishaus, "a little more than an hour";
  - the horse deaths, with the motive told as a guess.
- **L8:**
  - the 1814 fair: four days from 1 February, the elephant;
  - the old bridge's piers removed in 1831;
  - Foote 1856: "much heated ... many times as long in cooling", "high temperature", read by Joseph Henry, Tyndall in 1859;
  - Callendar 1938: a steam engineer, 50 years of land warming;
  - Simpson's "coincidence";
  - "return of the deadly glaciers".
- **Pedias:**
  - Roda Nilometer: 715, 861, al-Mutawakkil, al-Farghani; 28 percent of years short in 622-999;
  - Medinet Habu: more than 7,000 m2 of reliefs, the year-8 text "from Hatti";
  - Via Claudia: 15 BC Drusus, AD 46-47 Claudius, Rabland and Cesiomaggiore;
  - English wine: Northamptonshire and Lincolnshire, more than 40 Domesday vineyards, the Eucharist, Bordeaux claret;
  - Brattahlid: "the steep slope", Thjodhild's church found in 1961, 144 burials, Kujataa 2017;
  - L'Anse aux Meadows: eight buildings, more than 800 objects, butternuts, 993 giving 1021, UNESCO 1978;
  - the frost fairs: 1683-84 with two months of ice, Evelyn's "carnival on the water", Croom's cards, Charles II, fuel for the poor;
  - Bruegel 1565: five of the series survive, the fox, the Kunsthistorisches Museum;
  - the Ice Palace: 1739-40, Yeropkin, Krafft, the Ottoman victory, ice elephant, mock wedding;
  - Summit: 3,216 m, April 1989, bedrock 1 July 1993, 3,053 m;
  - Hohenheim: 1818, William I, 18 students and three professors, the oldest university in Stuttgart;
  - the Cannstatt festival on 28 September 1818 after the famine;
  - the Rhone Glacier: about 1,300 m in 120 years, about 60 percent of its volume since 1850;
  - glacier retreat to about 1940 and faster since 1980; black carbon in the Alps.

### Duplicates found

- **L1 "Cave of Swimmers" retells FD's World Wonder of the same name.** `staging\FD\_work\gen_fd.py` line 704 tells the same anecdote: Almasy, October 1933, his editor's footnotes. My FD review already asked that YA not retell it. In an Ice Age game the player meets both. Must be replaced (For the author 1).
- **L8 "Receiver much heated" retells a live story.** It is the same as the live batch ZG's `EVENTTRIGGER_HZ_ZG_E04_GLASS_CYLINDERS`, which is installed (`Assets\XML\GameText\Modules\Horizons\Horizons_ZG_CIV4GameText.xml`). That story has the same experiment, the "high temperature" quote, Joseph Henry and Tyndall. Must be replaced (For the author 2).
- Checked and clean:
  - none of the 12 buildables duplicates a live building;
  - live mentions are only passing: Medinet Habu in HA, nilometers in general in KE, Tambora as background to CT's Villa Diodati story;
  - no other story subject is live: Laki, Thames fairs, 536, Hvalsey, Erik, Douglass, Samalas, Ugarit, Ankhtifi, Schnidejoch, Saserna, Fiesch, Gietro, Drais, Callendar, Tempest Stele.

## 2. Point (a): column 35 or later, and every buildable behind a marker

Tech columns come from my own lookup in `content\r13\research\save_techs_r13.tsv`. None of these techs is known to the player in the save, and none is disabled.

| item | tech | column | gate |
|---|---|---|---|
| Via Claudia Augusta | Road Building | 37 | EPOCH_L4 |
| Northern Vineyard | Calendar | 38 | EPOCH_L4 or EPOCH_L6 |
| Temple of Ramesses III | Historiography | 40 | SEEN_L3 |
| Brattahlid | Thing Assemblies | 48 | EPOCH_L6 |
| Nilometer of Roda | Surveying | 49 | SEEN_L2 |
| L'Anse aux Meadows | Rudder | 49 | EPOCH_L6 |
| Frost Fair | Trade Fairs | 59 | EPOCH_L7 |
| The Hunters in the Snow | Oil Painting | 62 | EPOCH_L7 |
| Ice Palace | Divine Right | 64 | EPOCH_L7 |
| Hohenheim Academy | Research Universities | 79 | SEEN_W_TAMBORA |
| Glacier Survey | Photography | 79 | EPOCH_L8 |
| Summit Station | Climate Models | 110 | SEEN_W_SAMALAS |

- **Columns:** all 12 sit at column 37 or later, so rule 14 holds. The generator's `cc` figure (34-83) is the cost column used for pricing, not the tech column.
- **Gates:**
  - Every BuildingInfo names its marker. Eleven use `PrereqInCityBuildings` and the Vineyard uses `PrereqOrBuildings`.
  - All 8 marker Types are in DT's `MARKERS` (`staging\DT\Python\Contrib\HzDeepTimeData.py`).
  - All 8 are listed in `markers_for_DT.tsv`.
- **The SEEN gates are within the decisions.** Decision 11 provides a second marker `..._SEEN_<id>` "where the item says 'because it happened'". The four SEEN items are exactly such items:
  - the Nilometer measures the floods after the Great Drought;
  - Ramesses III's temple records the crisis;
  - Summit Station finds the eruption of Samalas;
  - Hohenheim was founded because of the Tambora famine.
- **The 4 validator errors** come from `validate_r13.py` R13-EPOCH accepting only `_EPOCH_`. The tools agent is correcting that.
- **Running game:** DT marks L1, L2 and Thera past at activation, so `SEEN_L2` is granted at once. The Nilometer then waits only for Surveying (column 49).

## 3. Point (b): what the engine does when an EPOCH marker is withdrawn

Source: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources` (rebuilt15b).

### A building in production is dropped from the queue, and its hammers are frozen

1. **The prereq test runs while continuing.**
   - Every city turn, `CvCity::doTurn` calls `doCheckProduction()` (`CvCity.cpp` 1335).
   - It walks the whole queue and pops every order for which `canContinueProduction` is false (16360-16366: `popOrder(iI, false, true)`).
   - For a building, `canContinueProduction` = `canConstruct(eBuilding, bContinue=true)` (3200-3207). `bTestVisible` stays false.
   - So the PrereqInCityBuildings test runs (2900-2914, `isActiveBuilding` of each prereq). It also runs for the OR list (2932-2945).
   - It runs because these items have a PrereqTech, so the hidden-building rule `bTest = !bTestVisible` is true.
   - The test is waived only if:
     - the marker is obsolete, which is impossible: markers carry no ObsoleteTech;
     - the call passes `bIgnoreBuildings`, which only `CvPlayer::found` does.
2. **The order is removed, but the hammers are not.**
   - `popOrder(..., bFinish=false)` (15843-15860) zeroes nothing. It only converts the progress when the building names a `ProductionContinueBuilding`, and no YA item does.
   - The progress stays in `m_progressOnBuilding`.
   - A human city whose queue empties gets the "choose production" prompt.
3. **The frozen stock decays slowly, for humans only.**
   - `CvCity::doDecay` (16464-16500) returns at once for AI players, so their stock is kept forever.
   - For humans, once the building has not been in production for more than `BUILDING_PRODUCTION_DECAY_TIME` (8) x speed percent / 100 turns, it loses ceil(stock / speed percent) per turn (`BUILDING_PRODUCTION_DECAY_PERCENT` 99).
   - At Snail (600) that is a 48-turn grace, then about 1/600 of the stock per turn.
   - So in practice the hammers are kept, but they can only be used if the same marker comes back.
4. **Which items can get their hammers back:**
   - Only the **Northern Vineyard**. Its OR gate covers L4 and L6, so a vineyard cut off by L5 resumes with its hammers in L6.
   - Via Claudia (L4), Brattahlid and L'Anse aux Meadows (L6), and Frost Fair, Hunters and Ice Palace (L7) never get their epoch back. Their hammers are lost in effect: up to 2,640 for the Ice Palace, silently, for humans and AI alike.
   - Glacier Survey's EPOCH_L8 is never withdrawn today, because L8 is the last state in `STATES`.
   - SEEN gates are never withdrawn, so the 4 SEEN items carry no risk.

### A building already built keeps working

- A building's effects depend only on `isActiveBuilding` = `hasBuilding && !isDisabledBuilding` (`CvCity.cpp` 14283-14287).
- Disabling comes only from replacement buildings and religion prereqs (14340-14392, 14900-14918). It never comes from in-city prereqs.
- The only per-turn re-checks of prereqs that remove a building are:
  - auto-build buildings (`doAutobuild`, 1488-1525);
  - property buildings (`checkPropertyBuildings`, 1530-1560).
- YA's items are neither, so a finished Via Claudia, Brattahlid or Ice Palace keeps all its effects after its epoch ends. The pack's own `hzGetDependents` (`CvBuildingInfo.cpp` 1561) is only used for AI valuation.

### What the design should do (my recommendation)

- **World Wonders (5 EPOCH-gated): DT keeps the marker while the build is queued.**
  - When DT withdraws `EPOCH_X` from a city, it should skip any city where some building whose gate names `EPOCH_X` is in the queue: `CyCity.getFirstBuildingOrder(iBuilding) != -1`, exported in `CvPythonCityLoader.cpp` 47.
  - DT re-checks those few cities in its per-turn pass and withdraws the marker once the order has finished or left the queue.
  - This keeps the epoch window, which is the point of Act II (decision 16), and loses nobody's hammers.
  - The side effect is small: while the marker is held, that one city could also start the other items of the same epoch. That is acceptable, or DT can hold the marker only for the queued item's sake and never for new orders (not needed).
  - The forecast of an epoch's end (DT already forecasts every state) should name the city's queued epoch builds.
  - If DT's owner does not want to code this, the fallback is to gate the 5 WWs on `SEEN_<state>` instead of `EPOCH_<state>`. That is safe and needs no Python, but the wonders stay buildable after the epoch, which weakens the "window" story.
- **The two regular buildings (Vineyard 234 hammers, Frost Fair 380): keep EPOCH.** The loss is small, the Vineyard gets its hammers back in L6, and Y6's help line now tells the truth about it.
- **Glacier Survey:** keep EPOCH_L8 for now. If Act III ever adds a state after L8, it needs the same treatment.

## 4. Point (c): the two National Wonders

The aim of 1.5-2 x the core era median is the World Wonder yardstick. National Wonders are cheap, so their value per 1000 hammers is naturally higher. I measured the live National Wonders with the same model (`tools\wonder_rebalance.py`), using my `nw_values.py` (iMaxPlayerInstances 1, value per 1000 hammers, by the era of the effective PrereqTech):

| era | live NWs | median | 75th percentile | max |
|---|---|---|---|---|
| Renaissance | 50 | 18.1 | 31.1 | 84.8 |
| Industrial | 59 | 18.5 | 25.1 | 80.2 |

Examples of live Industrial NWs:
- `BUILDING_NATIONAL_PARK` 38.8
- `BUILDING_HZ_ORNAMENTAL_HERMITAGE` 51.3
- `BUILDING_HZ_LEGACY_IRON` 80.2

YA's two NWs measure:
- Hohenheim Academy: 1,260 hammers, 12.98 per 1000 (2.30 x the WW median);
- Glacier Survey: 1,260 hammers, 14.27 per 1000 (2.53 x).

Both sit **below** the live Industrial NW median (18.5), so they are not over-strong.
- Hohenheim's +10 percent worker speed is empire-wide (`CvPlayer.cpp` 7559, player-level) and is modest.
- Glacier Survey's ice and tundra commerce is situational.

**Judgement: keep both as they are.** The 2.3-2.5 x figure only looks high because it is measured on the wrong yardstick.

## 5. Event mechanics

- **Scope and trigger:**
  - All 30 triggers have `bPickCity`, `iWeight -1`, `PythonCanDo canDoHzDeepTimeStory` and `iPercentGamesActive 100`.
  - DT's lane (`storyCanDo`): turn % 8 == 5, rank x 8 turns after the state's begin, one story per player per turn.
  - Every body and every choice speaks of `%s2_city` (city scope).
  - Population floors follow MIN_POP: 3 / 4 / 5 / 6 / 8 by era.
- **Obsolete techs** follow KE's rule (the era gateway two eras on). Every window is longer than the state it serves:
  - era 1 states, L1-L3 (columns 24-38): obsolete at Medieval Lifestyle, column 47;
  - era 2, L4-L5 (38-50): Renaissance Lifestyle, 61;
  - era 3, L6-L7 (50-76): Industrial Lifestyle, 78;
  - era 4, Tambora (76): Atomic Lifestyle, 96;
  - era 5, L8 (80): Information Lifestyle, 120.
  - The tightest is L7's "after" story (Dry Fog). It is open from column 58 and goes obsolete at 78, which is enough.
- **Rewards** are exactly KE's tables by era:
  - gold 70+40 / 150+80 / 200+100 / 500+250 / 900+400 random, speed-scaled;
  - culture 120 / 180 / 200 / 500 / 650, not speed-scaled, as in KE;
  - or one free specialist.
  - No reward exceeds KE's ceilings.
- **Trade-offs:** each story offers 2-3 rewards of different kinds (gold, culture, a specialist), never two of the same kind. There are no costs, which is the same pattern as FD and KE.
- **Stacking:** one story per player per turn by DT's lane, so nothing stacks.

## 6. Wonders: numbers, duplicates and tech fit

- **World Wonder values** are 1.02-1.56 x the era median, inside 1.0-1.6. The highest is the Ice Palace at 1.56.
- **Costs** follow the cost-level rules by cost column. The generator self-check and the validator found nothing.
- **Regular buildings:**
  - Vineyard: 234 hammers for gold 2, culture 1, happiness 1;
  - Frost Fair: 380 hammers for gold 3, culture 1, happiness 2, river only, L7 only.
  - Both are ordinary C2C sizes. The x2.3 / x3.1 figures are again the WW yardstick.
- **Duplicates:** none among buildings (section 1).
- **Tech fit is good throughout:**
  - Nilometer at Surveying; Ramesses III at Historiography; Via Claudia at Road Building;
  - Brattahlid at Thing Assemblies; L'Anse aux Meadows at Rudder (with bWater); Frost Fair at Trade Fairs (with bRiver);
  - Hunters at Oil Painting; Ice Palace at Divine Right;
  - Summit at Climate Models; Hohenheim at Research Universities; Glacier Survey at Photography (repeat photography of glaciers).
  - The Vineyard at Calendar is acceptable: wine techs sit before column 35.

## 7. Texts

- The validator's text checks pass: ASCII, no percent sign, no raw `<`, `>` or `&`. Popup bodies are 76-103 words.
- There are no living private persons. Thorstein and Sigrid died in the 15th century, and named scholars are historical figures.
- There are no brands.
- Disputed science is told as disputed throughout: Akkad, Thera, the Indus (now with Y1), the swimmers' meaning, the Hittites, the scope of the Roman and Medieval warmth, the 536 volcano, LALIA effects, the Mongol rain, the end of Norse Greenland, and Drais's motive.
- One small mismatch between a choice and its reward (For the author 4).

## For the author

1. **Replace L1 "Cave of Swimmers".** It retells FD's wonder pedia (`gen_fd.py` line 704: Almasy, October 1933, editor's footnotes). Pick another green-Sahara anecdote and check it against FD's `dup_index_fd.json`, the FD tables and the live texts first.
2. **Replace L8 "Receiver much heated".** It retells the live `EVENTTRIGGER_HZ_ZG_E04_GLASS_CYLINDERS` (batch ZG): Foote, Joseph Henry, Tyndall.
   - These are already live, so avoid them: Arrhenius (a tech quote and a Great Person), Keeling (CC), Milankovic (CZ).
   - Grep `Assets\XML\GameText` and `staging` before choosing.
   - YA's own duplicate check evidently does not cover installed event texts. Worth extending.
3. **Decide the production rule for epoch builds** (section 3). My advice:
   - DT keeps `EPOCH_X` in a city while a building gated on it is in the queue (`getFirstBuildingOrder`), and the forecast names those builds;
   - if not, gate the 5 WWs on `SEEN_X`.
   - This needs a word with DT's owner (`r13-eng`).
   - If the keep-while-queued rule is adopted, revert Y6's wording in `help_line()` to "Can only be begun ...".
4. **L2 Ankhtifi**, choice 1 "Fill the granaries in the good years." gives a Priest. A Merchant, or culture, would match the words better. (Minor.)
5. **Bring `factcheck_YA.md` and the facts strings in `gen_ya.py` in line with Y1-Y5.** For example, line 460 still says "Mesa Verde dated to the 13th century".
