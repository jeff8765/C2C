# Review of batch RB (the Bazaar) - r11-rev-t2, 2026-11-28

Plan FINAL. All fixes through `_work\gen_rb.py` (and `verify_rb.py`, `notes_RB.md`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rb.py` | runs, 7 technologies from the plan, no PROVISIONAL | the same |
| `names_r11.py --batch RB` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RB` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 |
| `verify_rb.py` | 0 problems | 0 problems |

T = 7, nothing dropped: Market Wardens x46, Trade Fairs x59, Department Stores x93, Mail Order x94, Consumer
Protection x118, Electronic Commerce x127, Personal Fabrication x147.

## 2. Rulings

- **Capstone Ladies' Mile trimmed exactly**: the capstone rule counts the prerequisite WONDERS' cost plus its own
  (PRIMER 4.2, `capstone_scan.py`); RB's prerequisites are ordinary buildings, so the target is 1.5 x own iCost 1740 x
  Industrial median 5.63 / 1000 = 14.7 (the author's verifier added the prerequisites' cost, 42.9; changed so that RB
  is judged like the other threads). Was 56.6, now 15.0: every Agoranomion +1 gold, every Court of Piepowder +1 gold,
  own +1 gold +1 culture, Great Merchant points 1, tourism 4 (removed: +1 happiness for every Bargain Basement - 21 of
  the old value alone -, +4 gold, +2 culture, the larger per-copy lines). `bForceNoPrereqScaling 1` as BELL;
  FreePromoTypes TRADITION_BAZAAR present.
- **Minitel** on its final price (13,230 at cc91): value 53.0 vs the Information median need 46.2 = 1.15 x - above the
  median, below the 1.6 ceiling. Kept.
- **Market Inspectors**: Market Wardens x46 -> Guard x55 = 9 columns on the final grid (at least 8): kept.
- **Mail Order quotation** replaced by an honest epigraph from a mail-order document: "We hoist our Flag in the Port
  of Supply, and right away we sail to the Ports of Demand - the Homes of the People. This Catalogue is our Ship." -
  the motto of a British mail-order catalogue of May 1932 (Littlewoods), as Wikipedia "Mail order" prints it (read
  today; em dash as a hyphen, the closing ellipsis left out). The attribution names no firm in the game text.
- The five items named after defunct houses stay (ruling): Wanamaker's Grand Depot, Royal Welsh Warehouse, Minitel,
  Ladies' Mile and the rest as the notes list them.
- Empire-wide lines: Royal Welsh Warehouse (+1 happiness on every Catalogue Warehouse) and Minitel (+2 gold on every
  Fulfilment Centre) act only through the thread's own buildings, as the capstones' per-copy lines do; no wonder
  gives a trade route or a percent in every city. Consumer Protection's tech effect iHappiness 1 is 1 of 7 (whitelist).
- Units: Market Inspectors 46 -> 55 (9), Fair Convoy 59 -> Freight 87 (28); role scans clean.
- **Texts**: every hand-written "they lead on to <technology>" (6 strategies) and the pedia endings that named a
  neighbour technology ("became the privileges written into Charters", "a step towards Stock Brokering", "led on to
  Consumerism", "a root of Consumerism ... Direct Merchandising", "Mass Media ... Digital Rights and Direct
  Merchandising", "grew into Megacorporations", "the basis of Lunar Manufacturing and of Planetary Economics") were
  rewritten without technology names.

## 3. Facts (read today on en.wikipedia)

- Upper Trading Rows "opened in 1893" -> built 1890-1893 (the page: current structure opened 1894).
- "the first Japanese department store opened in Tokyo in 1904" - not on the Mitsukoshi page -> "Tokyo had department
  stores of its own early in the next century".
- Medina del Campo among the later fairs - not on "Champagne fairs" (Bruges, Cologne, Frankfurt, Geneva, Lyon) ->
  removed.
- Refabricator "2019" -> "from 2018" (delivered to the station 19 November 2018), in the technology and the Feedstock
  Reclamation Plant.
- Confirmed: UN Guidelines for Consumer Protection 1985; the 1966 motor-vehicle safety act; fab labs, Vigyan Ashram
  in India 2002, "How To Make (Almost) Anything"; ISS printer 2014; Pryce-Jones 1861, Royal Welsh Warehouse, Ward
  1872 single sheet, Sears 1888 watches (Wikipedia "Mail order").
- Still memory, standard, kept: the aediles' edict on sales (Digest 21.1); the fab labs' first year 2001 (the grant
  year is cut off in the extract).
