# Batch UM - review (r11-rev-u1, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; rulings DECISIONS_R11 7.3 and 10 (UM). Changes through `_work\gen_um.py`.

## 1. Rebuild and checks

| check | before (re-run of the author's generator) | after |
|---|---|---|
| `gen_um.py` | 32 units | 32 units |
| `names_r11.py --batch UM` | 0 clashes | 0 clashes |
| `validate_r11.py staging\UM` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_um.py` | 0 errors, 1 warning (Tenth Legion 1.71 x its clone) | 0 errors, 1 warning (the same; ruled acceptable in decision 10) |

UM depends on no round-11 technology (all 32 on live technologies of live column 30 or later, so 25+ on the new grid
too) and has no upgrade edge, so nothing must be re-run for the final plan except the validator at install time.

## 2. Rulings

- Decision 7.3 / 10: every formation is world-unique (`iMaxGlobalInstances` 1 right after `Type`), has no
  `UnitUpgrades` and no `ObsoleteTech` (verify_um asserts it; I read the XML of four: Sherden Guard, Catalan Company,
  Night Witches, Buffalo Soldiers). No upgrade edge means no role scan and no 8-column window to check.
- "Regiments that still serve today": the four named formations (Harlem Hellfighters, Tuskegee Airmen, Buffalo
  Soldiers, Lafayette Escadrille) stay as ruled; the author's case-by-case table (notes decision 2) is consistent with
  the ruling for the other 28.
- Tenth Legion strength 12: accepted as ruled.

## 3. Facts - spot check of eight formations (step 3)

Fetched 2026-11-28 (English Wikipedia extracts) and compared claim by claim with the pedia:
- **The Ten Thousand** (Ten Thousand): 401 BC, about 10,400 at the start per Xenophon, Cunaxa, the generals seized
  and executed, Xenophon among the new leaders, Armenian winter, Thalatta from Mount Theches, Trapezus, service under
  Thibron of Sparta - all confirmed.
- **Tenth Legion** (Legio X Equestris): one of the legions Caesar took over in 58 BC; the mounted parley with
  Ariovistus and the name Equestris; the Sabis charge across the river into the Nervii's rear; Britain 55 BC; veterans
  settled at Narbo - confirmed (Pharsalus / Munda from the author's livius.org source).
- **Varangian Guard** (Varangian Guard): 988, Basil II, 6,000 men from Vladimir, Anna's marriage and the conversion,
  the Dane axe, Harald Hardrada, Anglo-Saxons under Alexios I, Anna Komnene's "axe-bearing barbarians from Thule";
  the page itself says the Guard lasted "until at least the mid-14th century" and mentions Varangians in 1453, so the
  text's "the end is not clearly recorded" is right - confirmed.
- **Knights Templar** (Knights Templar): white mantle and red cross, Baldwin II and the Temple Mount, Troyes 1129,
  Montgisard 1177, Hattin 1187, Acre 1291, the 1307 arrests and false confessions, Clement V 1312, most members
  non-combatants running the order's houses and money - confirmed. **Changed:** the founding year - the page's lead
  says 1118, its body 1119 with the Council of Nablus in January 1120 - so the text no longer gives a year ("began soon
  after the First Crusade"; one word trimmed elsewhere to stay at 160).
- **Streltsy** (Streltsy): the decree of 1 October 1550 on stationing one thousand men in and around Moscow, Kazan
  1552, lifelong and hereditary service, the Streletsky prikaz, risings of 1682 and 1698, public executions after 1698,
  disbanding completed only in the 1720s - confirmed.
- **Scots Greys** (Royal Scots Greys): three troops 1678, regiment 1681, grey horses at William III's inspection of
  1693, Ewart and the eagle of the 45th, 104 dead / 97 wounded / 228 of 416 horses, amalgamation with the 3rd
  Carabiniers in 1971 - confirmed.
- **Chindits** (Chindits): the chinthe, 77th Indian Brigade formed in 1942, Longcloth from 8 February 1943 with 3,000
  men, 818 lost, 2,182 back of whom about 600 unfit, Operation Thursday by glider from 5 March 1944, Wingate's crash on
  24 March, the last Chindit out of Burma in August 1944 - confirmed.
- **Night Witches** (Night Witches): the order of 8 October 1941 for three women's units, Raskova, Bershanskaya, the
  women in their late teens and early twenties, gliding with idling engines, no parachutes until 1944, more than 23,000
  sorties, 23 Heroes of the Soviet Union, 32 dead, disbanded 15 October 1945 - confirmed.

No other text was changed. The author's own two-source check (`factcheck_UM.md`) is thorough; nothing I read
contradicts it.

## 4. Free promotions - five checked against the promotion XML (and the engine)

`promochk.py` (my scratch tool) read the core and module PromotionInfos / PromotionLineInfos and compared each
promotion's qualifying combats (its own `UnitCombats` plus its line's `UnitCombatPrereqTypes`, minus `NotOnUnitCombatTypes`
of both) with the staged unit's `Combat` + `SubCombatTypes`:

| unit (combat) | free promotion | qualifies through | NotOnDomain | result |
|---|---|---|---|---|
| Sherden Guard (MELEE) | PROMOTION_SHOCK (line Shock, rank 1) | UNITCOMBAT_MELEE | sea | valid |
| Catalan Company (MELEE) | PROMOTION_GUERILLA1 (line Guerilla, rank 1) | UNITCOMBAT_MELEE | air, sea | valid |
| Bow Street Runners (LAW_ENFORCEMENT) | PROMOTION_POLICING1 (line Policing, rank 1, tech Conduct) | UNITCOMBAT_LAW_ENFORCEMENT | - | valid |
| Mysore Rocket Corps (SIEGE) | PROMOTION_BARRAGE1 (line Barrage, rank 1) | UNITCOMBAT_SIEGE | - | valid |
| Night Witches (EARLY_BOMBERS, air) | PROMOTION_ACCURACY (line Accuracy, rank 1) | UNITCOMBAT_EARLY_BOMBERS | - | valid |
| Buffalo Soldiers (MOUNTED) | PROMOTION_RUGGED1 (line Rugged, rank 1) | COMBATANT, GUN | air, sea | valid |

All agree with the author's model. Engine note (READ, `engine\c2c\Sources\CvUnit.cpp`): a promotion in the unit's OWN
`FreePromotions` is set at creation by `setFreePromotion` -> `setHasPromotion` without a qualification test (33376-33379),
and `isPromotionValid` returns true for it before any combat-class, tech or obsolete check (19667-19671), also in the
keep-check that strips invalid promotions (31547). So the class match decides only whether the promotion makes sense,
not whether it is granted; Policing I before its own technology (Conduct) is therefore fine, as the author assumed.

## 5. Text rules, art

- ASCII, no percent / markup, pedias within 90-160 words (verify_um); museum tone; no living persons named; aircraft
  types (Po-2, P-40, Hurricane, P-51) are historical designations, not brand item names.
- Help texts name no era.
- Art: 32 briefs of 244-296 characters, each a shape / material / setting line. One changed: the Lafayette Escadrille
  brief asked for "a painted Native American head emblem" - now "a round squadron badge" (a likeness of a living people
  on a button is better left out; the history in the pedia is untouched).

## 6. Open

- Bench (from the author): free promotions granted at creation (Policing I before Conduct etc.) - the engine reading
  above says they attach; a game test confirms it.
- Nothing for the coordinator.
