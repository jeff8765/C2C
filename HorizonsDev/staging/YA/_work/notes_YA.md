# Batch YA - Act II "The Long Seasons" (round 13 "Deep Time") - notes

Author r13-ya, 2026-12-05; second pass the same day after `content\r13\review\review_YA.md` and decision 22
(the reviewer's fixes Y1-Y6 are kept). Single source: `_work\gen_ya.py` (`python gen_ya.py` writes, `--check` checks only).
Facts: `_work\factcheck_YA.md`; sources fetched by me into `_work\src\` (`fetch_ya.py`), claim finder
`_work\verify_ya.py` (logs `verify_items.log`, `verify_stories.log`). Validator log `_work\validate_r13.log`.

## What was built

Files (module layout of KE / KB):
- `Modules\Horizons\Horizons_YA_CIV4EventTriggerInfos.xml` - 30 triggers `EVENTTRIGGER_HZ_YA_<state>_<NAME>`
- `Modules\Horizons\Horizons_YA_CIV4EventInfos.xml` - 65 choices
- `Modules\Horizons\Horizons_YA_CIV4BuildingInfos.xml` - 12 buildables
- `XML\GameText\Modules\Horizons\Horizons_YA_CIV4GameText.xml` - 173 keys
- `stories_YA.tsv` (trigger, state, phase, rank - DT's gen_dt.py reads it), `_work\markers_for_DT.tsv` (11 markers),
  `art_YA.tsv` = `_work\art_YA.tsv` (30 event pictures, 12 icons, 10 splashes), `_work\table_YA.tsv` (everything).

Stories: 3 per epoch L1-L8, 2 per winter (Thera, Samalas, Tambora) = 30. Each: iWeight -1, PythonCanDo
`canDoHzDeepTimeStory`, bPickCity, no technology, no plot condition, iMinPopulation by era (KE), ObsoleteTechs =
the era gateway two eras after the epoch's era, two or three choices of different kinds, at least one free, KE's
reward range (gold / culture / one free live specialist). Texts never name the player's land: each is told as
history and ends with "%s2_city" meeting the same kind of thing, so it reads right whether the epoch's map change
touched that player or not. Phases: winters and the early epochs have an "after" story so that the running game
(leading column 32: L1, L2 and Thera marked past at activation) can still meet them.

| state | during | after |
|---|---|---|
| L1 Drying | Animals on the rock; From cattle to camels (Tassili n'Ajjer) | Gathering on the river |
| L2 Great Drought | Repeller of the Amorites; Ankhtifi | An age named after a cave (Meghalayan) |
| W_THERA | Tempest stele | A century in dispute |
| L3 Bronze Age Crisis | Grain for Ugarit; Seven ships | Three dry years |
| L4 Roman Optimum | Vines further north (Saserna); What the ice gave back (Schnidejoch) | Weather diary of Alexandria |
| L5 Dust Veil | Sun without brightness (Procopius); Letter of the prefect (Cassiodorus) | A failure of bread |
| L6 Medieval Warmth | A good name (Greenland); Beam HH-39; Rain for the khan (Mongol pluvial) | - |
| W_SAMALAS | London, 1258 | The mystery eruption |
| L7 Little Ice Age | Wedding at Hvalsey; Vow against the glacier (Fiesch) | Dry fog of 1783 (Laki) |
| W_TAMBORA | Lake behind the ice (Gietro, Venetz) | The running machine (Drais) |
| L8 Modern Warming | Last frost fair; The stairs to the ice (Mer de Glace ice cave) | Return of the deadly glaciers (Callendar) |

Buildables (12; 10 gated on L4-L8 / Samalas / Tambora; decision 22: every WW / NW on `..._SEEN_<state>`, only the two
ordinary buildings on `..._EPOCH_<state>`; all techs at column 37 or later; cost by the house rule
x1 / x2 / x6 of the cost-column base; WW value per 1000 hammers 1.0-1.6 x the era median, NW about 2.3-2.5 x):

| class | name | tech (col) | gate | effect |
|---|---|---|---|---|
| WW | Nilometer of Roda | Surveying (49) | SEEN_L2 | river plots +1 food, gold, research, food kept, GS; river |
| WW | Temple of Ramesses III | Historiography (40) | SEEN_L3 | culture, happiness, military production, GA |
| WW | Via Claudia Augusta | Road Building (37) | SEEN_L4 | +2 trade routes, gold, +10 percent production, GM |
| REG | Northern Vineyard | Calendar (38) | EPOCH_L4 or EPOCH_L6 | +1 happy, gold 2, culture 1 |
| WW | Brattahlid | Thing Assemblies (48) | SEEN_L6 | food, tundra / taiga food, health, culture |
| WW | L'Anse aux Meadows | Rudder (49) | SEEN_L6 | ships +25 percent, research, gold, culture, GS; coast |
| REG | Frost Fair | Trade Fairs (59) | EPOCH_L7 | +2 happy, gold 3, culture 1; river |
| WW | The Hunters in the Snow | Oil Painting (62) | SEEN_L7 | culture 8, happiness, GA 3 |
| WW | Ice Palace of Saint Petersburg | Divine Right (64) | SEEN_L7 | happiness, culture, gold, research, GE |
| WW | Summit Station | Climate Models (110) | SEEN_W_SAMALAS | research 30 +20 percent, GS 3 |
| NW | Hohenheim Academy | Research Universities (79) | SEEN_W_TAMBORA | food +10 percent, food kept, workers +10 percent, GS |
| NW | Glacier Survey | Photography (79) | SEEN_L8 | research, ice / tundra commerce, GS |

Name checks: `tools\names_r11.py --mine YA <names>` (names_r12 does not know round 13): all free. "Medinet Habu" was
an exact live city name (R11-NAME) - renamed "Temple of Ramesses III" (Type BUILDING_HZ_TEMPLE_OF_RAMESSES_III).
"Brattahlid" is near the live city name "Brattahlid" with an accent (0.95, not flagged) - kept: it is the real name
and the validator does not count it; compare by hand. Live text overlaps looked at: KE's nilometer story (Elephantine,
not Roda), XA's Parapegma pedia (mentions Ptolemy's star-and-weather lists; my L4 story is the weather diary as climate
evidence - same source, different point), Villa Diodati (Tambora told there; my Tambora items are Venetz, Drais,
Hohenheim), the Erik the Red great-person pedia (two lines). Not taken: Mesa Verde, Pueblo Bonito, Akrotiri, Orangery,
Villa Diodati, Horrea Galbae, Cremona Violin Makers, Vineyard / Winery (all live).

## Deviations (for the coordinator)

1. Triggers are named `EVENTTRIGGER_HZ_YA_<state>_<NAME>` (state id instead of KE's `E<era>`): the state is the gate,
   and DT's table keys on the Type. No PrereqTech on any trigger (the state gates them - R13-STORY).
2. Northern Vineyard is gated `PrereqOrBuildings` (EPOCH_L4 or EPOCH_L6) - two warm epochs; the brief names
   PrereqInCityBuildings. All other gates are PrereqInCityBuildings with one marker.
3. Decision 22: the 10 World / National Wonders are gated on `BUILDING_HZ_MARK_SEEN_<state>` (buildable from the
   epoch on, never cut off); Northern Vineyard (EPOCH_L4 or EPOCH_L6) and Frost Fair (EPOCH_L7) keep EPOCH. The engine
   drops an unfinished EPOCH build from the queue when its marker goes (review_YA section 3); their Help lines and
   Strategy texts say so (review fix Y6 wording).
4. The Hunters in the Snow is a painting as a World Wonder (live precedent: book wonders). The two ordinary buildings
   now carry a `<Help>` line although PRIMER 4.1 says ordinary buildings have none: decision 22 asks for it.
5. Help lines: "Can only be built once the world has known X." (SEEN) and "Can only be built while X lasts. Work still
   unfinished when the epoch ends stops and waits; once built it stays." (EPOCH). Strategy texts that said "only while"
   for a wonder now say "once the world has known".
6. The two NW keep their numbers (review section 4: below the live Industrial NW median per 1000 hammers).
7. Review point 4: L2 Ankhtifi, "Fill the granaries in the good years." now gives a Merchant (was a Priest).

## Second pass (2026-12-05): what changed

- Replaced L1 "Cave of swimmers" (retold FD's wonder) by "From cattle to camels" (Tassili n'Ajjer rock-art sequence:
  wild animals, cattle, horses, camels as the Sahara dried; dates disputed; Lhote's expedition accused of damage).
  Checked first: no hit for Tassili / Lhote in live texts or in any staged text (FD only listed it as a search term).
- Replaced L8 "The receiver became much heated" (retold live ZG Glass cylinders) by "The stairs to the ice" (Mer de
  Glace ice cave, dug every year since 1863; melt since 1983; 580 steps). Checked first: no hit for Mer de Glace /
  Chamonix / Montenvers in live or staged texts (one unrelated "ice cave" in AB's Erebus pedia). Avoided Foote,
  Tyndall, Arrhenius, Keeling, Milankovic.
- Decision 22 gates (above); Help on the two ordinary buildings; review point 5: the source strings in gen_ya.py and
  factcheck_YA.md now carry Y1-Y5 (Indus "may also have initiated", "possible offset", cliff dwellings from the end of
  the 12th century, procession since 1862, "deepest at the time").

### Art ids for the painter (art_YA.tsv; old table kept as `_work\art_YA_before_r2.tsv`)

- NEW: `hz_ya_cattle_to_camels` (event, 256x256), `hz_ya_stairs_to_the_ice` (event, 256x256).
- DROPPED (no longer used, do not paint): `hz_ya_cave_of_swimmers`, `hz_ya_receiver_much_heated`.
- CHANGED: none. The other 50 rows (28 events, 12 icons, 10 splashes) are byte-identical to the old table (checked by
  script, row by row).

### Validator (`tools\validate_r13.py`, log `_work\validate_r13.log`): ERRORS 6, WARNINGS 0

All six are "unknown building BUILDING_HZ_MARK_SEEN_L4 / _L6 / _L7 / _L8" (Via Claudia, Brattahlid, L'Anse aux Meadows,
Hunters, Ice Palace, Glacier Survey): these SEEN markers are new with decision 22 and are not yet in DT's staged
marker list. They are in `_work\markers_for_DT.tsv`; DT's gen_dt.py picks up every BUILDING_HZ_MARK_* token from it
(seen in its source), so the errors clear when DT regenerates. The R13-EPOCH errors on SEEN gates are gone (tools
fixed the rule).

## UNVERIFIED / open

- In-game: nothing run (no game, no bench by rule). The marker gates, the PythonCanDo hook and the pacing are DT's;
  DT's `gen_dt.py` reads `stories_YA.tsv` and `markers_for_DT.tsv` (seen in its source) - its run is owed.
- The engine rule for EPOCH builds is from the reviewer's reading of the DLL source (review_YA section 3), not from a
  game run.
- Art: none made by me; 52 rows requested in art_YA.tsv (EventArt paths `Art/Event_Images/Horizons/hz_ya_<name>.dds`).
- Dropped as not verifiable from a fetched page: the Greenland cod boom of the 1920s, Franklin's exact words on the
  1783 fog, a Thing held at Brattahlid, the "storm on the Sun" behind the 993 radiocarbon spike, the cause of the
  Roda record's length.
