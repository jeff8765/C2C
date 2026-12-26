# Review of batch RT (the Tomb) - r11-rev-t3, 2026-11-28, on the FINAL plan

Every change is in `_work\gen_rt.py` (and the checker `_work\verify_rt.py`); the staged files were regenerated.

## 1. Rebuild and re-check

| check | before (author's staged files) | after |
|---|---|---|
| `validate_r11.py staging\RT` | ERRORS 8, WARNINGS 4 (Remembrance unknown; 5 prices on provisional columns) | ERRORS 0, WARNINGS 0 |
| `gen_rt.py` | "PROVISIONAL: TECH_HZ_REMEMBRANCE" | plan source: plan; no PROVISIONAL line |
| `verify_rt.py` | 0 problems (provisional) | 0 problems |
| `names_r11.py --batch RT` | 0 clashes | 0 clashes |

`plan_rows()` now skips a drafted technology the plan does not hold once `TECH_PLAN_R11.final` exists.

**Remembrance dropped** (DECISIONS_R11 18): its four texts and its `techs_RT.tsv` row are gone. Its War Memorial,
Soldiers' National Cemetery and the capstone (Imperial War Graves Commission) moved to **Garden Cemeteries** (column
76, the only RT technology between Parish Registers 65 and Ancient DNA 151; the coordinator named it). Garden
Cemeteries' pedia gained one sentence that ties the national and war cemeteries to the garden-cemetery idea (true dates:
Gettysburg 1863, war cemeteries after 1918), its strategy names the five items. Its `iHealth:1` stays; Remembrance's
`iHappiness:1` went with it. Nothing outside RT named Remembrance.

Consequence the coordinator should know: Garden Cemeteries now carries TWO World Wonders (Mount Auburn and the
Soldiers' National Cemetery) and the batch four World Wonders for six technologies (quota round(6/2) = 3, "at most one
per technology"). I kept both because the coordinator's ruling moved the cemetery there; `verify_rt.py` allows exactly
this one exception (T_DRAFT = 7, TWO_OK = Garden Cemeteries). If the coordinator prefers the quota, drop the Soldiers'
National Cemetery from SPEC (its War Memorial stays).

## 2. Rulings

- Re-homes (`rehome_check_r11.py`, final plan, d on the new grid): Mausoleum of Maussollos Calendar 38 -> Mausolea 44
  SAFE-LATER +6; Royal Tomb same, +6; Pere Lachaise Medicine 84 -> Garden Cemeteries 76 SAFE-EARLIER -8; Genealogy
  Center Archeology 71 -> Parish Registers 65 SAFE-EARLIER -6. TOGETHER: nothing waits longer. All four kept;
  **Terracotta Army withdrawn** (ruling: not re-homed).
- Capstone: on Garden Cemeteries (Renaissance), investment 4,320 (own 1,160 + 3 x 280 + 2 x 580 + 2 x 580), rule 1.5 x
  4.07 x 4.32 = 26.4. The author's effects were worth 62.6 there; now 26.9 (1.02 x): every War Memorial / Necropolis /
  Rural Cemetery +1 culture (GlobalBuildingExtraCommerces), war weariness -15 percent in all cities, +2 culture,
  +1 happiness, Great Statesman 2, tourism 3, tradition TOMB. Its per-War-Memorial happiness line went.
  `bForceNoPrereqScaling 1` after `PrereqAmountBuildings`, exactly as the installed round-8 Bell capstone
  (`Horizons_CU_CIV4BuildingInfos.xml`). NOTE for the coordinator: of the 20 installed round-8 capstones only the Bell
  (CU) carries the tag; the other 19 scale with map size (CvPlayer::getBuildingPrereqBuilding: x the world size's
  iBuildingPrereqModifier). I followed decision 13's stated aim (the stated count on the Giant map).
- World Wonders, value / era median on the final plan: Augustus 1.55, Callixtus 1.58 (Classical, unchanged); Mount
  Auburn was 2.6 x the Renaissance median -> its player-wide "every Rural Cemetery +1 happiness" line removed, now 1.48;
  Soldiers' National Cemetery was 1.83 -> culture 5 -> 3, Great Statesman 3 -> 2, now 1.59. The checker now also
  refuses a WW above 1.6 x and a capstone above 1.05 x the rule.
- Empire-wide lines: global war weariness -20 (Soldiers' National Cemetery) has the live Renaissance precedent of the
  Chappe Telegraph Line (-25); `BuildingHappinessChanges` +1 on a World Wonder has many live precedents (Classical:
  Gardens of Pasargadae, Baths of Caracalla; Renaissance: British Museum, Saltaire ...). No trade-route lines.
- Units: none (the thread may have none, decision 10).

## 3-4. Facts and quotations (factfetch reports 020 and 069; Wikipedia pages read by the reviewer)

| item | result |
|---|---|
| Cyrus inscription (Mausolea quote) | Arrian / Chinnock verified; now the full sentences "O man, I am Cyrus, son of Cambyses, who founded the empire of the Persians, and was king of Asia. Do not therefore grudge me this monument." |
| Jerome quote (Catacomb Burial) | no published translation found: REPLACED by the tomb inscription "Fabian, Bishop, Martyr." (Wikipedia "Pope Fabian": Greek inscription, Catacomb of Callixtus, died 20 January 250) - honest epigraph |
| Cromwell 1538 wording (Parish Registers) | not found verbatim: REPLACED by Graunt's sentence on how the searchers learn of a death (quoted in Wikipedia "John Graunt"); the pedia keeps the confirmed facts (5 September 1538, vicar general, coffer) |
| Loudon title | semicolon as Wikipedia prints the title |
| Graunt 1662 | book is 1662 Old Style / 1663 New Style: text now "in the 1660s"; haberdasher, first life table confirmed |
| Pere Lachaise decree 1804 | confirmed (decree of 12 June 1804, fr.wikipedia) |
| Columbarium of Pomponius Hylas "painted stucco" | not confirmed: now "of the first century AD, still keeps the mosaic panel with griffins at its entrance" (confirmed); "shares bought and sold" and "monthly dues" removed (not confirmed) - burial clubs "guaranteed their members a decent funeral" (Wikipedia "Collegium (ancient Rome)"); same fix in the Catacomb Burial pedia |
| Kipling and the Stone of Remembrance | page says "proposed": capstone text now "proposed the words" |
| Ware, Gettysburg (Everett two hours, Lincoln two minutes), Unknown Warrior, Binyon | confirmed (Binyon left with Remembrance) |
| Glasgow Necropolis "founded by companies" | wrong (Merchants' House): sentence now "opened in Britain in the 1830s" |
| quagga 1984 | Berkeley and "museum specimen ... over 150 years" confirmed (Wikipedia "Ancient DNA"); "dried muscle of a museum skin" replaced |
| Denisova 2010, Neanderthal 2010 | confirmed (2010 identification from a finger bone) |
| Srebrenica / ICMP, Fromelles 2010 DNA | confirmed (6,993 Srebrenica identifications by July 2020; first 75 Fromelles identifications 17 March 2010) |
| BGH 12 July 2018 | confirmed as "the contract for an account passes to the heirs"; "dead daughter" and "like letters and diaries" removed (not on the page) |
| Ohman and Watson 2019 | not confirmed: sentence removed |
| GDPR recital 27 | confirmed verbatim (gdpr-info.eu) |
| human composting | "within weeks" -> "in one or two months" (Wikipedia) |

Still from standard knowledge, not re-fetched (low risk): Halicarnassus about 350 BC, Hadrian's tomb AD 139, First
Emperor 210 BC, Twelve Tables burial rule, two-minute silence 1919, Mount Auburn details (fetch 020 confirmed most).

## 5-7. Text rules, engine, art

No era names, no "leads to", no "grew out of" in any RT text; ASCII; IWGC is the historical name of a body that today
has another name (kept, as the author argued). XML read against live neighbours: tags as live wonders use them,
ConstructCondition population gates, river gate on Augustus, space buildings under the round-9 caps (no percent, no
food). Art: 24 rows (the Remembrance tech icon went), every brief describes shape, material and setting; the eight
ordinary buildings differ in silhouette.

## Open

- Coordinator: two World Wonders on Garden Cemeteries (keep / drop the Soldiers' National Cemetery).
- Coordinator: `bForceNoPrereqScaling` is on only 1 of 20 round-8 capstones (see 2).
