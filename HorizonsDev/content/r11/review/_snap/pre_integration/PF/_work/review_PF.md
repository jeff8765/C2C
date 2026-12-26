# Review of batch PF (wonders of Europe) - r11-rev-w2, 2026-11-28

Brief: `content\r11\REVIEW_BRIEF_R11.md`. All fixes made in `_work\gen_pf.py` and re-generated; `notes_PF.md` (table row 1,
doubt 1) updated by hand. `TECH_PLAN_R11.final` does NOT exist yet: everything that does not depend on cells is
reviewed; what must be re-run after the plan is in section 7.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_pf.py` | `FALLBACK: TECH_HZ_SELF_DETERMINATION -> TECH_MINORITY_RIGHTS`, 24 written | same (no PROVISIONAL line) |
| `names_r11.py --batch PF` | 0 clashes | 0 clashes |
| `validate_r11.py staging\PF` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_pf.py` | 0 errors | 0 errors |

## 2. Rulings (decision 10 PF + general)

- **Tower of Hercules vs the Great Lighthouse**: compared with `showb.py`. The core Great Lighthouse has
  `iCoastalTradeRoutes 2`, `iPrereqPopulation 3`, `bWater`, `PrereqOrBuildings` Lighthouse / Ocean Administration,
  Great Merchant 2 - the Tower had the SAME line (`iCoastalTradeRoutes 1`) behind the SAME gates. Trimmed: the coastal
  line is gone; the Tower now gives `iTradeRoutes 1` + `iForeignTradeRouteModifier 50` in its own city (the light of
  the Atlantic route to Gaul and Britain), gold 3 -> 6. Value 14.9 -> 12.8 (8.77 per 1,000 against the Classical 7.97:
  1.10 x). Pedia unchanged; strategy rewritten to match.
- **Tallinn Song Festival Grounds** on `TECH_HZ_SELF_DETERMINATION` with the live fallback `TECH_MINORITY_RIGHTS`:
  confirmed in the generator (fallback in use while the plan lacks the technology).
- **Channel Tunnel** stays on High-Speed Rail (as ruled).
- **Value window** (median .. about 1.6 x): all 20 World Wonders now lie at 1.10-1.55 x. Officina
  Plantiniana was 1.64 x: research 2 -> 1 (6.28 per 1,000, 1.54 x). Others: Tower 1.10, Trajan 1.19, Saint Sophia
  1.22, Wieliczka 1.47, Malbork 1.23, Saint Basil 1.33, Sagrada 1.38, Kaiserswerth 1.55, Corinth 1.24, Metro 1.19,
  Coventry 1.24, Obninsk 1.19, Stoke Mandeville 1.17, Tallinn 1.20, Channel Tunnel 1.16, Frauenkirche 1.17, JET 1.32,
  Stasi Records 1.21, Vindeby 1.15.
- **Empire-wide effects and their live precedents** (found with a scan of the live game, `PrereqTech` era):
  - Saint Sophia (Medieval) `StateReligionCommerces` culture +1: Sistine Chapel (Medieval, culture +5), King's
    Crusade (Medieval).
  - Sagrada Familia (Industrial) `StateReligionCommerces` culture +1 and Frauenkirche (Information) gold +1: no live
    wonder of those eras has the tag; the precedents are earlier and STRONGER (Sistine +5 culture, Spiral Minaret
    Renaissance +2 gold, Parthenon). +1 per state-religion building in the Industrial / Information eras is weaker
    than either - accepted as modest, named here.
  - Kaiserswerth (Industrial) `iGlobalHealth 1`: Bazalgette's Sewers (Industrial, same technology), Penicillin
    (Industrial, +2).
  - Coventry (Atomic) `iGlobalWarWearinessModifier -10`: World News Network (Atomic, -10), Mt. Rushmore (-25), CN Tower
    (-75).
  - Officina `GlobalBuildingExtraCommerces` +1 research per Printer's Workshop: modest (one per city at most).
  - Wieliczka two free Salt: a resource, the usual wonder effect.
- Capstone, unit, re-home rulings: none in this batch.

## 3. Facts

The six single-source details of `factcheck_PF.md` plus a few more were sent to a page-fetch helper (English
Wikipedia, read 2026-11-28, verbatim text only). Result and action:

| detail | finding | text now |
|---|---|---|
| Saint Sophia: thirteen domes | CONFIRMED ("topped with 13 domes") | kept |
| Saint Sophia: graffiti "scratched by worshippers" | page: more than 7,000 inscriptions and drawings left "by priests and visitors" | "thousands of medieval inscriptions and drawings left by priests and visitors" |
| Saint Sophia: first library of Rus | CONFIRMED (Yaroslav, 1037) | kept |
| Saint Sophia: "after his victory over the Pechenegs" | not checked by any source | removed; founding: 1037 (Primary Chronicle) vs 1011 (UNESCO, Nikitenko) - the text now says other sources point to an earlier date |
| Wieliczka: "hundreds of kilometres on nine levels" | 287 km CONFIRMED; nine levels NOT FOUND | "more than 280 kilometres ... depth of 327 metres" |
| Wieliczka: "first twelve sites" of 1978 | on the original 1978 list CONFIRMED; the count 12 not on the page | "placed on the first UNESCO list" |
| Coventry: tapestry of Christ in glory | CONFIRMED (Sutherland) | kept |
| Coventry: partner churches in Dresden and Berlin | NOT FOUND (the network page names 150 organisations in 60 countries) | "a ministry of reconciliation that now links partner churches and centres in many countries" |
| Channel Tunnel: 1802 plan "shown to Napoleon" | Mathieu-Favier's 1802 proposal CONFIRMED; Napoleon NOT FOUND | "A French mining engineer, Albert Mathieu-Favier, proposed a tunnel ... in 1802"; "more than once in the nineteenth century" -> "before the modern project" |
| Channel Tunnel: 50 km, about 38 km undersea, longest undersea section; breakthrough 1 December 1990; 1988; 6 May 1994 | CONFIRMED (50.46 km) | kept ("50 kilometres", "almost 38") |
| Copenhagen: Heisenberg's principle "there" | Feb 1927 and Heisenberg as Bohr's assistant in Copenhagen 1926-27 CONFIRMED; "at the institute" not stated | "Bohr's assistant in Copenhagen, developed his uncertainty principle in February 1927" |
| Copenhagen: help to refugees after 1933 | CONFIRMED (Bohr page: temporary jobs at the institute, support) | reworded to what the page says |
| Copenhagen: opened 3 March 1921; renamed 7 October 1965 | CONFIRMED (body + nbi.ku.dk; the Bohr page's lead says 1920, the body and the institute 1921) | kept |
| Tallinn: UNESCO 2003 / 2008 | CONFIRMED | kept |
| Tallinn: stage "for the festival of 1960" | built 1959, first used by the 1960 festival | "built there in 1959 and first used by the festival of 1960" |
| Tallinn: "forbidden national songs"; "the Singing Revolution that began there" | page: "to sing patriotic hymns"; origin of the movement not claimed | "patriotic songs"; "this Singing Revolution led ..." |
| Obninsk: AM-1 Atom Mirny, 27 June 1954, 29 April 2002 | CONFIRMED | kept |

No other text depended on an unchecked figure (the author's two-source table in `factcheck_PF.md` stands).
No quotations in this batch (wonders carry none).

## 4. Text rules

ASCII / no percent / no markup: the generator's `check_text` asserts it, and the validator passed. No text ends on
"leads to" or names an era. Word counts 114-144 (buildings 90-160); strategies one or two sentences, no numbers.
Names of bodies (rule: no living organisations): **kept as historical names** - Stockholms Banco (failed 1668),
Stasi Records Agency (passed to the Federal Archives in 2021), Copenhagen Institute for Theoretical Physics (renamed
1965), Kaiserswerth Deaconess Institute (the historical name of the 1836 foundation; today's body bears another
name), Officina Plantiniana (now a museum), Sacra Infermeria (now a conference centre), Stoke Mandeville Games (the
historical games; today's events have other names). Moscow Metro, Channel Tunnel, Joint European Torus (closed 2023)
and Vindeby (dismantled 2017) are structures, not organisations. The Stasi text is written as a museum label.

## 5. Engine sense

Each entry read against the shape of live wonders of its era (Great Lighthouse, Bell Rock Lighthouse, Sistine
Chapel): tags the building kind reads, `PrereqOrBuildings` / `PrereqInCityBuildings` alive in the era (Lighthouse at
Masonry; Castle at Engineering with Star Fort and Imperial Fortress as the replacement chain; Subway Station at Mass
Transit = Moscow Metro's own technology; Bank at Banking, before Central Banking; Printer's Workshop at Printing
Press = Officina's technology), `MAPCATEGORY_EARTH`, no food, no population, no `ObsoleteTech`; National Wonders
`iMaxPlayerInstances 1` + `bNeverCapture`, World Wonders `iConquestProb 100` + `bNukeImmune`; prices = rule_WW /
rule_NW at cost_col (verifier).

## 6. Art requests

48 rows (icon + splash per wonder); every brief says shape, material and setting in one line; no two wonders share a
silhouette (lighthouse tower, bridge of piers, domed church, salt chapel, brick castle, onion domes, press, spires,
...). Nothing changed.

## 7. Open / to re-run after the plan is final

- Tallinn Song Festival Grounds: when `TECH_HZ_SELF_DETERMINATION` enters the plan the generator moves it there by
  itself (no FALLBACK line). The draft puts that technology BEFORE Human Rights (cost col 78) and Minority Rights
  (82), so its price will FALL: re-run `gen_pf.py` + `verify_pf.py`; if its value rises above about 1.6 x the
  Atomic median (5.24; i.e. above 8.4 per 1,000 - reached at a WW price under about 6,600) trim its culture
  (25 -> 20) in the table. If the plan drops the technology, the fallback stays.
- Every other PF technology is a live (core or round-7/8 pack) technology: nothing else moves with the plan.
