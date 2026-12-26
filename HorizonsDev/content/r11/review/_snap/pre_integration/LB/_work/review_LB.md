# Review of batch LB (the Beacon) - round 11, r11-rev-t5, 2026-11-28

Plan FINAL. Generator `gen_lb.py` (pre-review copy `gen_lb.py.pre_review`), verifier `verify_lb.py`
(`verify_lb.py.pre_review`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_lb.py` | plan source "plan"; no PROVISIONAL line; 13 buildings, 0 units, 1 re-home | same counts |
| `names_r11.py --batch LB` | 0 clashes | 0 clashes |
| `validate_r11.py staging\LB` | ERRORS 0 WARNINGS 4 (Lunetta: R9-W6 terrain gate, three R9-GB2 partners) | ERRORS 0 WARNINGS 4 (the four accepted Lunetta warnings) |
| `verify_lb.py` | 1 problem (Lunetta below the core Transhuman median) | 0 problems |

`verify_lb.py`: the capstone target now follows `capstone_plan.py`'s model (own iCost + prerequisite wonders; it counted
the seven prerequisite ordinary buildings, 6380) and refuses more than 1.05 x the target.

## 2. The rulings

- **Capstone Lighthouse Board**: `bWater 1` (coastal; decision 19 - its tradition is for ships), `bForceNoPrereqScaling
  1` (the stated 3 + 2 + 2 on the Giant map; see RR's review for the round-8 count), and trimmed EXACTLY: target 1.5 x
  1740 x 5.63 / 1000 = 14.69; was 56.2, now **15.20** (1.03): every Street Lanterns, Lighthouse Depot and Arc Light
  Station +1 gold (was +1/+1/+1, +2/+1, +2/+1) and +1 gold of its own; Great Scientist points and its research removed.
  Strategy says "a coastal city". The name is the historical United States Lighthouse Board (1852-1910).
- **Lighthouse Optics' +5 percent foreign trade** (technology effect): live precedents of its era - TECH_HZ_LAW_OF_NATIONS
  and TECH_HZ_MARINE_CHRONOMETER (round 7, both Renaissance, both +10). Kept; named in notes.
- **Lanterns of La Reynie** 35.5 -> **22.7** = 1.61 x the Renaissance median (need 14.2): its own happiness and gold
  removed, Great Detective points 2 -> 1, crime -20 -> -10; the signature line (every Street Lanterns +1 happiness) stays.
- **Moonlight Towers** 53.7 -> **46.1** = 1.57 x the Industrial median: happiness 3 -> 2, production 10 -> 8 percent,
  crime -25 -> -15.
- **Cordouan Lighthouse** (not in the ruling, same rule): 38.2 = 2.70 x -> **21.6** = 1.52 x: every Lighthouse / Ocean
  Administration +2 -> +1 gold, every Lighthouse Depot +1 gold +1 research -> +1 research, Great Engineer points 2 -> 1.
- **Lunetta** (space WW, Transhuman) was 0.84 x the core median (verifier problem): gold 70 -> 100, culture 55 -> 85;
  value 249.0 against 247.7 (1.01 x). Flat commerce 185 is far under the space WW ceiling (12 x the Transhuman ordinary
  60). Its validator warnings stay as the author accepted them: the TERRAIN_CISLUNAR_SPACE gate is the gate of the live
  Oberth's Mirror (BX); the R9-GB2 partners are Earth lighting on purpose (the Lunetta lights Earth's towns) and the
  Reflector Control Center, an LB orbital building the check misreads.
- **1669 medal legend**: CONFIRMED - fr.wikipedia (Eclairage public, and the La Reynie article) states that a medal with
  the legend "Urbis securitas et nitor" was struck in 1669 and describes it (exergue M. DC. LXVIIII). Kept as the
  technology's epigraph; the English gloss moved out of the quotation marks.
- **Martian Orbital Mirror Array** re-home (Photonic Satellites -> Orbital Reflectors): `rehome_check_r11.py --table`
  SAFE-LATER, nothing stranded; new grid 159 -> 163 = 4 columns later. Accepted (a core Type: a merge entry by the
  re-home tool).
- Units: none (the author's reasoned choice). Space buildings: Grow-Light Decks and Reflector Control Center on Orbital
  Reflectors (Transhuman, the thread's latest), under the caps.

## 3. Facts and quotations (author's fact check + `research\factfetch\fetch_025 / fetch_034_a683a57279.md` + own fetches)

| item | finding | change |
|---|---|---|
| Moonlight towers "more than half of them survive" | 15 of 31 survive (Austin page; the author had 15 / 17 in two sources) | "About half of them survive" |
| Lighthouse Board "In 1910 a Bureau of Lighthouses replaced it" | the reference page: "in favor of a more civilian United States Lighthouse Service" | "a more civilian lighthouse service replaced the board" |
| Statue of Liberty a lighthouse "1886 to 1902" | 1901 / 1902 in two pages | "From 1886 until the turn of the century" |
| whale oil -> lard oil -> kerosene | not found | removed ("tested lamp oils and fog signals") |
| low-pressure sodium "lighting roads in the early 1930s" | the page gives no such date | date removed |
| La Reynie born in Limoges; police office March 1667 - January 1697 | confirmed | none |
| Geissler 1857, Cooper Hewitt 1901, fluorescent lamps on sale 1938, He-Ne laser December 1960 | confirmed | none |
| Veggie: lettuce eaten 10 August 2015 | confirmed (Plants in space) | none |
| Stevenson, "A Plea for Gas Lamps" - "a new sort of urban star now shines out nightly, horrible, unearthly, obnoxious to the human eye; a lamp for a nightmare!" | confirmed verbatim on Wikisource (the helper had a 404) | none |
| Chesterton, "What a glorious garden of wonders this would be, to any one who was lucky enough to be unable to read." | found on Wikisource, What I saw in America / A Meditation in Broadway (the helper had not found it on Wikiquote) | source line corrected |
| Nobel 2014 motivation | confirmed verbatim on nobelprize.org (no comma) | none |
| Longfellow stanza ("Burns on forevermore") | confirmed (helper; the author had already corrected it) | none |
| Cordouan 1584-1611, Teulere 1780s, Fresnel lens 1823, UNESCO 2021; van der Heyden 1669; Cleveland 29 April 1879; Yablochkov 1876 / 1878; Claude December 1910; Patel 1964; Deckard and Beaman mid-1980s; Holonyak 1962; Znamya 2 1993 | confirmed (helper) | none |

Era words: none. Strategy texts name only the technology's own content. The swap Gas-Discharge Lamps (x 114) / Laser
Machining (x 118) leaves the discharge-lamp pedia's last sentence (the first gas laser, 1960) before the laser
technology, in order.

## 4. Engine sense, art

The capstone's `bWater` is a construction gate (coastal city), placed in the gate list as the batch's own Lighthouse
Depot has it; its prerequisite Lighthouse Depots are coastal too. Art briefs one line
each; the two orbital buildings differ (lettuce shelves in a ring / a control room over a mirror field).

## 5. Open

- Coordinator: `bForceNoPrereqScaling` (RR's review).
- Final state on the final files: `validate_r11.py` ERRORS 0 WARNINGS 4 (the four accepted Lunetta warnings); the verifier 0 errors / problems; `names_r11.py` 0 clashes.
