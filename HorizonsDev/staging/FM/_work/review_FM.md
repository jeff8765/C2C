# Review of batch FM (round 17 "Mosaic", Medieval) - reviewer r17-rev2, 2026-12-19

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| `gen_fm.py` | runs | runs |
| `validate_r17.py staging\FM` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r17.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `value_r17.py` | 38 buildings, 0 flagged, production share 0.56 | 38 buildings, 0 flagged, production share 0.56 |
| `names_r17.py --batch FM` | 0 clashes | 0 clashes |
| `verify_fm.py` | PASS | PASS |

## 2. Against the plan

28 plan rows, need 38, staged 38 (25 ordinary, 6 NW, 7 WW); every row met with general (no religion / corporation /
civic / resource gate) items; only coast gates (Kite Fishers' Hut, Bell Divers' Barge; Coal Staithe coast or river).
`PrereqTech` = the row's technology for all 38 (validator R17-HOME, verifier).

## 3. Worth building (each item's XML read against a live neighbour printed with `content\r3\showb.py`)

Neighbours printed: Fire Brigade, Gallows, Guardhouse, Royal Tournament, Pike Yard, Salvage Wharf, Letter Office,
Notary's Office, Barber's Bathhouse, Tooth-Drawer's Booth, Kite Maker's Workshop, Farrier, Aqua Fortis Works,
Masterpiece Hall, Dragon Kiln, Doctor's Office; NW precedents Hanlin Academy (research 23 + 30 percent, GP 12),
Nizamiyya, Gelati Academy, Black Chamber (production 24 flat), Hospitals of Jayavarman (iGlobalHealth 1).
- Every ordinary building sits between the core median and p75 (14.6-27.9 per 1,000; band 14.2-28.0); every NW 77-84
  (band 75.3-85.7); every WW 12.3-16.8 (band 11.2-17.9). No flag.
- Not copies of their live neighbours: Tiltyard (permanent jousting ground: XP, military production, Great General;
  no gate) differs from the Royal Tournament (happiness, gold, culture; needs Horse / Elephants / Camel); Polearm
  Smithy (production, melee build speed) from the Pike Yard (XP, defence); Bell Divers' Barge from the Salvage Wharf;
  Hangman's House from the Gallows; Fire Lookout Tower from the Fire Brigade (both retire into the Fire Station at
  Fire Suppression, as the live one does).
- Large flat NW numbers: Privy Wardrobe production 12 (precedent Black Chamber production 24) and Imperial School
  research 20 (precedent Hanlin Academy research 23) are in the live pack's NW pattern and fit the thing - kept.
- Production share 14 of 25 (0.56 >= 1/3); every workplace carries hammers.
- Decision 8 items accepted as the author left them: NWs on Armor Crafting (Privy Wardrobe, a royal arsenal any crown
  could found) and Algebra (Imperial School of Mathematics); two ordinary buildings on Rat Catching (Staddle Granary,
  Night Soil Yard) and Coal Mining (Bell Pit Colliery, Coal Staithe) - all four are good, worth their hammers.

**Changed - Imperial Post (decision 8):** gold 26 spread over effects a postal network has: gold 26 -> 18,
+ CommerceModifiers gold +20 (postage grows with the city's trade), + iForeignTradeRouteModifier 50 (couriers to
foreign courts; city-local per the memory note), trade routes 4 -> 5, espionage 6 -> 10 (news). Value 59.10 -> 59.47
per turn, 77.8 -> 78.2 per 1,000 (band 75.3-85.7), no flag. Strategy text follows the new effects.

## 4. Theme

Each item belongs to its technology; wonders 13 of 38 (> a quarter); World Wonder dates (1204-1416) all Medieval.
**Changed - decision 13 (a living faith's house never stands on a verdict technology).** Fundamentalism carried two
such items; both are replaced, new Types allowed by the decision, old claims released, new ones claimed, generator
re-run (no `koutoubia` / `charterhouse` left in the XML, the art defines or `art_FM.tsv`).
- Koutoubia Mosque (WW) -> **Montsegur** (`BUILDING_HZ_MONTSEGUR`, art id `hz_montsegur`): the Cathar stronghold,
  told as a museum label - rebuilt about 1204 by Raymond de Pereille, seat and head of the Cathar church from 1233,
  siege from May 1243, surrender on 16 March 1244, more than two hundred burned, village razed; the ruin today is the
  later garrison castle (17th century), and the village museum shows the known names. Army and garrison sizes are left
  out (English 10,000 / 100, French 6,000 / 70). Last known perfect executed 1321, so the movement no longer exists.
  Sources fetched 2026-12-19 into `_work\src`: en Siege of Montsegur, en and fr Chateau de Montsegur, fr Siege de
  Montsegur, en Montsegur, en Catharism; every claim in `facts_fm.py` (MONTSEGUR..MONTSEGUR6, no MISSING). Effects:
  culture 10 (doubling), research 3, +50 percent city defence (the peak), Great Prophet 2, tourism 4; advisor Culture.
  Value 23.82 a turn, 12.80 per 1,000 (band 11.2-17.9), no flag. New button and splash: a plain ruined castle on a
  sheer limestone peak; the splash adds the stele in the meadow below.
- Charterhouse (ORD) -> **Templar Preceptory** (`BUILDING_HZ_TEMPLAR_PRECEPTORY`): a Carthusian charterhouse is a
  monastery of a living order - the same fault as Citeaux. The Templars were dissolved in 1312. The text follows the
  Cressing preceptory in Essex (granted 1136, 1,400 acres, tenant farmers, mills, the barns of about 1220 and 1280,
  passed to the Hospitallers in 1309) and the Templar deposits of 1150; sources en Knights Templar and en Cressing
  Temple, all claims found. Effects: +2 food, +3 gold, +2 experience. Value 5.45 a turn, 17.58 per 1,000 (band
  14.2-28.0), no flag; still no production (production share stays 0.56). New button: two great timber barns behind
  a flint wall.
- Rest of FM, FL and FR checked against the rule: no other item stands on Fundamentalism, Fanaticism, Inquisition,
  Propaganda or Totalitarianism, and no other item is a living faith's house of worship (Papacy carries a university
  and a palace). Nothing else changed.

## 5. Facts

Checked against the author's fetched pages (`_work\src`, own helper `rev_grep.py`) every claim that the author's
`facts_fm.py` reported MISSING (17 regexes: all found in other wording, e.g. "10-12,000 spectators", "two thirds
petuntse to one third kaolin", "baillies", "xylograph editions 1084 and 1213") plus a sample of the riskiest dates
(Palais des Papes conclaves and "largest Gothic building", Round Table size / dendro / Wace 1155, Lausanne lookout,
Taxis 1290 / 1489 / 1512 / 1517 / 1615, Childebert II, Guozijian enrolment). Fixes:
- **Prague Astronomical Clock (author's UNVERIFIED):** settled. The English page contradicts itself; the Czech page
  (`src\cs_Starom_stsk_orloj.txt`, fetched 2026-12-19 with `rev_fetch.py`) says the Manes dial of 1865-66 was replaced
  by Liska's copy in 1880 and the original is in the Prague City Museum; in May 1945 the wooden apostles burned and the
  brick casing saved the mechanism; running again 1948. So the dial that burned was a copy - the text now says the
  Manes original is in the museum and that the apostles burned. Shortened to 160 words.
- **Kite Fishers' Hut (author's UNVERIFIED):** no change needed - the text never dates kite fishing to the Middle Ages;
  every sentence is sourced (Kite_fishing: drop line, reefs, Tobi leaf kites, coconut fibre, spider-web lure; Kite:
  pre-modern Malays in Singapore, Mozi and Lu Ban, Polynesia to New Zealand). The item follows the plan technology Kites.
- Shire Hall: "historians suggest" was one historian's suggestion -> "the historian Charles Seymour suggested ..."
  (died 1963; not a living person), wording kept to the source.
- Imperial School of Mathematics: "thirty ... together" -> "thirty" (the source does not say whether the 30 were per
  school or both).
- Fire Lookout Tower: "he still cries the hour" -> "the watch" (the Lausanne post now also has a female lookout).

## 6. Text rules

ASCII, no percent sign, no ':' in a Description, word windows (validator 0 warnings). Museum-label tone held in
Hangman's House, Night Soil Yard, Plate Armourers, Polearm Smithy; the Inheritance Reckoner's Office and the Toothbrush
Maker treat Quran and miswak with respect; no living persons, no brands.

## 7. Art requests

`art_FM.tsv` 45 rows at first review (38 buttons + 7 splashes, now 51 - see below; Montsegur and Templar Preceptory rows replace the Koutoubia and Charterhouse rows), every brief says shape, material, setting. Changed: Shire Hall button
(was a stone hall with a clock gable, too close to the Tolbooth's clock steeple) -> a long low hall with tall pointed
windows. Other near pairs checked and distinct (Plate Armourers' breastplate vs Polearm Smithy's pike rack; Coal
Staithe jetty vs Bell Divers' Barge crane; Fire Lookout timber tower vs Palazzo brick tower).

**Decision 16 (movie tag + splash for every National Wonder).** The 6 National Wonders already had `MovieDefineTag`
(the emitter writes it for every non-ordinary kind) and a splash brief in `gen_fm.py`, but `emit_fm.py` wrote splash
rows only for World Wonders; it now writes them for National Wonders too ("National Wonder splash") and stops on a
wonder without a brief, and `verify_fm.py` checks splash rows and `MovieDefineTag` for both kinds. `art_FM.tsv` now has
51 rows (38 icons + 13 splashes); validator 0/0, value tool 0 flagged, `verify_fm.py` PASS.

## Open

- `facts_fm.py` still prints its 17 MISSING lines (strict regexes; the claims are found as listed above).
