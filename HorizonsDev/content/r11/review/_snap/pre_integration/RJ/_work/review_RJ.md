# Review of batch RJ (the Jewel) - r11-rev-t2, 2026-11-28

Plan FINAL. All fixes through `_work\gen_rj.py` (and `verify_rj.py`, `notes_RJ.md`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rj.py` | runs, 7 technologies from the plan, no PROVISIONAL | the same |
| `names_r11.py --batch RJ` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RJ` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_rj.py` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |

T = 7: Goldsmithing x33, Enamelling x58, Gem Cutting x59 (Medieval; texts keep their centuries), Royal
Manufactories x76, Synthetic Gems x91, Diamond Synthesis x116, Microgravity Crystal Growth x147. No units (allowed).

## 2. Rulings

- **Capstone Green Vault trimmed exactly**: its prerequisites (2 Goldsmiths' Workshops, 2 Lapidary Mills) are
  ordinary buildings, and `capstone_plan.py` / `capstone_scan.py` count only prerequisite WONDERS in the investment, so
  the target is 1.5 x own iCost 1160 x Renaissance median 4.07 / 1000 = 7.1 (the author's 14.2 added the
  prerequisites' cost; `verify_rj.py` changed to the model). Was 23.8, now 7.4: every Goldsmiths' Workshop and Lapidary
  Mill +1 culture, tourism 1; removed: +1 happy, +4 gold, +4 culture, Great Artist points, the per-copy gold, and the
  happiness from Ivory, Amber and Pearls (no game reward for ivory). `bForceNoPrereqScaling 1` as BELL; FreePromoTypes
  TRADITION_JEWEL present. COORDINATOR: if the investment is meant to include the ordinary prerequisites, the target is
  14.2 - one reading must hold for all threads (RM RU RG RB RJ use own cost here).
- **Suger** verified: "The dull mind rises to truth through that which is material." as Wikipedia "Renaissance of the
  12th century" prints it (Panofsky's rendering). **Pliny** verified: "Indeed, there is no kind of fraud practised, by
  which larger profits are made." - Natural History 37.75, Bostock and Riley, at Perseus. Both sources recorded in
  `techs_RJ.tsv`.
- **Ivory and coral, soberly**: the Green Vault ends "One room holds carvings of ivory, a material that cost the lives of
  many elephants."; the Microgravity Gem Works names elephants killed for ivory, reefs stripped of coral and miners
  and divers in danger, plainly - kept; the capstone's ivory happiness removed.
- Re-home Malachite Lapidary Works -> Royal Manufactories: `rehome_check_r11.py` SAFE-EARLIER (62 -> 60.5); kept.
- World Wonders (ceiling 1.6 x): Sardis 17.6 / 12.45 (1.42), Pala d'Oro 7.15 / 6.71, Peacock Throne 9.0 / 6.71
  (1.34), Gobelins 6.08 / 4.07 (1.49). Their Great People rate percent and free ingots are local; no empire-wide line.
- Strategy texts: "; it leads to <technology>" removed.

## 3. Facts (page-fetch reports 16 and 17, then my own reads today)

- Report 17 NOT CONFIRMED / corrected: Sardis refinery "found in 1968 ... sixth century BC ... heated with salt" ->
  the Harvard-Cornell expedition (since 1958) found a Lydian industrial quarter for parting electrum (Wikipedia
  "Sardis"); Herodotus 1.50 read at Perseus (117 half-bricks, four of refined gold, a lion of refined gold) - kept;
  granulation "Royal Cemetery of Ur around 2500 BC ... Etruscans seventh century BC" -> Sumer some five thousand years
  ago, Etruscans in the first millennium BC; Skylab's indium antimonide removed (only "crystal growth" confirmed);
  Idar-Oberstein's grinders on benches removed (mills from the 18th century); Theophrastus' touchstone date removed.
- Report 16 corrected: Pala d'Oro "ordered from Constantinople in 976" -> "first commissioned in 976" (place not
  stated); Gobelins' 1667 edict, "royal manufactory of the furniture of the Crown" and its goldsmiths / Florentine
  inlayers removed (not on the page) - now "a general manufactory of furnishings ... tapestry and every kind of
  furniture" under Le Brun 1663-1690; Hannay 1879 added; ASEA's "split-sphere press" -> its own high-pressure apparatus;
  "Project Superpressure" removed; the "My hands began to tremble" line was never used.
- My reads: Royal Manufactories' mirror company "1665, workers lured from Venice" -> founded by Colbert, broke the
  Venetian monopoly, first great order the Hall of Mirrors (Wikipedia "Hall of Mirrors"); St Petersburg porcelain 1744
  and Czochralski 1916 confirmed; Fremy and Feil 1877 not on the Fremy page -> "Edmond Fremy grew small crystals of
  ruby from molten alumina" (report 16: Verneuil helped with Fremy's molten-alumina method); Pietre Dure's "at the
  Uffizi" and "worked in Prague ... and at the Gobelins" removed.
- Confirmed as written: Varna (fifth millennium BC), Cyprus enamel (13th-12th century BC), Jingtai 1450s, Limoges
  12th-13th centuries and the Becket caskets, Theophilus early 12th century, Geoffrey Plantagenet's plaque (d. 1151),
  Edward I's statute of 1300, the Peacock Throne (March 1635 at Agra, Bebadal Khan, 100 lakhs, Tavernier 1665, Nader
  Shah 1739), the Green Vault (1723-1729, Dinglinger 1701-1708, 4,909 diamonds, Dresden Green 41 carats 1742),
  Verneuil 1902 / 1904, Tavernier 1630-1668, jewel bearings 1704, Opificio 1588, Meissen 1710, Sevres 1756.
