# Batch EC - stories of round 11 "Grandeur", part 3

Author `r11-ec`, 2026-11-28. Generator `_work\gen_ec.py` (ONE table: every name, number and text), checker
`_work\verify_ec.py`. Files: `Modules\Horizons\Horizons_EC_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_EC_CIV4GameText.xml`, `art_EC.tsv`, `stories_EC.tsv` (for batch LG's
pacer data: `trigger era rank thread tech`), this file (the table below is written by the generator).

Rules (DECISIONS_R11 11, PRIMER 4.12, memory note c2c-event-authoring-gotchas): twenty true stories, two per thread
(RX the Helix, RR the Gear, RV the Screen, RQ the Quest, LB the Beacon, LF the Frost, LQ the Quantum, LE the Ledger,
LM the Mirror, LA the Fathom) and exactly two per era, Ancient (01) to Stellar (10); EC's ranks are 4 and 5 in every
era (the earlier thread of the batch order RX RR RV RQ LB LF LQ LE LM LA gets 4). Every trigger: `iWeight -1`,
`PythonCanDo hzGrandeurStoryTurn` (batch LG's pacer, not written yet), once per civilization (not recurring),
`bPickCity`, `iMinPopulation` by era (round 8's ladder), `AndPreReqs` = the one technology, `ObsoleteTechs` = the
era gateway two eras later (none for Transhuman and Stellar). ONE choice per story, with no cost of any kind and no
culture (a positive `iCulture` choice can be unavailable in a city near the int32 culture ceiling, and a trigger whose
only choice is unavailable re-fires every turn): gold (game-speed scaled, round 8's era envelope), festival turns,
+1 health or +1 happiness (permanent, city), or one free live specialist. Never `iTechPercent`, `iFood`,
`iFoodPercent`, `<Properties>`, `BuildingExtraHappies/Healths`, `iMaxPillage`, plot changes, `AdditionalEvents`.

Technology of a story: the thread's own technology of that era (plan rows of round 11, else the draft) where one
exists; else a fitting LIVE technology of that era at live column 25 or later (decision 3). Future eras (Nanotech,
Transhuman, Stellar) are sober vignettes in the future tense of the game, each built on a real, named proposal.

## 1. The layout (thread x era), written first

| thread | 01 Anc | 02 Cla | 03 Med | 04 Ren | 05 Ind | 06 Ato | 07 Inf | 08 Nan | 09 Tra | 10 Ste |
|---|---|---|---|---|---|---|---|---|---|---|
| RX Helix | | | | | Oxford debate 1860 | | | island gene drive (vignette) | | |
| RR Gear | | Demetrius' snail c. 310 BC | | | | | | | | Daedalus wardens (vignette) |
| RV Screen | | | eclipse in a dark room 1544 | | | | Mariner 4 in pastels 1965 | | | |
| RQ Quest | | | | | Nansen meets Jackson 1896 | Bathysphere bolt 1932 | | | | |
| LB Beacon | Feast of Lamps at Sais | | | | | | | | | laser beacon (vignette) |
| LF Frost | ice house of Terqa c. 1780 BC | | | | | | | | torpor crew (vignette) | |
| LQ Quantum | | | | Papin's safety valve 1679 | | | Feynman's quantum simulation 1982 | | | |
| LE Ledger | | | | Tableau economique 1758 | | Schelling's focal point 1960 | | | | |
| LM Mirror | | | Charlemagne's swims at Aachen | | | | | two hours a day (vignette) | | |
| LA Fathom | | divers of Byzantium 190s AD | | | | | | | Titan submarine (vignette) | |
| per era | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

Rejected because another text of the pack already tells the episode (searched in every GameText of the installed
game and of `staging`, encyclopedia texts included): the Laws of Eshnunna price line (TI), the Babylonian
Astronomical Diaries (JA project, XA), Scyllias the diver (UR), the Puy de Dome ascent (LQ's own technology text),
Guericke's hemispheres (LQ wonder), the Paris lanterns and medal of 1667-69 (LB's own texts), Glaisher's ascent (XB
biography), Biosphere 2 and Mars-500 (BL, BH, DV, core), the Bose-Einstein condensate of 1995 (BL), the first
instant replay and Earthrise (RV, FB, FW), Kitty Wilkinson (CO), the Guinea Pig Club and Sandow's competition (LM),
Frederic Tudor's ice (LF), the MONIAC (LE's Phillips Machine), the first spectrum auctions and the Flood-Dresher
game of 1950 (LE), the NASA study of self-copying factories (BR, WI), Forward's laser sails (AO, BQ, BY), the HOPE
Callisto study (BY, RQ), Thales and the olive presses (ZA), Halley's Breslau annuities (TN), the Micius satellite
(FW, LQ), Ptolemy II's procession (ZG), Thucydides' divers at Syracuse (UR), the Excelsior jump (RQ). Planned and
dropped: Franklin's street lamp (the Beacon's Ancient slot was the better fit; idea left below), John Evelyn's
Papin supper (not confirmed by two fetches).
