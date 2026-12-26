ACCEPTED (after fixes, 2026-11-15) - all six findings fixed and re-checked (section "Re-check" at the end)

(First verdict, 2026-11-15 00:10: ACCEPTED WITH FIXES - 1 BLOCKER (one sentence of history), 5 FIX, notes.)

# Review of batch WC (twenty-four native cultures)

Reviewer: r8-rev-world. Read: `notes_WC.md`, `_work\wc_table.py`, `_work\gen_wc.py`, `_work\verify_wc.py` (rules),
`_work\diff_wc.txt`, all seven staged files, every text. Live models read: `BUILDING_CULTURE_MAORI`, all 399 live
culture bonuses, `UNITCOMBAT_CULTURE_MAORI`, `ART_DEF_BONUS_MAORI`, the 20 live units with a hurry-production caravan
action, the live sea traders. Engine read: `CvUnitInfo.cpp` 5935-5960, `CvXMLLoadUtilitySet.cpp` 817,
`CvTeam.cpp` 1993-2020, `C2C_CIV4UnitSchema.xml` (UnitInfo order), `tools\integrate.py` `gather()`.
My scripts (read-only, re-runnable) and outputs: `content\r8\review\_work\r8-rev-world\` - `wc_bonus_census.py`,
`wc_units.py`, `wc_hurry.py`, `wc_cols.py` (wonder tech / unit tech / obsolete tech per culture), `wc_seatrade.py`,
`val8_WC.txt`.

Runs (2026-11-14 23:40):
* `verify_wc.py` -> `2108 checks passed, 0 failed`.
* `names_r8.py --batch WC` -> `0 clash(es)`.
* `validate_r8.py staging\WC` -> **crashes** (RecursionError: `Report8.__init__` calls `HV.Report.__init__`, which line
  304 has replaced by `Report8` itself). Reported to `r8-tools-val`. I ran it through a wrapper that patches only
  that call (`_work\r8-rev-world\run_val8.py`): `ERRORS: 48  WARNINGS: 24` - the 48 are finding 2, the 24 are the
  decided "no splash" warnings. validate_r8 knows the UnitCombatInfo kind: no file-name warning any more.

## Findings

1. **BLOCKER - false history (one sentence).** `wc_table.py`, MOSSI, unit pedia (`UNIT_HZ_MOSSI_CAVALRY`):
   "in the fifteenth century raiders called Mossi took Timbuktu and sacked Walata". The Mossi sack of Timbuktu is
   fourteenth-century (the Tarikh al-Sudan places it under Mansa Musa's successor; dated 1337 or about 1343); only
   Walata (1480) is fifteenth-century. Wikipedia's "Mossi Kingdoms" lumps both into the 15th century - that line is
   the error. Write: "raiders called Mossi sacked Timbuktu in the fourteenth century and Walata in 1480, though
   historians debate who those raiders were." (Sources: africanhistoryextra.com "The Mossi States"; Walata 1480 in
   the same and in "A history of the south-western Saharan towns".)

2. **FIX - engine / validator gate.** 48 ERRORs `BONUS_HZ_<X> missing <TechReveal>` / `<TechCityTrade>`. The notes'
   claim "like every live culture resource" is half right: of the 399 live culture bonuses 208 carry neither tag and
   **191 carry `<TechReveal>NONE</TechReveal><TechCityTrade>NONE</TechCityTrade>`** (e.g. BONUS_ABBASID - and
   BONUS_BATAVIAN and BONUS_BATEK, two of your own model cultures). The engine reads both forms as NO_TECH
   (`CvTeam::isUnitBonusEnabledByTech` reads `getTechCityTrade()`; "NONE" and an absent tag both give -1), so the
   behaviour is identical. Emit the NONE pair after `ArtDefineTag` (the live order) in `bonus_xml()`: the validator
   then passes, and `assemble.py` will not stop on this batch.

3. **FIX - play: a production pump.** `UNIT_HZ_IGBO_UKWU_BRONZECASTERS`: the clone UNIT_ZENU_GOLDSMITHS (Engineering,
   cost 270, hurry-production action 216, iBaseTrade 75) was moved to Metal Casting at cost 130 but keeps the action's
   216 and the trade 75: the unit delivers 1.66 times its own cost in hammers. All 20 live units with
   MISSION_HURRY_PRODUCTION_CARAVAN deliver 0.63 to 0.90 of their cost (`wc_hurry.py`; Zenu, Aksum, Odawa, Myrh,
   Arjos, Copena exactly 0.80). Fix in `gen_wc.unit_entry()`: whenever the cost is rescaled, scale the action's
   `ADAPT_BUILDING_AND_UNIT_COSTS` Constant and `iBaseTrade` by new cost / old cost (Igbo 216 -> 104, 75 -> 36;
   Marajoara Potters 36 -> 65, 25 -> 45 - today they give only 0.42 of their cost back). Add a checker rule: hurry
   amount / iCost <= 0.90.

4. **FIX - play: a unit no one can ever train.** `UNIT_HZ_RYUKYUAN_TRADE_SHIP` goes obsolete at Astrolabe (cost
   column 51), but its resource only exists once the culture wonder stands, at Compass (column 49): a two-column
   window, and none at all in the player's Transhuman game or for any AI past Astrolabe. Leaving the unit on Writing
   does not help - the gate is the resource, not the unit's tech (verify_wc B8 compares ObsoleteTech only with the
   unit's own tech). Fix: clone **UNIT_TRADE_JUNK** instead (the live culture sea trader whose model you already use:
   Chemistry c56, obsolete Submarine Warfare c74, trade 100, cost 372 - an 18-column life after the wonder; your pedia
   text fits it, Ryukyu traded with China until 1879), or move the wonder to a tech well before Astrolabe. Add a
   checker rule: the unit's ObsoleteTech column must lie clearly after the WONDER's tech column. All other 23 units
   pass that test (`wc_cols.py`; smallest windows Marajoara c26 -> c42, Sogdian c31 -> c42, Buganda c31 -> c45).

5. **FIX - text names a resource that does not exist.** The Help of the four renamed cultures says "Trainable only
   with the Majapahit / Shawnee / Tiwanaku / Vijayanagara culture resource", but the resources are called "Majapahit
   Heritage", "Shawnee Heritage", "Tiwanaku Heritage", "Vijayanagara Heritage" in the game. Build the help's last
   sentence from `bonus_name` (as the Strategy text already does).

6. **FIX - date.** URARTIAN unit pedia (`UNIT_HZ_URARTIAN_HORSEMEN`), "When ... Tiglath-Pileser III defeated
   Sarduri II in 745 BCE". 745 is Tiglath-Pileser's accession year; the battle (in Kummuh / near Arpad) is dated
   743 BCE by the Wikipedia articles Sarduri II and Battle of Kummuh and the cuneiform literature (Wikipedia
   "Urartu"'s "first year of his reign (745 BC)" is the outlier). Write "in 743 BCE".

7. **NOTE - engine, all sound.** The 24 wonders have exactly the Maori tag set (+ Strategy) in the live order; the
   forest condition is the live four-feature PrereqOrFeature (19 live culture wonders use the same four), the
   grass / plains one the live PrereqOrTerrain. Bonus art = Maori's (Empty.nif, glyph 145, as all 400). Unit combats =
   Maori's shape; the engine gives each unit its culture sub-combat from its BonusType (`CvUnitInfo.cpp` 5949, read);
   unit-combat files load from modules (`CvXMLLoadUtilitySet.cpp` 817, read). Units: deep copies, BonusType own,
   no foreign culture sub-combat, Help inserted in schema order (Civilopedia, Strategy, Help; no clone has a
   Strategy), upgrade targets live, all models in the art index. Building art defines come from the pipeline
   (AUTHOR_GUIDE: "Do not write art-define XML"); the button ids `hz_culture_<x>` match `art_WC.tsv`.
   **Install worry moot:** `integrate.gather()` copies every `.xml` of `staging\<B>\Modules\Horizons`, so the
   UnitCombatInfos file is installed like any other.
8. **NOTE - play.** Wonder costs follow the house rule (x6 at cost_col); effects identical to the 399 live culture
   wonders; no movie, no popup; in old games they become buildable at once for any civ of the region (AI too) -
   harmless. Unit strengths are the clones'. Moved techs: Buganda canoe 95 -> 65 at Boat Building and Stickball 151 ->
   170 at Athletics follow the column medians - fine. Stickball Players inherit the bard-type list of seven dance
   buildings (Rain Dance ... Blood Dance) from the Teshub Priest - the entertainer role's mechanic, loosely themed;
   acceptable.
9. **NOTE - the two UNVERIFIED text facts are true; keep both and put the sources into the notes.**
   * Bhayangkara as the police's name: the Indonesian National Police's own page "The 79th Bhayangkara Day: a look back
     at the Indonesian National Police's origins" (inp.polri.go.id) and Indonesian press (kontan.co.id "Bhayangkara
     merupakan nama pasukan elite Majapahit pimpinan Gajah Mada"); Police Day is "Hari Bhayangkara", 1 July.
   * Naha: Wikipedia "Ryukyu Kingdom": Naha "the major port"; Sho Hashi "constructed Naha harbor".
   * The Kuti rebellion "of 1319": Britannica (entries Kuti, Jayanagara) gives 1319; the Wikipedia "Gajah Mada"
     article's 1321 is the outlier. Keep 1319.
10. **NOTE - living peoples, checked claim by claim** (Wikipedia pages fetched 2026-11-14/15 unless named):
    Bugis (Tempe / Sidenreng, about six million, Lontara shared with Makassarese, La Galigo, diaspora "in search of
    riches, prestige", Malaysia / Singapore) and Padewakang (Bugis, Makassar, Mandar; 20-50 t; one or two tripod
    masts, mat sails; two quarter rudders; trepang voyages late 16th - early 20th c.; palari / pinisi; largest
    commercial sailing fleet in the early 1970s) - right. Shawnee (homeland likely southern Ohio; Pennsylvania to
    Illinois and Georgia; lingua franca of trade; Blue Jacket; Tecumseh, Tenskwatawa; three tribes, all in Oklahoma),
    St. Clair's defeat (4 Nov 1791, Little Turtle, Blue Jacket, Buckongahelas) - right. Muscogee (Okmulgee; exactly
    100,000 citizens in 2023; three tribal towns Alabama-Quassarte, Kialegee, Thlopthlocco) and stickball (nations,
    hickory sticks, disputes, ball dance, feast, tournaments) - right. Tlingit (rainforest, Raven and Eagle as
    Wikipedia names them, cedar clan houses, Central Council), Chilkat weaving (goat wool, yellow cedar bark, "one of
    the most complex", a year), Battle of Sitka (1-4 Oct 1804, Kiks.adi, Russian-American Company) - right.
    Mi'kmaq (extent, seven districts, Grand Council, moose most important, Membertou 24 June 1610, treaties 1725-1779,
    Marshall 1999 "moderate livelihood") - right. Igbo-Ukwu (Anozie 1938, Shaw 1959, 850 CE, Nri capital 8th / 9th
    c. as Wikipedia states, five pieces in the British Museum, ram's head, crescent vessel, staff, manilla, chief's-head
    pendant) - right. Kuba (rivers, Shyaam c. 1625, nyim of the Bushoong, nineteen groups, still exists, ndop after
    1700 under Misha mi-Shyaang a-Mbul; men weave, women embroider, cut pile - Kuba textiles) - right. Buganda
    (Nalubaale, matooke, barkcloth, canoe fleets from the 1840s, Mamba clan admiral, 66 wars in 28 years, 230 canoes
    against the Sesse, 1967 / 1993, 36th Kabaka) - right. Mossi - right except finding 1. Ryukyu (1429, 150 voyages
    1424-1630s in the Rekidai Hoan, ships provided by China, 1609, 1879) - right. Ahom (1228, Patkai, embankments,
    Buranjis on Sukaphaa's order, Yandabo 1826, Saraighat 1671; paik system: three months, four paiks a got, Bora 20
    ... Phukan 6,000, escape by avoiding the census, a Vaishnava monastery or paying the commander) - right. Frisians
    (Mare Frisicum, Dorestad "Frisian" = merchant, Radbod d. 719, about 350,000 native speakers) and Terp (from 500 BC,
    up to 15 m, about 1,200 in Groningen and Friesland, dikes about 1200, soil dug away 18th-19th c.) - right.
11. **NOTE - spot check of the past peoples** (5 of 11 + Majapahit): Western Xia (1038, Xingqing, script 1036 /
    Yeli Renrong, Iron Cavalry 3,000, Iron Hawk 1082, 1189 printing of 100,000 copies in Chinese and Tangut,
    Tripitaka, 1227), Mycenaean Greece (1750-1050, Linear B 1952, Pylos fire c. 1180, olive oil, Pylos chariot fresco
    c. 1350, Dendra panoply c. 1400, Argolid), Sogdia (313 CE letter from a Gansu watchtower to Samarkand on Luoyang,
    Afrasiab 648-651, Varkhuman, lingua franca), Nuragic (c. 1800 BC, 7,000+ nuraghi, Su Nuraxi 1997, bronzetti to
    39 cm, Mont'e Prama found by farmers ploughing near Cabras in March 1974 - monteprama.it -, up to 2.5 m, 238 BC,
    interior) - right; Urartu - right except finding 6. No quotations in the batch. ASCII, no `%` / `<` / `>` / raw
    `&`, no long dashes (the generator enforces it; checked in the file). Tone: plain, respectful, museum-label for
    the armour and the trepanation.
12. **NOTE - consistency.** No other round-8 batch names any of these 24 peoples, their Types or display names (MU
    makes no Majapahit / Shawnee culture unit); `names_r8` 0 clashes. The coordinator's decisions (names "Culture
    Units (X)" / "X Heritage", no splash) are applied.
13. **NOTE for the coordinator - live defect, not this batch's:** the live `UNIT_CATAMARAN`'s model
    `Art/Units/unique/polynesian/catamaran/coracle.nif` is not in the art index (author's finding; the batch avoids it).

## What the author must do

Findings 1-6, re-run `gen_wc.py`, `verify_wc.py` (with the two new rules of 3 and 4), `validate_r8.py` (expect 0
errors, 24 "no splash" warnings) and `names_r8.py --batch WC`; tell me (`r8-rev-world`) when done.

## Re-check (2026-11-15, after r8-wc's fixes)

Runs: `verify_wc.py` -> `2195 checks passed, 0 failed` (new rules B11 obsolete column >= wonder column + 8, B12 hurry
<= 0.90 x cost, B13 help names the real resource); `validate_r8.py staging\WC` -> `ERRORS: 0 WARNINGS: 24` (the
decided no-splash warnings); `names_r8.py --batch WC` -> 0 clashes. Read in the staged files:
1. Mossi pedia: "sacked Timbuktu in the fourteenth century and Walata in 1480" - fixed.
2. All 24 resources carry `<TechReveal>NONE</TechReveal><TechCityTrade>NONE</TechCityTrade>` - fixed.
3. Igbo-Ukwu Bronzecasters: cost 130, hurry 104 (0.80), trade 36; Marajoara Potters: cost 85, hurry 65, trade 45 -
   fixed, in line with the live 0.63-0.90.
4. Ryukyuan Trade Ship: copy of UNIT_TRADE_JUNK, Chemistry (c56) -> obsolete Submarine Warfare (c74), wonder at
   Compass (c49): a real window - fixed.
5. The four helps name "Majapahit / Shawnee / Tiwanaku / Vijayanagara Heritage culture resource" - fixed.
6. Urartian pedia: 743 BCE - fixed.

## Later note (2026-11-15, no action)

Upgrade hiding (`CvCity::allUpgradesAvailable`, CvCity.cpp 2026-2125: a city cannot train a unit while every upgrade
path leads to a unit it can train): three WC units upgrade into a live unit that is usually trainable by the time their
wonder stands - Marajoara Potters -> Trade Caravan (Trade, needs a Caravan Post), Buganda War Canoe -> War Galley
(Naval Warfare, Shipwright), Padewakang -> Sloop (Metallurgy + Astrolabe, Shipwright, iron wares, sulphur). They stay
trainable in cities without those buildings or resources, exactly as their live clones (Figurine Potter, Haida War
Canoe, Bilog) behave; not changed.
