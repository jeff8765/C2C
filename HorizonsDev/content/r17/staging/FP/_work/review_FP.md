# Review of batch FP (Prehistoric) - r17-rev1, 2026-12-19

Generator before my edits kept as `_work\gen_fp.py.pre_rev1` (not installed, `_` folder). Reviewer helpers:
`_work\neigh_rev.py` (each item beside live core buildings of its class and column, from the audit's
`building_values.tsv`), `_work\flat_rev.py` (flat yields of the live core ordinary buildings of columns 1-18, from the
audit cache), `_work\factgrep_rev.py` (facts against the saved source extracts). Outputs `neigh_rev.txt`, `flat_rev.txt`.

## 1. Checks, before -> after

| check | before | after |
|---|---|---|
| `validate_r17.py staging\FP` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `value_r17.py staging\FP` | 42 buildings, 0 flagged, production share 0.55 | 42 buildings, 0 flagged, production share 0.55 |
| `cost_r17.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `names_r17.py --batch FP` | 0 clashes | 0 clashes (no name or Type changed) |
| `verify_fp.py` | PASS | PASS |

## 2. Against the plan

35 plan rows, need 42, staged 42 (REG 29, NW 3, WW 10; wonders 31 of 100); every row met (R17-NEED). Every item general
(no religion / corporation / civic gate), one resource gate (Obsidian Workshop, Obsidian trades at its own column).
Need-2 rows with no World Wonder each have one ordinary + one wonder (Language, Microlith, Spear Making, Heat Treatment:
WW; Chiefdom, Slavery, Megafauna Domestication: NW). No Global* / player-wide tag; no free population.

## 3. Worth and scale (each item printed beside live core buildings of its column: `neigh_rev.txt`)

Every item sits between the core median and p75 (ordinary / NW) or median and 1.6 x (WW). The live core ordinary
buildings of columns 1-18 (324 of them, `flat_rev.txt`) carry 1-2 small lines; only three give 2+ flat hammers
(Child Labor Crew 2, Tannery 2, Lumber Camp 3) and none above 3 except gated food (Buffalo Jump 5). Ours are mostly
+1/+2 with a small XP or production modifier - in scale. Changed:

- **Weapon Store** (Warfare): +4 production was the largest flat hammer line of any Prehistoric ordinary building and
  dwarfed the same technology's Stick Combat (+1 culture, +1 espionage, +1 happiness). Decision 8 (one big flat number
  spread): now +3 production (= the live Lumber Camp, the era's top), defence 15 (was 10), military production 10,
  melee XP 2, melee / siege production 15. Value 5.11 -> 4.33 (50.3 per 1,000, pct 52). (A first try with crime -5 made
  FQ's Medjay Post DOMINATED by it, so the crime line was not used.)
- **Ransom Hut** (Slavery): +4 gold ungated was above every live ungated Prehistoric building (Thieves' Hideout +3).
  Now +3 gold, +2 espionage, +1 happiness (kin brought home), -10 war weariness. Value 4.40 -> 5.00 (58.1, pct 59).
- **Initiation Lodge** (Tattoos): +3 culture +1 happiness copied the live Tattooer of the same technology (+3 culture,
  +1 happiness, +1 gold, -1 health). Now +2 culture, +1 happiness, +1 XP, education 1 (rites teach the young).
  Value 3.50 -> 3.06 (54.6, pct 57).

Judged and kept: Hidden Cache +3 gold (= the live Thieves' Hideout of the same technology); Swidden Field +3 food (gated
on forest / jungle; Buffalo Jump +5); Hilltop Beacon (six small lines, each different from Signal Drums / Smoke
Signals); the National Wonders (strong local lines, beside Chief's Funeral Pyre / Fertility Festival / Log Roller
System); World Wonders at 1.0-1.3 x the era median, beside LL Meadowcroft / Blackwater Draw / Cactus Hill.
Workplaces all carry hammers (decision 4.5); production share 16 of 29.

## 4. Theme and thin evidence (decision 10)

- Sweet Track, Spiennes, Shillourokambos: accepted by decision 10.
- **Ransom Hut / Hostage Exchange**: both are worth their hammers and fit Slavery (captives, the alternative to
  enslaving). Ransom text already says the custom leaves nothing to find. Hostage text did not: its first sentence now
  says that, like ransom, it leaves nothing in the ground and its beginnings are unknown. Names are plain descriptions,
  not invented proper names - kept.
- **Beast Masters' Lodge**: the technology's eight units are ridden megafauna (Mammoth Rider, Bear Rider, War Rhinoceros
  ...); the lodge is what stands behind them (decision 4.2). Text says plainly no mammoth taming is known and that the
  lodge "imagines" such masters, from real elephants and reindeer - honest, kept.
- **Windbreak**: the text gave de Lumley's and Villa's views, then ended on an unsourced generalisation. That sentence is
  replaced by an attested simple shelter (the Aboriginal humpy / wurley, lean-to of branches, bark and grass; source
  fetched `src\rev_Humpy.txt`), so the item no longer rests on Terra Amata alone.

## 5. Facts (sources: the author's `src` extracts; `factgrep_rev.py` + reading)

Checked against the files: Kebara (60-65 m, Garrod / Turville-Petre 1930s, Kebara 2 1982, hyoid), Lovelock decoys,
herbal dates, El Sidron / Shanidar, hammerstone, persistence 2024 study, Terra Amata, Taforalt, bone tools, barkcloth,
Spiennes, Howiesons Poort (64.8-59.5 ka), Kathu Pan, Pinnacle Point, Lepenski Vir, Shillourokambos, dry stone, atlatl,
swidden, obsidian, chiefdom, sennit, warfare, San, war elephant, tipi, spear, hand axe, silcrete, microlith, talking
stick, rite of passage, ransom, hostage, beacon, megafauna. Rewritten:
- Border Cave: "some 33,500 years ago a baby was buried there with a pierced sea shell" - the source dates the SHELL
  (C14 ~33,570 BP), not the burial; now "an infant was buried there with perforated sea shells from the coast, one of
  which has been radiocarbon-dated to about 33,500 years ago".
- Grotte des Pigeons: the genus "Nassarius" is not in the source; now "perforated sea shells, collected dead on the
  Mediterranean shore".
- Hostage Exchange: "outlawed by international convention since 1979" -> "in 1979 the United Nations adopted a
  convention against the taking of hostages" (adopted 1979, in force 1983); two phrases cut for the word window.
- Shillourokambos: "In 2004 ... excavated" - the sources disagree on the year of the find (2004 vs "three years ago" in
  a later article); the year is dropped ("found a grave").
- Windbreak: see 4; "working day and night" cut for the word window.

## 6. Text rules

ASCII, no percent sign, no ':' in a Description (validator clean). Weapons, war, ransom and hostages in museum tone;
San and Aboriginal Australian practices described from the sources with respect. Living scholars are named only as
authors of published work (Dunbar, Marean, Wilkins, Vigne, Villa, d'Errico, Earle) - as in earlier rounds; no item is
named after a living person.

## 7. Art requests

Five icons were "a ring of people around a fire / stone" and two were screens of reeds / branches, two were racks of
spears, two bone points, two a big beast. Re-briefed (silhouettes now differ): Gossip Circle (two heads whispering),
Hunting Blind (feathered reed decoy close up), Windbreak (pebble wall, flames bent by wind), Bone Point Carver (hand
grinding a splinter on sandstone), Peacemaking Circle (carved shell-inlaid staff held upright), Spear Maker (shaft
fire-hardened over embers), Assembly of Chiefs (carved stool with feathered cloak), Fodder Store (hay and tree-hay stack,
no beast). The cave-wonder icons keep the author's distinct foreground objects. 42 icon + 10 splash rows.

## 8. Open

- Painters may still want a second look at the five cave / shelter wonders (author's note).
- `notes_FP.md` lists the old effects of Weapon Store, Ransom Hut and Initiation Lodge; this review is the current word.

## 9. Obsolescence (lead's wake-up order 3, 2026-12-19)

FP already retired its 29 ordinary buildings at City Planning (col 38) into Ancient Customs. Printed the live core
neighbours of each craft (`_work\obs_rev.txt`, from `FQ\_work\obs_rev.py 1 18`): most Prehistoric core buildings retire
at City Planning into Ancient Customs (25 of them: Stoneworker, Boneworker, Flint Knapper, Animal Snare Traps, Wild Herbs
Gatherer, Childbirth Hut, Stick Combat, Ger ...), so those of ours stay as they were. Where the item's own craft
neighbour retires elsewhere, ours now follows it (no successor granted unless noted):

| item | live neighbour of the craft | ObsoleteTech now (live col) |
|---|---|---|
| Communal Hearth | Fire Pit | Metal Casting (25) |
| Runners' Camp | Hunting Instructions (same tech) | Semi-Automatic Weapons (87) |
| Barkcloth Beater | Bark Gatherer (same tech) | Environmental Economics (154) |
| Slotted Point Maker | Microlith Workshop (same tech) | Iron Working (36), still into Ancient Customs |
| Hidden Cache | Thieves' Hideout (same tech) | Rifling (73) |
| Initiation Lodge | Tattooer (same tech) | Transhumanism (165) |
| Hilltop Beacon | Smoke Signals (same tech) | Plastic Electronics (149) |

Kept at City Planning although the neighbour never retires (decision 4.7 allows it; they fold into Ancient Customs):
Gossip Circle (Community Discussions), Chief's Storehouse (Chief's Hut), Trance Dance Circle (Divine Monument), Drystone
Builder (Carpenter), Stone Roasting Pit (Branding Hut). Wonders never retire. Checks after: validator 0 / 0, value 42,
0 flagged, cost 0, verify PASS.

## 10. Decision 16 - National Wonders get a movie tag and a splash (2026-12-19)

- What changed (old emitter kept as `emit_fp.py.pre_rev1_d16`):
  - `emit_fp.py` now writes `MovieDefineTag ART_DEF_MOVIE_<key>` for National Wonders as well as World Wonders, in schema order after ArtDefineTag.
  - It also writes a `splash` row for each National Wonder in `art_FP.tsv`.
  - `gen_fp.py` gives the three National Wonders a one-line splash brief each:
    - Assembly of Chiefs: a meeting ground of seated chiefs;
    - Hostage Exchange: pledges crossing a river ford;
    - Beast Masters' Lodge: keepers and tusked beasts before a long lodge, matching its icon.
  - `verify_fp.py` now requires a splash row for National Wonders too.
- After the change: movie tags 13, splash rows 13 (10 World Wonders + 3 National Wonders). Validator 0/0; value 42, 0 flagged, 0.55; cost 0; verify PASS; names 0 clashes.
