# Review of batch RH "the Saddle" (round 11) - reviewer r11-rev-t1, 2026-11-28

Plan FINAL. RH rows: Camel Saddles x33 and Pastoral Nomadism x34 (Ancient, cc31), **Riding Academies x73, Veterinary
Schools x76** (the architect's order repair: riding academies before veterinary schools), Ranching x94 (Industrial,
cc70), Livestock Genomics x128 (Information, cc92), Legged Robots x157 (moved Nanotech -> **Transhuman**, cc115). No
technology dropped, no spare placed. Generator re-run; no PROVISIONAL line.

| check | before | after |
|---|---|---|
| `validate_r11.py staging\RH` | ERRORS 5, WARNINGS 0 | **ERRORS 0, WARNINGS 0** |
| `names_r11.py --batch RH` | - | 0 clashes |
| `_work\verify_rh.py` | - | **ERRORS 0, WARNINGS 0** |
| role scan (final grid) | - | 0 edges (no unit has an upgrade target), nothing can hide |

## Changes (all through `_work\gen_rh.py`)

1. **Capstone Royal Veterinary School of Lyon** trimmed to the capstone rule exactly: 37.4 -> **7.1** against 1.5 x
   1160 x 4.07 / 1000 = 7.1 (Veterinary Schools is Renaissance). Kept: +1 research on every Veterinary College,
   animal units heal 20 more there, disease -5, education 1, the tradition (`USE_TRADITION` on; NA has staged it).
   `bForceNoPrereqScaling` 1 (round 8, CU). `verify_rh.py` measured the capstone against "own cost + the prerequisite
   buildings' cost" (target 21.2); capstone_plan's investment counts prerequisite WONDERS only, so for a thread capstone
   it is the own cost - the coordinator's "55 against 12.5" for RP is that reading. verify fixed; it now also requires
   -3 / +5 percent and the scaling tag.
2. **No food gifts** (THREAD_NOTES_R11 9, review brief 6): Estancia +2 food -> +1 production, +3 gold; Union Stock
   Yards +4 food +6 production +8 gold -> +8 production +10 gold (6.64 per 1,000 = 1.18 x the Industrial median);
   Genomic Breeding Centre +3 food -> +1 health. Texts that promised food changed.
3. **Robot Mule kept** (ruling: keep only if the XML does what the text says). It does: `HealUnitCombatTypes`
   HEALS_AS_PEOPLE iHeal 20 / iAdjacentHeal 10, `iNumHealSupport` 6, sub-combat HEALS_PEOPLE kept, Service Bots and a
   Gait Laboratory or Robotics Lab - exactly its Help text. One fault fixed: the Ambulance clone's default AI
   PROPERTY_CONTROL stayed although its disease PropertyManipulators were dropped -> DefaultUnitAI and UnitAIs now
   HEALER only.
4. **No "it leads to <technology>"**; Felt Makers' Yard strategy said "Two of them are needed for the Arzhan Kurgan"
   (the gate is one in the city) - corrected.
5. Wonders (per 1,000 / median): Arzhan Kurgan 12.79 / 12.45, Great Colonnade of Palmyra 12.75 / 12.45, Winter
   Riding School 6.17 / 4.07 (1.52), Union Stock Yards 6.64 / 5.63 (1.18) - all within 1-1.6. Palmyra's +2 trade
   routes are local (its city); Camel Saddles' iTradeRoutes:1 is the whitelisted Ancient technology effect. Palmyra
   stays with RH (ruling).

## Quotations - all seven now read verbatim by me

| technology | now | source read |
|---|---|---|
| Pastoral Nomadism | "They have contrived that no one who attacks them can escape, and no one can catch them if they do not want to be found." | Herodotus IV.46, Godley, Perseus text (the author's "house-carriers" wording was not Godley's; the page has "nomads and mounted archers ... carrying their dwellings on wagons") |
| Camel Saddles | Qur'an 88:17, Pickthall - unchanged | corpus.quran.com (Pickthall line read) |
| Riding Academies | "For what a horse does under constraint, as Simon says, he does without understanding, and with no more grace than a dancer would show if he was whipped and goaded." | Marchant, Scripta Minora (Loeb 1925), archive.org scan - the author's wording was not Marchant's |
| Veterinary Schools | Pasteur - unchanged | Wikiquote (author) |
| Ranching | Roosevelt - wording confirmed | Ranch Life (1888), archive.org text; it is not the opening sentence (source line fixed) |
| Livestock Genomics | Darwin - confirmed in full | Origin 1859 facsimile, Wikisource page 40 |
| Legged Robots | "A horse! A horse! My kingdom for a horse!" (capitals as printed) | Wikiquote "Richard III (play)" |

## Facts (saved reports fetch_004, fetch_013, fetch_015 and my own page reads)

- Arzhan: "about 120 metres", "larch-log chambers", "about 160 horses", "well over a hundred horses" are on no page;
  de.wikipedia gives "more than 100 m" and spruce timber -> "more than a hundred metres across", "timber chambers",
  "many horses".
- Palmyra: Temple of Bel blown up August 2015 (Wikipedia) kept; "the great arch at the head of the colonnade" (the arch
  stands mid-street) -> "the colonnade was damaged, though large parts of it still stand" (Great Colonnade page).
  Aurelian 272 kept (Zenobia's reign ends 272).
- Winter Riding School: 46 columns and the 1848 Reichstag confirmed (de.wikipedia), Lipica 1580 by Archduke Charles II
  (Lipizzan page), portrait saluted (Spanish Riding School page); the LENGTH differs (en 55 m, de 58 m) -> "a long white
  hall, 18 metres wide".
- Bourgelat directed the Lyon riding academy 1740-1765 (fr.wikipedia) - kept. Royal Veterinary College 1791 confirmed.
  Lancisi's "1711 ... around Rome, and the plague was stopped" not on his page -> his argument as the page quotes it.
  Lyon decree 4 August 1761 kept (fetch_004; fetch_015's "1762 or 1764" footnote is about the opening, which the texts
  give as early 1762 / royal title 1764).
- GE walking truck "created in 1965" -> "in the 1960s"; BigDog 2005, Glidden patent 1874, L1 Dominette genome 2009
  confirmed. Marius Hills pit "found by a Japanese orbiter in 2009" not on the page -> "a pit in the Marius Hills".

## Engine sense, art, other

Space buildings under the Transhuman caps (Hull Walker Bay production 6, -5 maintenance; Regolith Hauler Depot LUNAR
+ MARTIAN, production 8, research 4). Earth gates name whole live chains. Units: no upgrade edges; Cattle Drive Outfit
is a player's caravan (MERCHANT AI, as the live Mule Train). No worker unit (no WN builds). Art briefs are concrete
and distinct per building. Nothing calls its own technology by a wrong era.

## Open

- Nothing for the coordinator.
