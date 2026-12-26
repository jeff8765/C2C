# Review of batch ZI (round 14, infill F1 Classical / Medieval / Renaissance) - reviewer r14-rev-f, 2026-12-05

Method as in `..\..\ZL\_work\review_ZL.md`. Function search `..\..\ZL\_work\rev_dupes.py`, live buildings by
`content\r3\showb.py`, fact extracts `_work\rev_facts_zi.out` (checks `rev_checks_zi.txt`), new sources `_work\src_rev\`.
Helper `_work\rev_drop.py` replaced each dropped generator entry by a marker comment (reasons in `DROPPED`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zi.py` | 16 buildings | 13 buildings (3 dropped) |
| `names_r14.py --batch ZI` | 0 clashes | 0 clashes (claims of the 3 dropped names released) |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_infill.py ZI` | 16 plan rows, 0 FAIL | 16 plan rows, 13 buildings, 0 FAIL (dropped rows reported `dropped:`) |

## 2. Duplicates of live buildings (every function grepped; the notes' neighbour list missed two same-tech buildings)

| new | live building | verdict / change |
|---|---|---|
| Bronze Mirror Foundry (Catoptrics) | **Mirror Maker's Workshop**, same tech: bronze mirrors, Bronze Wares gate, gold + culture | **dropped** |
| Wakala (Merchant Inns) | **Funduq**, same tech: the same urban caravanserai (wikala = the Egyptian name; the author's own source lists khan, funduq, wikala as one thing), Warehouse gate | **dropped** (the author had flagged it) |
| Fabri Hall (Collegia) | **Collegium Schola**, same tech: the hall of a Roman craft association, +2 production, gold, crime; fire role = core Fire Brigade | **dropped** |
| Covered Slipway | **State Arsenal**, same tech: same coastal Shipyard gate, sea production +20, flammability 5; text retold the core **Venetian Arsenal** wonder (same tech) | made the arsenal's add-on (`PrereqInCityBuildings BUILDING_HZ_STATE_ARSENAL`); new text on the covered slips of Chatham (`src_rev\Chatham_Dockyard.txt`, `Slipway.txt`) |
| Dike Reeve's Court | live national **Water Board** (same tech; its text: 1255, William II, dijkgraaf, taxes, oldest democratic institutions) | kept as the local polder board; text rewritten so it no longer retells the wonder (farmers' stretches of dike, reviews, "Whom the water harms stops the water", bylaws) |
| Regalia Treasury | live **Crown Jewels** national wonder (English regalia in the Tower) | kept (Palace city only); the Tower / Jewel House half of the text replaced by the Vienna treasury (Rudolf II crown 1804, Bohemian insignia, narwhal tusk) |
| Clepsydra Tower | core Waterclock and live Water Master's Clock (water clocks, retire into the Townclock at Management) | kept (a public clock tower by the market), now retires the same way: ObsoleteTech MANAGEMENT -> Townclock, ReplacementBuildings Townclock (Clockworks col 54 > 45, as for the live water clocks) |
| Pest House | live Lazaretto, same tech (maritime quarantine station, harbour gate) | kept (the town's isolation house for its own sick); retires like the Lazaretto (Elixirs and Tonics -> Doctor's Office); replacements only Surgeon's Office / Medical Clinic / Healthcare Megacomplex - NOT the Doctor's Office (Plague Medicine col 53 < 57, it would lock the house out) |
| Bureau of Historiography | live Annals Office and Office of the Grand Historian (wonder), same tech | kept, noted: Tang compilation bureau vs annal lists vs the Han office; lighter than the Annals Office |
| Fossors' Lodge / Polder Mill | live Catacomb of Callixtus / Beemster Polder wonders, same techs | kept; the sentences naming the wonders' own sites replaced (four levels of a catacomb in general; windmills on the Old Rhine from 1408, first at Zoeterwoude) |

No duplicate for Armillary Workshop (Observatory is Renaissance), Robing Room (Office of Ceremonies is a court office),
Monastic Grange, Sluice House, Weir Keeper's House.

## 3. Strength, obsolescence, gates

Every remaining item at most its neighbour's weight (author's section 2 holds). No food or population gift (Sluice
House river-tile food, Polder Mill marsh-tile yields, Grange iFoodKept - precedents Noria, Modern Waterworks, Granary).
Gates: Palace (never replaced), Market / Warehouse / Shipyard lines in full, State Arsenal and Dike Reeve's Court (never
obsolete). Retirements added for the two buildings whose live neighbours retire (above).

## 4. Facts

Checked in the saved pages: armillary 4th c. BC China / 3rd c. BC Greece, Book of Jin 646-648 / 21 / Fang Xuanling /
Taizong, Liu Zhiji 699 / 708, Shitong quotation, Twenty-Four Histories, Robing Room (south end, Arthur, Dyce 1848-1864,
1941), Ctesibius 1,800 years / Huygens 1656, Tower of the Winds (Pentelic, octagonal, only surviving clock tower of
antiquity), fossors (fodere, lower clergy, Optatus, Cirta 303), catacombs (tufa, loculi, Domitilla 17 km), granges
(Cistercians first, conversi), water boards, sluice etymology, Pest house (definition, Richmond, Windmill Point 1847),
Imperial Treasury Vienna, flash locks 1295 / paddles / rymers, windpumps (late Middle Ages, Stevin 1586),
Kinderdijk 19 / 1738-1740 / 1997. Changes: the five rewrites above; Pest House's broken sentence ("In 1847, when ...:")
repaired. "Dike reeve" as an English word: not fetchable (Wiktionary rate-limited, no Wikipedia page); the live Water
Board text already uses it, so the name stays.

## 5. Text rules and art

ASCII, no percent sign, no ':' in names, no living persons. 13 art rows, silhouettes differ. Nothing to fix.

## 6. Open (coordinator)

- Catoptrics, Merchant Inns and Collegia each keep only their one live ordinary building; replacement rows would need a
  function that is really free.
