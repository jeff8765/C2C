# Review of batch FH (Ancient II, columns 28-34) - r17-rev1, 2026-12-19

The generator from before my edits is kept as `_work\gen_fh.py.pre_rev1`.

Helper scripts:
- `FP\_work\neigh_rev.py` writes `_work\neigh_rev.txt`, which sets each item beside live core buildings of its column.
- `FQ\_work\obs_rev.py 15 45 <regex>` lists the live core buildings of a craft, with their ObsoleteTech and its column.
- `rev_fetch.py` fetches the new sources, which are saved as `src\rev_*.txt`.

## 1. Checks, before and after

| check | before | after |
|---|---|---|
| `validate_r17.py staging\FH` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `value_r17.py staging\FH` | 24 buildings, 0 flagged, production share 0.44 | 24 buildings, 0 flagged, production share 0.39 |
| `cost_r17.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `names_r17.py --batch FH` | 0 clashes | 0 clashes (3 claims released, 3 new claimed) |
| `verify_fh.py` | OK | OK |
| FP and FQ value, rerun after the FH changes | 0 flagged | 0 flagged (no item is dominated across batches) |

## 2. Against the plan

- There are 18 plan rows, with a total need of 24. FH stages 24 items: REG 18 and WW 6.
- Every row is met.
- The need-2 rows:
  - Resurrection, Patriarchy, Karma and Linguistics each have an ordinary building and a wonder.
  - Matriarchy and Reincarnation each have two ordinary buildings, and no wonder. Decision 8 accepts this.
    - I looked for a true Ancient wonder anchor for each and found none that is free and of wonder scale.
    - The matrilineal evidence is a reading of burials and DNA, not a monument.
    - The Pythagorean houses at Croton are known only from accounts of their burning.
- No item has a Global* or player-wide effect.
- The only gates are hills (Hushing Tank) and coast (Weather Lookout).

## 3. Worth and scale (see `neigh_rev.txt`)

- Every ordinary building lies between 21.3 and 32.1 per 1,000 against the band of 20.0 to 32.5.
- Every wonder lies between 15.4 and 19.1 against the band of 14.7 to 23.5.
- Beside three live core buildings of the same column, none of ours dwarfs them:
  - Strong Room scores v4.7, against Ancient Veterinarian 9.3, Magic Shop 5.9 and Sausage Shop 4.9.
  - Exorcist's House scores 5.9, against Magic Shop 5.9.
  - Grammarians' School scores 4.3, against Cloud Observer's Hut 2.3 and Mine (Potash) 3.2. It is the research building of its column, and its 3 research is in line with the FQ scribal buildings.
- None of ours looks pointless.
- Ondol against the live Hypocausts:
  - Hypocausts give +1 health and +1 happy, cost 1 gold, and need a fuel resource.
  - Ondol's +2 health outdid them for no fuel.
  - Ondol is now +1 health, +1 food, +1 production and +1 gold. The gold is the fuel that one shared fire saves; the strategy text says so.
  - The two now differ in kind: a Korean kitchen flue against a Roman bath furnace.
- Weather Lookout against the live Cloud Observer's Hut stays as written:
  - The Hut gives +1 food, +1 culture and 2 education.
  - The Lookout is a coastal harbour watch: production, gold, happiness, and food with Fish or Clam.
  - They share a technology but not a role. Both retire at Meteorology (section 9).

## 4. Theme, decisions 11, 13 and 14

Each flagged item is listed below with the verdict and the change made.

- **Clan Mothers' Longhouse** (Matriarchy) becomes **Mothers' Clan House**.
  - The old text rested on the Haudenosaunee, whose longhouses are of a later age and continent. Decision 14 calls this the wrong age.
  - It is now told from `src\rev_Matrilineality.txt`:
    - Neolithic Yangshao burials, read as signs of matrilineal clans;
    - ancient DNA from Fujia, Shandong, c. 2700 BC;
    - Herodotus, as cited, on the Lycians and Carians;
    - Iron Age British Celts.
  - The text says plainly that the evidence is indirect.
  - The effects are unchanged: +2 food, +1 happy, +1 culture.
  - The icon is now a Neolithic timber-and-thatch long house.
- **Animal Hospital** (Reincarnation) becomes **Pythagorean Meeting House**.
  - Ashoka's edict (3rd c. BC) is late for column 32, and the theme leaned on a living faith's first vow.
  - It is now told from `src\rev_Pythagoreanism.txt`:
    - the Croton community, c. 530 BC;
    - Xenophanes' satire of the whipped puppy, the earliest source on Pythagoras and on the transmigration of souls;
    - the cenobite fellowship and its meatless rule;
    - the burnings of c. 450 BC.
  - The Greek Orphic hall now has an Indian-free partner on the same technology, and the item ties straight to rebirth.
  - The effects were moved off Cow, Horse and Sheep. They are now +2 research, +1 culture, +1 happy and +1 health, and the advisor is now SCIENCE.
  - Value is 28.0, within the band.
- **Pilgrim Shelter** (Karma) becomes **Forest Hermitage**. The dharamshala was tied to pilgrimage, not to karma.
  - It is now told from `src\rev_Aranyaka.txt` and `src\Ashrama_stage_.txt`:
    - the Aranyakas, "of the wilderness", c. 700 BC, also called the karma-kanda, the section on ritual action;
    - the asrama, first a physical Vedic hermitage away from the settlements (Olivelle), and from the 5th c. BC a way of life.
  - The effects are now +1 research, +2 culture, +1 happy and education 1, which sits beside the Upanishad wonder of the same technology. Value is 22.3.
- **Decision 13**: none of FH's technologies is a verdict technology.
  - Karma, Reincarnation and Monotheism are doctrines, not verdicts.
  - Great Temple of the Aten is the house of a dead cult.
  - Forest Hermitage describes the Vedic past and makes no judgement.
- **Decision 14** across the rest of the batch:
  - These names are of their age: Megaron, Strong Room, Exorcist's House (ashipu), Lady Physicians' Hall (Peseshet's title, c. 2400 BC), Grammarians' School (Panini), Banquet Hall, Craftsmen's Quarter, Hushing Tank (Roman, 1st c. BC; Hydraulic Mining is column 31) and the six wonders.
  - Saqiyah is a later Arabic word for a device of the 3rd c. BC (Kush). The other name, "Persian wheel", is no older. I kept it, and the text gives both names.
- These author flags are accepted as written:
  - Ondol rests on a Neolithic Korean trace (Sonbong, c. 5000 BC), so it is old enough.
  - Weather Lookout is Theophrastus and Aratus, 4th to 3rd c. BC.

## 5. Facts

- I spot-checked these against `src`. Each is found in its source:
  - Ebla: 1,800 tablets and 4,700 fragments;
  - Treasury of Atreus: the lintel of about 120 tons;
  - Jawa: 3500 to 3400 BC, and Helms 1972 to 1976;
  - Osireion: Petrie and Murray;
  - Book of the Dead: the deben of silver;
  - Peseshet;
  - Ondol: Sonbong and Unggi;
  - the Nineveh lock;
  - the oracle bones: Wang Yirong.
- The three new texts follow their fetched sources.
- The Herodotus point is worded "is cited as saying", because the page cites it through Graves.

## 6. Text rules

- All text is ASCII, with no percent sign and no ':' in any Description.
- Mothers' Clan House first came out at 161 words. I trimmed it, and the validator now gives 0/0.
- The tone is museum-label throughout.

## 7. Art requests

- New rows: `hz_mothers_clan_house`, `hz_forest_hermitage` and `hz_pythagorean_meeting_house`. Each has a single readable silhouette.
- The old three rows are gone from `art_FH.tsv`.
- The other briefs are fine as written.

## 8. Open

- The `src` tables in `notes_FH.md` still list the old anchors of the three replaced items. I left them, as the record of what the author fetched.
- The new anchors are named in the notes' Reviewer section.

## 9. Obsolescence (lead's order 3)

The live core neighbours of each craft come from `FQ\_work\obs_rev.py 15 45`. Each item retires at the same technology as its live neighbour. Every one of these is at least 12 columns on (decision 4.7). The successor is None, so no ReplacementBuildings are set.

| item (col) | live neighbour (its obsolete tech, col) | ours |
|---|---|---|
| Tallow Rendering House (28) | Candlemaker's Shop (RAPID_PROTOTYPING, 137) | RAPID_PROTOTYPING |
| Banquet Hall (28) | Pavilion (CULTURAL_EVOLUTION, 178) | CULTURAL_EVOLUTION |
| Lady Physicians' Hall (29) | Ancient Veterinarian / FQ Healing Well (NANOTROIDS) | NANOTROIDS |
| Funerary Papyrus Workshop (29) | Ancient Embalmer (MODERN_SANITATION, 86) | MODERN_SANITATION |
| Saqiyah (30) | Noria (ENVIRONMENTAL_ECONOMICS, 154) | ENVIRONMENTAL_ECONOMICS |
| Strong Room (30) | Locksmith (BIOMETRIC_WARFARE, 146) | BIOMETRIC_WARFARE |
| Exorcist's House (30) | Magic Shop (CULTURAL_EVOLUTION, 178) | CULTURAL_EVOLUTION |
| Hushing Tank (31) | Mine (Gold/Tin) (ATOMIC_SCALE_ENGINEERING, 177) | ATOMIC_SCALE_ENGINEERING |
| Weather Lookout (32) | Cloud Observer's Hut (METEOROLOGY, 86) | METEOROLOGY |
| Grammarians' School (32) | School of Rhetoric / Astrology School (COMPULSORY_EDUCATION, 91) | COMPULSORY_EDUCATION |

Some items are left with no ObsoleteTech, because their live neighbours never retire:

| item | live neighbours that never retire |
|---|---|
| Oracle Bone Workshop | Augur, Mystic's Hut |
| Craftsmen's Quarter | Animal Tamer Complex |
| Ondol | Hypocausts |
| Forest Hermitage | Scriptorium, Brahmin Library |
| Pythagorean Meeting House | Library |
| Mothers' Clan House | none of its kind |
| Megaron | Forbidden Palace |
| Orphic Initiation Hall | none of its kind |
| the six wonders | none |

Ten items now carry an ObsoleteTech.

## 10. Decision 16

- FH has no National Wonder, so nothing was added to its own items.
- Its `emit_r17a2.py` is now the same file as FQ's (National Wonders get a movie tag and a splash row).
- After regenerating, FH has 6 movie tags and 6 splash rows. Validator 0/0, value 0 flagged, verify OK.
