# Batch RB - the Bazaar (round 11 "Grandeur", thread of shops and consumption)

Author `r11-rb`, 2026-11-28. Generator `_work\gen_rb.py` (one table; every XML / tsv / json file is written from it),
checker `_work\verify_rb.py`, fact check `_work\factcheck_RB.md`. Pattern: `staging\RD` (helpers and file shapes),
content our own. Run from `HZ`:

    python staging\RB\_work\gen_rb.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\RB\_work\verify_rb.py     quotas, prices, values, space caps, upgrade columns, role scan, texts, sources
    python tools\validate_r11.py staging\RB  ERRORS: 0
    python tools\names_r11.py --batch RB     0 clashes

REVIEW 2026-11-28 (r11-rev-t2, `_work\review_RB.md`): plan FINAL, all 7 technologies placed, no PROVISIONAL price. Capstone trimmed to 1.5 x OWN cost x era median (14.7; RB's prerequisites are ordinary buildings, so the investment is the capstone's own iCost - verify_rb changed) and given bForceNoPrereqScaling; every "leads on to <technology>" and "grew into <technology>" removed; Mail Order quotation = the 1932 catalogue motto as quoted in Wikipedia "Mail order" (Defoe line dropped); Medina del Campo, Tokyo 1904 and the Refabricator's 2019 replaced by what the pages say (Upper Trading Rows built 1890-1893; Refabricator delivered November 2018). Sections below keep the author's history.

STATUS 2026-11-28: complete and PROVISIONAL for five technologies. verify_rb 0 problems; names 0 clashes;
validate_r11 ERRORS 0, WARNINGS 13 (all R11-K1 "only in the draft" and "iCost not checked" for the five draft
technologies). The capstone's tradition promotion is staged by NA, so the `FreePromoTypes` block is ON.

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` (partial, 05:01) holds TWO of the seven RB technologies: Market Wardens (CLASSICAL, x_new 46,
cost_col 40, OR Collegia, AND Currency + Code of Laws, required by Charters) and Trade Fairs (MEDIEVAL, x_new 59,
cost_col 49, OR Herring Fishery, AND Feudalism + Currency, required by Stock Brokering). `weave\plan_by_thread_r11.tsv`
does not exist yet (the generator reads it too once it does). No `spare` row of RB (Chain Stores, Shopping Arcades) is
placed. The other five keep a PROVISIONAL cost_col = the middle cost_col of the live technologies of the draft era:
Department Stores 67, Mail Order 67 (Industrial), Consumer Protection 79 (Atomic), Electronic Commerce 92
(Information), Personal Fabrication 105 (Nanotech).

When the plan is complete: re-run the generator (prices follow), then the verifier (wonder values, upgrade columns),
then CHECK BY HAND the neighbour names in the texts of the five draft technologies - they name the DRAFT's neighbours
(Department Stores: Consumerism; Mail Order: Consumerism, Direct Merchandising; Consumer Protection: Mass Media,
Digital Rights, Direct Merchandising; Electronic Commerce: Direct Merchandising, Megacorporations; Personal
Fabrication: Lunar Manufacturing, Planetary Economics). Market Wardens and Trade Fairs already name the plan's
(Charters; Stock Brokering). If a technology is dropped the generator stops with a message: move its buildings to the
nearest RB technology and delete its TECHS entry. Re-home conditions that depend on the final columns are in
`rehome_RB.tsv` (Department Store, Mail Order Catalogue).

## What I made

Two of seven technologies carry a whitelist effect: Trade Fairs `iTradeMissionModifier:25` (the fair convoys),
Consumer Protection `iHappiness:1`.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Agoranomion | BUILDING_HZ_AGORANOMION | REG | Market Wardens | +2 gold, -5 crime; Market (or Supermarket / Hypermarket) |
| Trajan's Market | BUILDING_HZ_TRAJANS_MARKET | WW | Market Wardens | +7 gold, +4 culture (doubles), +1 trade route, 2 Merchant slots, Great Merchant 2, tourism 3; pop 6, Agoranomion |
| Court of Piepowder | BUILDING_HZ_COURT_OF_PIEPOWDER | REG | Trade Fairs | trade route yield +10 percent, +1 gold, -4 crime; Market chain |
| Bargain Basement | BUILDING_HZ_BARGAIN_BASEMENT | REG | Department Stores | +1 happiness, +3 gold; Trading Post / Shopping District |
| Wanamaker's Grand Depot | BUILDING_HZ_WANAMAKERS_GRAND_DEPOT | WW | Department Stores | +12 gold, +4 culture (doubles), +2 happiness, +10 percent gold, Great Merchant 3, tourism 4; pop 9, Bargain Basement |
| Ladies' Mile | BUILDING_HZ_CAPSTONE_BAZAAR | NW capstone | Department Stores | every Agoranomion +2 gold, every Court of Piepowder +2 gold +1 culture, every Bargain Basement +1 happiness; +5 gold, +3 culture, Great Merchant 2, tourism 4, tradition BAZAAR; needs 3 Agoranomia, 2 Courts, 2 Basements |
| Catalogue Warehouse | BUILDING_HZ_CATALOGUE_WAREHOUSE | REG | Mail Order | +4 gold, +2 production; Post Office (or Hypermarket, its successor) |
| Royal Welsh Warehouse | BUILDING_HZ_ROYAL_WELSH_WAREHOUSE | WW | Mail Order | +10 gold, +3 culture (doubles), +1 trade route, every Catalogue Warehouse +1 happiness (player-wide), Great Merchant 2; pop 7, Catalogue Warehouse |
| Product Testing Laboratory | BUILDING_HZ_PRODUCT_TESTING_LABORATORY | REG | Consumer Protection | +1 health, +1 happiness, +2 research, -3 crime, -3 disease; Trading Post / Shopping District |
| Fulfilment Centre | BUILDING_HZ_FULFILMENT_CENTRE | REG | Electronic Commerce | +7 gold, +2 production; power, Trading Post / Shopping District |
| Minitel | BUILDING_HZ_MINITEL | WW | Electronic Commerce | +18 gold, +14 research, +5 culture (doubles), every Fulfilment Centre +2 gold (player-wide), Great Engineer 2, education 5; pop 10, power, Fulfilment Centre |
| Habitat Print Shop | BUILDING_HZ_HABITAT_PRINT_SHOP | REG orbital | Personal Fabrication | +3 happiness, +8 gold, +4 culture |
| Feedstock Reclamation Plant | BUILDING_HZ_FEEDSTOCK_RECLAMATION_PLANT | REG orbital | Personal Fabrication | +6 production, +1 health, +4 gold |
| Market Inspectors | UNIT_HZ_MARKET_INSPECTORS | unit (law) | Market Wardens | clone of UNIT_PATROLS; city crime -10; needs an Agoranomion; upgrades to Guard |
| Fair Convoy | UNIT_HZ_FAIR_CONVOY | unit (trade) | Trade Fairs | clone of UNIT_SUPPLY_TRAIN; trade mission 80, hurry; upgrades to Supply Freight |

Counts: ordinary 8 (= T + 1; 6 Earth, 2 orbital), World Wonders 4 (= round(7 / 2), one each on Market Wardens,
Department Stores, Mail Order, Electronic Commerce), National Wonder 1 (the capstone, on Department Stores = the third
of seven), units 2. Nothing obsoletes (no XR folding needed). Values (verify_rb, `wonder_rebalance.value()`):
Trajan's Market 14.7 / need 13.4, Wanamaker's Grand Depot 32.9 / 26.0, Royal Welsh Warehouse 40.9 / 26.0, Minitel
53.0 / 48.3 (provisional column), capstone 56.6 / 39.5 (1.5 x Industrial median x investment 4,680 = own 1,540 + 3 x
280 + 2 x 380 + 2 x 770). These move when the plan fixes the five draft columns - re-run the verifier. No Trade Fairs
World Wonder: the two live fair wonders (Troyes Trade Fair, Scarborough Fair) move there (re-homes 1-2).

Unit prices: the column median of `cost_levels_r8.tsv` is skewed at a single column (cost_col 40 says 1,120 for one
unit), so `unit_cost()` takes the lower median of the column medians within +-3 cost columns: Market Inspectors 275
(Patrols 210 -> Guard 330), Fair Convoy 355 (Supply Train 240, Mule Train 330, Supply Freight 660).

### Names: brands and living companies (AGENT_RULES 9) - decided per item

- **Wanamaker's Grand Depot**: the store of John Wanamaker (died 1922) in Philadelphia, 1876-1910. The Wanamaker's
  chain stopped trading in 1995 (converted to Hecht's); the Grand Depot building was razed for the 1911 store. A
  historical house that no longer trades - allowed by the brief's rule.
- **Royal Welsh Warehouse**: the name of Pryce-Jones's shop (1859) and of his 1879 building, which still stands. The
  Pryce-Jones company was taken over by Lewis's in the 1930s; mail order in the building ended in 2011. The name is a
  building's, not a living firm's.
- **Ladies' Mile**: a historic district of New York (designated 1989), not a firm.
- **Minitel**: the French state videotex service of the PTT (officially Teletel), closed 30 June 2012. It is a
  defunct service of a state administration, not a living company; France Telecom's successor still exists, but the
  service and its name are history. If the coordinator reads the rule more strictly, rename it "Teletel" or "French
  Videotex Network" in the table (one line).
- **Trajan's Market**: an ancient monument.
- **Bargain Basement**: a generic name; the pedia tells Filene's Automatic Bargain Basement (Boston 1909; the chain
  closed in 2011, the name was later bought for an online shop) as history, not as the item's name.
- Texts mention living firms only as history (Au Bon Marche, Lord and Taylor, Sears, Roebuck, Consumers Union); no
  living private person is named anywhere (the MIT course and the RepRap project are named without their living
  founders; President Kennedy and the dead are named).

### Space buildings and the round-9 caps (ROUND9_GUIDE 5, by hand; verify_rb checks them)

Both on Personal Fabrication (Nanotech, provisional), map categories exactly CISLUNAR + SOLAR_SYSTEM, hurry 10000,
conquest 66, ratings 1/1/1/1, cost = rule_REG, no gate (any orbital city).

| building | flat commerce (cap 40) | production (cap 10) | happiness + health (cap 4) | percent modifiers (cap one, 3) | food / per-citizen / trade routes |
|---|---|---|---|---|---|
| Habitat Print Shop | 8 gold + 4 culture = 12 | 0 | 3 + 0 = 3 | none | none |
| Feedstock Reclamation Plant | 4 gold | 6 | 0 + 1 = 1 | none | none |

### Units (DECISIONS_R11 7.5; role scan in verify_rb)

The units plan holds no market police and no merchant convoy (searched `UNITS_PLAN_R11.tsv` for merchant, caravan,
trade, market, fair, police, watch, inspector). UB15 Vigiles (Fire Brigades) sits in the same law gap (Patrols x38 ->
Guard x55); Market Inspectors are a parallel branch, not part of that chain (no merge edge into them).

DECISIONS_R11 10 (general rule): every unit must be trainable for at least 8 new-grid columns before its targets;
verify_rb checks it.

- **Market Inspectors** (Market Wardens, x_new 46) -> Guard (Warrants and Decrees, x_new 55): open 9 columns (the
  edge of the rule: if the final plan moves Market Wardens to x48 or later, drop the unit or point it at the Marshal). Edits
  against UNIT_PATROLS in `UNITS[...]['diff']`. Gate: an Agoranomion (never obsolete) instead of the watch-house chain.
  Role scan: same DefaultUnitAI (PROPERTY_CONTROL), combat (LAW_ENFORCEMENT), property role and map category, no
  UnitAI lost. Gate check by hand (DECISIONS_R11 7.4): the Guard needs a Guardhouse-chain building, the inspectors an
  Agoranomion; in a city with both, the Guard hides the inspectors from x55 on; in a city without a guardhouse they
  stay trainable (a feature: the market police of a trading town).
- **Fair Convoy** (Trade Fairs, x_new 59) -> Supply Freight (Motorized Transportation, x_new 87): open 28 columns.
  Edits against UNIT_SUPPLY_TRAIN in the table. No edge INTO it: the Supply Train keeps its targets (Supply Freight,
  MB's Mule Train), so nothing live is hidden by this batch. Same gates as the Supply Train (Trading Post / Shopping
  District) and as Supply Freight. Role scan: MERCHANT / TRADE / no property / Earth on both sides, no UnitAI lost.
  The AI never trains merchant-type units (PRIMER 4.4) - like the whole live supply line it is a human player's unit.

### Re-homes (`rehome_RB.tsv`; verdicts by hand on the NEW grid, then `tools\rehome_check_r11.py --table`)

`rehome_check_r11.py --table staging\RB\rehome_RB.tsv` (2026-11-28, partial plan): Troyes Trade Fair and Scarborough
Fair SAFE-LATER (nothing stranded, PROVISIONAL until the plan is final); Department Store, Mail Order Catalogue and
RepRap Project "cannot be answered" until the plan holds their technologies; TOGETHER: nothing waits longer, nothing
earlier. Re-run it on the final plan.

1. Troyes Trade Fair (Charters x54) -> Trade Fairs x59: d = +5. 2. Scarborough Fair, same. 3. Department Store
(Consumerism x99) -> Department Stores (between x81 and x99): d = -1 to -17, reject below -15. 4. Mail Order Catalogue
(Telegraph x82) -> Mail Order: accept only if Mail Order lands at x91 or earlier. 5. RepRap Project (HN, 3D Printing
x127) -> Personal Fabrication (x131-140): d = +4 to +13, a World Wonder. Not re-homed: Makerspace (3D Printing, the
RepRap's prerequisite in number - moving it would change a live chain), Mall / Shopping District (Consumerism's own
subject), Supermarket (Cold Chain, round 7's).

## For other batches

- **ID (civics in live categories)**: Economy "Fair Privileges" (Medieval, gold per foreign trade route) and Welfare
  "Consumer Rights" (Atomic, happiness from luxuries) from the scout page; they could name BUILDING_HZ_COURT_OF_PIEPOWDER
  and BUILDING_HZ_PRODUCT_TESTING_LABORATORY in building lines (only once fixed in advance - PRIMER 4.0).
- **EA / EB / EC (stories)**: "The Jungle" (1906) food scandal that Consumer Protection ends; the first home shopper
  of Gateshead (May 1984); the Minitel's last day (30 June 2012); Boucicaut's reading room for husbands; the first
  part a RepRap printed of itself (13 September 2006); the Bristol piepowder proclamation read each year until 1971.
- **JB (projects)**: "Codex Alimentarius" (FAO / WHO food standards, 1963) as a world project for health.
- **JC (great companies)**: a historical mail-order house or a fair company would collide with brands - better a
  descriptive "Catalogue Trading Company" if wanted.
- **Spare technologies** I would weave if room appears: Chain Stores (1859-1879, before Franchises) with a Railway
  Bookstall; Shopping Arcades (Palais-Royal 1784, Burlington Arcade 1819, Galleria Vittorio Emanuele II 1877 - the last
  is a fine Renaissance / Industrial World Wonder no batch holds yet).

## Doubts

- Five of seven columns are provisional (above); Minitel's margin (53.0 / 48.3) is the thinnest.
- The Mail Order quotation is Defoe's line on the booths of Stourbridge Fair ("all trades that can be named in
  London"), taken from the Wikipedia article's quotation of the Tour; it is genuine but its link to mail order is
  thematic (the catalogue brought the town's trades to the country). I could not reach a primary text of a
  mail-order source (Gutenberg, LOC and Wikiquote refused or rate-limited automated fetches). A reviewer may replace it
  with a verified line, e.g. from Rowland Hill's Post Office Reform (1837).
- Trajan's Market: "probably" designed by Apollodorus and "may have served the imperial administration" follow the
  sources' own hedges.
- Wanamaker's "firsts" (price tag, electric light, telephone, pneumatic tubes) are the store's claims as reported; the
  text says "is credited" / "is named as".
- Market Inspectors and the Guardhouse: two law units may be trainable together in a market town between x46 and
  x55 (with Patrols and, from x48, UB's Vigiles): four law units in nine columns. If the reviewer finds that crowded,
  drop the inspectors (the thread then has one unit, as the brief allows).
- The web budget allowed Wikipedia extracts (API), Perseus, Avalon, the UCSB presidency project, the Clinton archive and
  the Feynman transcript; items marked "memory" in the fact check were not checked against a second source.

## Sources

Technologies:
- Market Wardens: Aristotle, Ath. Pol. 51 (Perseus, Rackham tr., read: agoranomoi five + five, controllers of
  measures, corn wardens - the quote); Wikipedia "Agoranomos" (read); Roman aediles' edict on sales of slaves and
  beasts (Digest 21.1 - memory); Wikipedia "Book of the Eparch" (read: traditionally Leo VI, 886-912); Wikipedia
  "Muhtasib" (read: first mentioned in the early Abbasid period, Buckley).
- Trade Fairs: Wikipedia "Champagne fairs" (read: six fairs, four towns, cloth / leather / goods by weight, last days
  for accounts, Italian money-changers, bills of exchange due at the fairs, Genoa, the counts' protection); Wikipedia
  "Piepowder" (read); Geneva, Lyon, Frankfurt, Medina del Campo fairs (memory); quote Blackstone 3.4 (Avalon, read).
- Department Stores: Wikipedia "Le Bon Marche" (read: Boucicaut partner 1852, fixed prices, exchanges and refunds,
  1869 building rue de Sevres, reading room, newspaper advertising); Wikipedia "Wanamaker's" (read: Grand Depot 1876);
  Upper Trading Rows 1893 and the first Japanese department store 1904 (scout page / memory); Veblen 1899 (Wikiquote,
  read).
- Mail Order: Wikipedia "Pryce Pryce-Jones" (read: 1861, post and train, Queen Victoria, Florence Nightingale);
  Wikipedia "Mail order" (read: Ward 1872 single sheet, 540-page book within two decades, Sears 1888 watches, Sears
  catalogue plant 1906); Wikipedia "Parcel post" (read: British parcel post 1 August 1883, US domestic 1913);
  Wikipedia "Rural Free Delivery" (read: general by 1902); quote (review): motto of the first Littlewoods catalogue, May 1932, as quoted in Wikipedia "Mail order" (read 2026-11-28).
- Consumer Protection: Wikipedia "Pure Food and Drug Act" (read: 1906, signed the same day as the Meat Inspection
  Act); Wikipedia "Consumer Reports" / "Consumers' Research" (read: Your Money's Worth 1927, Consumers Union 1936, no
  advertising); Kennedy message of 15 March 1962 (UCSB, read: the four rights, the quote); Unsafe at Any Speed 1965
  (Wikipedia, read) and the 1966 federal safety law (memory); Wikipedia "Fair Credit Reporting Act" (read: 1970,
  disclosure to consumers); UN Guidelines for Consumer Protection 1985 (memory).
- Electronic Commerce: Wikipedia "Michael Aldrich" (read: 1979 system, Gateshead May 1984, Mrs Snowball aged 72);
  Wikipedia "Minitel" (read); Wikipedia "Online shopping" (read: 1994 SSL); Framework for Global Electronic Commerce
  1997 (Clinton White House archive, read: principle 1, the quote).
- Personal Fabrication: Wikipedia "Fab lab" (read: How To Make (Almost) Anything, Vigyan Ashram India 2002 the first
  outside MIT); fab labs from 2001 and the course from 1998 (draft row / memory); Wikipedia "RepRap project" (read:
  2005 Bath, 13 September 2006 first self-copied part); ISS printer 2014 and Refabricator 2019 (draft row / memory);
  Feynman 1959 (zyvex transcript, read: the quote).

Buildings, wonders and units:
- Agoranomion: Wikipedia "Agoranomos" (read: certify goods, weights and scales, money exchange, prices, grain, whip
  for the unfree, fines for citizens, honorary title for benefactors, Athens ten).
- Trajan's Market: Wikipedia "Trajan's Market" (read: Quirinal flank, Apollodorus probably, 100-110, inaugurated
  113, Via Biberatica, concrete vault on piers, oldest shopping mall / administrative offices, Torre delle Milizie,
  Museum of the Imperial Fora 2007).
- Court of Piepowder: Wikipedia "Piepowder" (read: borough or lord, mayor and bailiffs or steward, a day and a half
  in the 12th century, fines / pillory / tumbrel, goods seized, hundreds of courts, decline by the 17th century,
  Bristol abolished by the Courts Act 1971, the rest by the Administration of Justice Act 1977).
- Bargain Basement: Wikipedia "Filene's Basement" (read: Edward A. Filene, 1909, Automatic Bargain Basement, markdown
  schedule 12 days 25 percent / 6 days 50 / 6 days 75 / 30 days charity, ninety percent sold in the first 12 days).
- Wanamaker's Grand Depot: Wikipedia "Wanamaker's" (read: abandoned Pennsylvania Railroad station, Centennial 1876,
  Moorish Revival front, 1877 department store, 129 counters round a circular counter, guarantees, refunds, price tag,
  electric light 1878, telephone 1879, pneumatic tubes 1880, razed for the 1911 store); Wikipedia "Wanamaker Building"
  (read: Daniel Burnham, 12 floors, opened 1911).
- Ladies' Mile: Wikipedia "Ladies' Mile Historic District" (read: 1868 Arnold Constable, cast iron, B. Altman, Lord and
  Taylor, booksellers, piano showrooms, women without male companions, Sixth Avenue El 1878, warehouses and lofts after
  the First World War, designated May 1989, 440 buildings).
- Catalogue Warehouse: Wikipedia "Pryce Pryce-Jones" (read: warehouse with its own post office next to the railway);
  Wikipedia "Mail order" (read: Sears catalogue plant 1906); Wikipedia "Montgomery Ward" (read: 1908 catalog house,
  1.25 million square feet, nearly a quarter mile of the Chicago River); chutes and conveyors (memory).
- Royal Welsh Warehouse: Wikipedia "Pryce Pryce-Jones" (read: apprenticed at 12, took over 1856, shop named 1859 when
  the railway came, 1861, customers, Europe / America / Australia, Euklisia Rug patented 1876 and the Russian army
  contract, 1879 red-brick building still standing, mail order there until 2011, 100,000 customers by 1880, knighted
  1887).
- Product Testing Laboratory: Wikipedia "Consumers' Research" and "Consumer Reports" (read: 1927 book, 1936 split,
  anonymous purchases at retail, no advertising); testing bodies in other countries (memory).
- Fulfilment Centre: general description; warehouse robots in the 2010s (memory, no firm named).
- Minitel: Wikipedia "Minitel" (read: officially TELETEL, first mass-market online service, design from 1978 by the
  PTT, free terminals, Saint-Malo trial July 1980, nationwide 1982, three million terminals by 1988, peak about nine
  million, train tickets / banking / mail-order retail, billing with the telephone account, closed 30 June 2012).
- Habitat Print Shop: ISS 3D printer, first prints November 2014, the wrench whose design was sent up as a file
  (memory, well documented by NASA - second source UNVERIFIED here).
- Feedstock Reclamation Plant: NASA Refabricator on the ISS, plastic recycled into filament and printed, 2019 (draft
  row / memory - second source UNVERIFIED here).
- Market Inspectors: Wikipedia "Muhtasib" and "Hisba" (read: assistants, weights, prices, al-Shayzari d. 1193 Nihayat
  al-rutba, Cairo stand, whipping and parading of cheats).
- Fair Convoy: Wikipedia "Champagne fairs" (read: caravans of pack mules over the Mont Cenis pass, more than a month
  from Genoa, professional freight-handlers under contract, agents in place of the partners, the counts' protection).
- Great people (gp_names_RB.tsv): dates from memory except Pryce-Jones, Aldrich (Wikipedia, read); none is among the
  game's great-person names (registry search: only Marshall Field, Kennedy, Defoe, Kate Warne near the subject).
