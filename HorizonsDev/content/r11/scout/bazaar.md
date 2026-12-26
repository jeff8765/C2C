# Domain `bazaar` - the Bazaar (shops and consumption)

Scout: `r11-scout-work`, 2026-11-28. Rows: `scout\candidates_r11-scout-work.tsv` (domain `bazaar`, 10 rows). Method,
grid and cut-off as in `guild.md`. Kept apart from the Purse (money, banking, trade finance): no coin or credit here.

## What exists (enabled; column)

| tech | era | col | what it holds (shop content) |
|---|---|---|---|
| Barter / Negotiation / Trade / Standardization | Preh.-Ancient | 11-25 | Bazaar, Grocer, Market Scales |
| Currency / Diplomacy / Spice Trade | Classical | 35-38 | Auction House, Emporium, Coffee Shop |
| Guilds / Merchant Inns (r7) / Charters | Medieval | 49-52 | Farmer's Market, Funduq; **Troyes Trade Fair, Scarborough Fair** |
| Advertising (r7) | Industrial | 73 | Advertising Agency, Display Windows, Trade Mark Registry |
| Cold Chain (r7) / Consumerism | Atomic | 86-88 | **Supermarket**, Rungis Market; **Department Store, Mall, Shopping District** |
| Franchises / Conglomerates | Atomic | 90-93 | franchise eateries |
| Online Community / Direct Merchandising | Information | 110-115 | Freelance Marketplace; Crowdfunding Platform (pedia: disintermediation) |
| Megacorporations ... Planetary Trade | Nano-Trans. | 126-138 | Ring Bazaar, Orbital Chartered Exchange |

**Searched**: market, bazaar, shop, store, retail, merchand, consumer, fair, mall, arcade, department, supermarket,
grocer, mail, catalog, chain, franchis, commerce, online, fabricat, auction, price; texts for Grand Bazaar, Bon
Marche, Galleria, Champagne, Les Halles (exists), RepRap (exists, 3D Printing), Minitel, Codex Alimentarius, barcode.

## Candidates in historical order

1. **Market Wardens** (Classical, B) - agoranomoi, aediles, the Book of the Eparch, the muhtasib. from Currency
   (+Code of Laws); to Guilds (which in Constantinople and Islamic cities were organised under them).
2. **Trade Fairs** (Medieval, A) - Champagne, Frankfurt 1240, Leipzig. from Feudalism (+Currency); to Bills of
   Exchange (fair payment sessions), Charters. The two fair buildings move here.
3. **Shopping Arcades** (Renaissance, C) - Palais-Royal 1784, Burlington 1819, Milan 1877. from Coffeehouses (+Lead
   Glass); to Gas Lighting. Weak `to`.
4. **Department Stores** (Industrial, A) - Bon Marche 1852, Wanamaker 1876, Upper Trading Rows 1893. from
   Advertising (+Railroad); to Consumerism.
5. **Mail Order** (Industrial, A) - Pryce-Jones 1861, Ward 1872, Parcel Post 1913. from Railroad (+Lithography); to
   Consumerism, Direct Merchandising.
6. **Chain Stores** (Industrial, B) - tea-and-grocery chains 1859, five-and-tens 1879. from Telegraph (+Railroad);
   to Franchises.
7. **Consumer Protection** (Atomic, A) - 1906 food law, 1962 consumer rights, Nader 1965, FCRA 1970. from
   Consumerism (+Mass Media); to Digital Rights, Direct Merchandising.
8. **Electronic Commerce** (Information, B) - teleshopping 1979, Minitel 1982, encrypted web sales 1994. from
   Communication Networks (+Public-Key Cryptography); to Direct Merchandising, Megacorporations.
9. **Market Design** (Information, B) - Vickrey, Gale-Shapley, spectrum auctions 1994, SO2 trading 1995, kidney
   exchange. from Applied Economics (+Computer Networks); to Environmental Economics, Cybersocial Integration.
10. **Personal Fabrication** (Nanotech, B) - Fab Labs 2001, RepRap 2005, printers on the ISS 2014/2019. from Rapid
    Prototyping (+3D Printing); to Lunar Manufacturing, Planetary Economics.

## The thread I would pick (8)

Market Wardens - Trade Fairs - Department Stores - Mail Order - Consumer Protection - Electronic Commerce - Market
Design - Personal Fabrication (Chain Stores as the 9th). Five eras. Why: the tree has shop *buildings* in plenty but
the *steps* of retail are bunched into Trade, Consumerism and Direct Merchandising; the regulated market, the fair,
the big store, selling at a distance, the buyer's rights, the network shop, the engineered market and making-on-site
are each a real turn with an honest `to`. Troyes Trade Fair, Scarborough Fair, Department Store and RepRap Project
can move onto the new techs (all on techs after column 24).

**In space:** Personal Fabrication is the payoff - a 300-citizen orbital city prints its luxuries and spare parts
(Habitat Print Shop: happiness and a share of luxury resources without trade routes). Market Design gives the
Habitat Allocation Exchange (rations volume, power and water: less unhealthiness and crowding per citizen).

## Besides buildings

* **Civics**: Economy "Fair Privileges" (Medieval: gold per foreign trade route), Welfare "Consumer Rights" (Atomic:
  happiness from luxuries, small gold cost); HZ_JUSTICE "Market Law" (less Crime (Black Markets)).
* **Units**: Fair Convoy (sets up a temporary fair: one-time gold and culture in a foreign city, the round-8
  outcome-mission pattern); Market Inspector (police-like, fights black markets).
* **Events / project**: "The Jungle" (1906) food-scandal chain that Consumer Protection ends; world race "First
  Catalogue in Every Home"; team project "Codex Alimentarius" (health in all cities).

## Doubts

* **Cross-scout duplicates**: `TECH_HZ_TRADE_FAIRS` is also in `candidates_r11-scout-life.tsv` (domain `feast`, same
  `from`, to Bills of Exchange and Banking); Market Wardens is the subject of `TECH_HZ_MARKET_INSPECTION`
  (scout-matter, domain `ledger`, also to Guilds). Keep one of each.
* **Electronic Commerce vs Direct Merchandising** are close (shop going online vs removal of middlemen); if judged
  the same, drop mine and keep Mail Order -> Direct Merchandising.
* Supermarkets are NOT proposed: the Supermarket building sits at Cold Chain (r7), whose pedia covers it.
  **Department Stores** has one `to`; Shopping Arcades -> Gas Lighting is weak (C) - a Kiln Plate Glass source fits.
