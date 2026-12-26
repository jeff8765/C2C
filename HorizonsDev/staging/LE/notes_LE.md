# Batch LE - "the Ledger" (round 11 thread: economics as a science) - notes

Author `r11-le`, 2026-11-28. Generator `_work\gen_le.py` (ONE table; never hand-edit the XML), checker
`_work\verify_le.py`, fact check `_work\factcheck_LE.md`. Scout page `content\r11\scout\ledger.md`.

REVIEW 2026-11-28 (r11-rev-t6, on the FINAL plan): `_workeview_LE.md` supersedes this file where they differ.
In short: all 7 technologies placed (Mechanism Design now ATOMIC, new 119; no text names its era); the Game Theory
Research Center re-home WITHDRAWN (18 columns later); the capstone trimmed to the rule (27.6 against 26.5) with
`bForceNoPrereqScaling`; Salamanca and the Down Survey lost their player-wide lines (1.89 / 2.24 -> about 1.2 / 1.3 x);
Fine Hall +2 research (it fell under the Atomic median) and its pedia rewritten on verified facts (Hex invented by Hein
in 1942, rediscovered by Nash); the Azpilcueta, Petty and von Neumann-Morgenstern quotations replaced (verified
Spanish original in literal translation; a verified Petty dedication of 1687; the 1944 book title).

## 1. The list (written first)

T = 7 `must` technologies. The spare Agent-Based Economics is not placed: nothing written for it. cost_col: plan
where it has the row, else PROVISIONAL (era median of live techs; the generator prints which).

| # | technology (era) | cost_col | items |
|---|---|---|---|
| 1 | TECH_HZ_PRICE_THEORY Price Theory (Medieval in the plan, x 60) | 49 (plan) | REG Price Current Office; WW School of Salamanca |
| 2 | TECH_HZ_POLITICAL_ARITHMETIC Political Arithmetic (Renaissance, x 69) | 56 (plan) | REG Statistical Table Office; WW Down Survey |
| 3 | TECH_HZ_MARGINALISM Marginalism (Industrial) | 67 prov. | REG Faculty of Economics |
| 4 | TECH_HZ_NATIONAL_ACCOUNTS National Accounts (Atomic) | 79 prov. | REG National Accounts Bureau; WW Phillips Machine; capstone NW Cowles Commission (BUILDING_HZ_CAPSTONE_LEDGER) |
| 5 | TECH_HZ_GAME_THEORY Game Theory (Atomic) | 79 prov. | REG Experimental Games Laboratory; WW Fine Hall; re-home Game Theory Research Center |
| 6 | TECH_HZ_MECHANISM_DESIGN Mechanism Design (Information) | 92 prov. | REG Spectrum Auction Office; REG Kidney Exchange Clearinghouse |
| 7 | TECH_HZ_NATURAL_CAPITAL_ACCOUNTS Natural Capital Accounts (Transhuman) | 115 prov. | space REG Habitat Ledger Office; space REG Natural Capital Registry |

Counts: 9 ordinary (2 space), 4 World Wonders, 1 National Wonder (capstone), 0 units, 1 re-home proposal, 12
great-people names, 2 hints. One-line effects: `python gen_le.py` prints one summary line per item.

## 2. Decisions

- **Plan state.** At the last generation (2026-11-28) `TECH_PLAN_R11.tsv` held two LE rows: Price Theory (MEDIEVAL,
  x 60, cost_col 49; the architect moved it from the Renaissance - texts were written to fit: Oresme c. 1360 and the
  scholastic just price lead) and Political Arithmetic (x 69, cost_col 56). The other five are PROVISIONAL (era
  medians Industrial 67, Atomic 79, Information 92, Transhuman 115). `gen_le.py` reads the plan at every run: re-run
  it once the plan is complete. No `weave\plan_by_thread_r11.tsv` existed. No LE technology dropped, no spare placed.
- **Tradition.** `PROMOTION_HZ_TRADITION_LEDGER` is staged by NA (-10 percent upkeep for ships and aircraft), so the
  capstone's `FreePromoTypes` block is written (the generator checks at every run).
- **Distinct from the Purse / Tally / Seal / Bazaar.** Search done (registry + staged generators): money, banking,
  bourses, mints are the Purse's (TP) and the core's; mathematics and Graunt's life table the Tally's (TN, which also
  holds John Graunt as a great-person name); Parish Registers / Bills of Mortality the Tomb's (RT); census the Seal's
  (CD) and the core National Census; shops and market inspectors the Bazaar's (RB: Agoranomion, Market Inspectors).
  The Ledger takes the institutions where economies were MEASURED and thought about: a price-list office, a table
  office (Sweden's Tabellverk), a university faculty, a national accounts bureau, an experimental economics
  laboratory, an auction office, a matching clearinghouse, and the habitat's balance sheet. No living organisation is
  an item name (RAND, LSE, FCC appear only in texts; the capstone is the Cowles COMMISSION, the historical body that
  became the Cowles Foundation in 1955).
- **Wonders.** School of Salamanca (Medieval tech; the school is 16th century - the tech's era moved, the subject is
  the true home of the quantity theory), Down Survey (the first national land survey, by the founder of political
  arithmetic; described soberly as a survey for the confiscation of land), Phillips Machine (MONIAC; about a dozen were
  built - the wonder is the first, shown at the LSE in 1949), Fine Hall (the home of von Neumann's and Nash's game
  theory). Marginalism and Mechanism Design have no wonder: the Marshall Library and the residency match were weaker
  subjects, and round(7/2) = 4 is the quota. "Game Theory Research Center" is a LIVE core building (Decryption
  Machines), so it is proposed as a re-home instead of a new building of that kind.
- **Units: none.** Economics as a science produced no soldier, vehicle or ship; the scout's Market Inspector belongs
  to the dropped Market Inspection technology (decision 4: the Bazaar keeps market wardens, and RB has a "Market
  Inspectors" building) and an "Economist" would be a great-person flavour, which threads do not make. The brief
  allows 0 or 1; an invented unit would be filler.
- **Effects.** All local except the capstone's `GlobalBuildingExtraCommerces` on the thread's own buildings (<= 2 per
  copy) and the World Wonders' bonus lines on one thread building each. No empire-wide percent. Percent lines are
  local: Salamanca +10 gold, Phillips +10 gold / +10 research in their city (Principia and Maragheh in RZ have the same
  kind), Fine Hall +15 research (Mathematics Department / Research Institute class). Maintenance -5 on the table
  office and the accounts bureau (live precedent: Tax Office -10, Habitat Census Bureau -5); Down Survey -10.
- **No obsolescence.** No LE Earth building obsoletes, so the XR retirement rule does not apply and the capstone's
  prerequisites are never waived.
- **Tech effects.** None (7 of 7 empty).
- **Re-home (`rehome_LE.tsv`, 1 row).** BUILDING_GAME_THEORY_RESEARCH_CENTER (core, live col 88 / cost col 74,
  needs a Mathematics Department) from Decryption Machines to Game Theory. `rehome_check_r11.py` cannot answer for a
  draft-only tech; proxy run against TECH_APPLIED_ECONOMICS (cost col 75): SAFE-LATER (nothing stranded), d +1.
  Manual verdict: SAFE if Game Theory lands within -15..+9 columns of its present column on the final plan.

## 3. Numbers

House rule at cost_col (`content\r8\cost_levels_r8.tsv` rule_REG / rule_NW / rule_WW). Values by
`tools\wonder_rebalance.py value()` (verify_le.py prints them, provisional prices): School of Salamanca 12.7 per 1,000
hammers (Medieval median 6.71), Down Survey 9.1 (Renaissance 4.07), Phillips Machine 7.7 (Atomic 5.24), Fine Hall
6.9 (Atomic 5.24). Capstone: investment = own iCost + 2 Statistical Table Offices + 2 Faculties of Economics; target
1.5 x 5.24 x investment / 1000 = 40.0; value 53.7 (1.34 x the rule - trimmed from 97.5 after decision 10's note on
capstones; the reviewer may trim to the rule exactly once the plan fixes the prices). Ordinary Earth buildings sit in the live envelope (Money Changer,
Tax Office, Customs Office, Mathematics Department, Computing Office, Credit Union, Game Theory Research Center,
read with showb.py).

## 4. Space buildings and the round-9 caps (ROUND9_GUIDE 5; by hand and by verify_le.py)

| building | categories | cap it sits under | numbers |
|---|---|---|---|
| Habitat Ledger Office | CISLUNAR + SOLAR_SYSTEM | Transhuman ordinary: flat commerce <= 60; maintenance -5 = its one percent line; happiness + health <= 5 | +15 gold +15 research = 30; health 1; maintenance -5 |
| Natural Capital Registry | CISLUNAR + SOLAR_SYSTEM | Transhuman ordinary: flat commerce <= 60; one percent modifier <= 3; happiness + health <= 5 | +10 gold +20 research +5 culture = 35; +3 percent research; happiness 1 + health 2 = 3 |

Both: no food, no per-citizen line, iHurryCostModifier 10000, ratings 1/1/1/1, conquest 66. Gates: the Ledger Office
none (any space city), the Registry needs the Ledger Office. Live peers: Habitat Census Bureau (+15 g +20 esp,
maintenance -5), Orbital Use Fee Office (+25 g, happiness 1, health 1).

## 5. Sources (every historical claim; second-source check in `_work\factcheck_LE.md`)

Technologies
- TECH_HZ_PRICE_THEORY: Oresme, De moneta (c. 1355-1360), coinage belongs to the community, debasement a tax
  (Wikipedia "Nicole Oresme"; Stanford Encyclopedia); Copernicus, Monetae cudendae ratio (1526), bad coin drives out
  good, later named for Gresham by H. D. Macleod (1858) (Wikipedia "Gresham's law"); Azpilcueta, Comentario
  resolutorio de cambios (Salamanca, 1556); Bodin, Response aux paradoxes de Malestroit (1568) (Wikipedia "Jean
  Bodin", "Price revolution"); scholastic just price = common market price (Wikipedia "Just price"). Quote:
  Azpilcueta trans. Grice-Hutchinson 1952, p. 95.
- TECH_HZ_POLITICAL_ARITHMETIC: Petty physician-general of the army in Ireland 1652, Down Survey 1655-56, Political
  Arithmetick written c. 1676, printed 1690 (Wikipedia "William Petty", "Political arithmetic"); Graunt 1662
  (Wikipedia "John Graunt"); Gregory King's table for 1688 (written 1696) (Wikipedia "Gregory King"); Vauban, Projet
  d'une dixme royale (1707) (Wikipedia "Vauban"); Sweden's Tabellverket 1749 (Statistics Sweden). Quote: Petty,
  Preface, Hull ed. 1899.
- TECH_HZ_MARGINALISM: Jevons 1871, Menger 1871, Walras 1874; Marshall 1890 (Wikipedia "Marginalism", "Marginal
  utility", "Leon Walras"); diamond-water paradox (Wikipedia "Paradox of value"). Quote: Jevons, Theory of Political
  Economy 1871, Introduction (Wikiquote).
- TECH_HZ_NATIONAL_ACCOUNTS: Senate resolution 1932, Kuznets report January 1934 (Senate Document 124); Meade and
  Stone, 1941 White Paper with the budget; UN SNA 1953; Nobel prizes Kuznets 1971, Stone 1984 (Wikipedia "Gross
  domestic product", "Simon Kuznets", "Richard Stone", "United Nations System of National Accounts"). Quote: Kuznets
  1934, p. 7 (Wikipedia "Gross domestic product" quotes it).
- TECH_HZ_GAME_THEORY: von Neumann's minimax theorem 1928; Theory of Games and Economic Behavior 1944; Nash 1950;
  Flood and Dresher at RAND 1950, Tucker's name; Nobel 1994 (Wikipedia "Game theory", "Minimax theorem", "Prisoner's
  dilemma", "John Forbes Nash Jr."). Quote: von Neumann and Morgenstern 1944, sec. 1.1.2.
- TECH_HZ_MECHANISM_DESIGN: Hurwicz 1960 / 1972-73, Nobel 2007; Vickrey 1961 ("Counterspeculation, Auctions, and
  Competitive Sealed Tenders", Journal of Finance); Gale and Shapley 1962 ("College Admissions and the Stability of
  Marriage", American Mathematical Monthly); NRMP redesign 1998; kidney exchange 2004; FCC auctions from July 1994;
  Shapley Nobel 2012 (Wikipedia "Mechanism design", "Vickrey auction", "Stable marriage problem", "National Resident
  Matching Program", "Spectrum auction"). Quote: 47 U.S.C. 309(j)(3)(B) (Cornell LII), an honest epigraph from the
  statute.
- TECH_HZ_NATURAL_CAPITAL_ACCOUNTS: UN handbook of integrated environmental and economic accounting 1993; SEEA Central
  Framework adopted 2012, Ecosystem Accounting 2021 (Wikipedia "System of Environmental-Economic Accounting"; UN SEEA
  site); Commission on the Measurement of Economic Performance and Social Progress, report 2009 (Wikipedia
  "Commission on the Measurement..."); the Dasgupta Review for HM Treasury, February 2021 (gov.uk). Quote: Boulding
  1966 (Wikiquote "Kenneth E. Boulding").

Buildings
- BUILDING_HZ_PRICE_CURRENT_OFFICE: Datini of Prato died 1410, his archive of business letters (Wikipedia "Francesco
  di Marco Datini"); Amsterdam printed price currents from the 1580s (J. J. McCusker and C. Gravesteijn, The
  Beginnings of Commercial and Financial Journalism, Amsterdam 1991 - from memory, see the fact check).
- BUILDING_HZ_SCHOOL_OF_SALAMANCA: Vitoria's chair 1526, Soto, Azpilcueta, Mercado (Suma de tratos y contratos 1569),
  Molina; just price, scarcity of money, treasure of the Indies; Escuelas Mayores facade; Grice-Hutchinson's
  rediscovery 1952 (Wikipedia "School of Salamanca", "University of Salamanca").
- BUILDING_HZ_STATISTICAL_TABLE_OFFICE: Tabellverket 1749, parish priests' tables, Wargentin led the work from 1754, his mortality study of 1766
  (Wikipedia "Statistics Sweden", "Pehr Wargentin").
- BUILDING_HZ_DOWN_SURVEY: Petty's contract December 1654, 1655-56, soldiers as chainmen, fires 1711 and 1922, the
  copies taken by a French privateer in 1707 now in the Bibliotheque nationale (Wikipedia "Down Survey"; Trinity
  College Dublin Down Survey project site).
- BUILDING_HZ_FACULTY_OF_ECONOMICS: Walras at Lausanne 1870, Menger at Vienna 1873, Economics Tripos 1903, American
  Economic Association 1885, Economic Journal 1891 (Wikipedia "Leon Walras", "Carl Menger", "Alfred Marshall",
  "American Economic Association", "The Economic Journal").
- BUILDING_HZ_NATIONAL_ACCOUNTS_BUREAU: Commerce Department estimates after 1934; UK Central Statistical Office 1941;
  UN SNA 1953 (Wikipedia "Central Statistical Office (United Kingdom)", "United Nations System of National Accounts").
- BUILDING_HZ_PHILLIPS_MACHINE: Phillips 1949, Newlyn, Croydon garage, MONIAC, about a dozen built, survivors in the
  Science Museum, Cambridge and New Zealand; Phillips curve 1958 (Wikipedia "MONIAC", "William Phillips (economist)").
- BUILDING_HZ_CAPSTONE_LEDGER (Cowles Commission): founded 1932 Colorado Springs by Alfred Cowles III; 1933 study
  "Can Stock Market Forecasters Forecast?" (Econometrica 1933); later motto "Theory and Measurement"; funding of Econometrica;
  Chicago 1939; Marschak, Koopmans; activity analysis, Arrow's Social Choice and Individual Values (1951),
  Arrow-Debreu (1954); Yale 1955 (Wikipedia "Cowles Foundation").
- BUILDING_HZ_EXPERIMENTAL_GAMES_LABORATORY: Flood and Dresher, January 1950, 100 rounds (the players Armen Alchian and
  John Williams); Tucker's prisoner story, 1950; Chamberlin's classroom market 1948 ("An Experimental Imperfect
  Market", Journal of Political Economy 1948) (Wikipedia "Prisoner's dilemma", "Experimental economics").
- BUILDING_HZ_FINE_HALL: opened 1931, Thomas D. Jones, Henry Burchard Fine; IAS housed 1933-1939; Go, chess,
  Kriegspiel at tea; Nash's game "Nash" = Hex (1948); thesis 1950; renamed Jones Hall (Wikipedia "Fine Hall", "Hex
  (board game)", "John Forbes Nash Jr.").
- BUILDING_HZ_SPECTRUM_AUCTION_OFFICE: Coase 1959 ("The Federal Communications Commission", Journal of Law and
  Economics); New Zealand 1990; FCC July 1994 simultaneous multiple-round auction (Wikipedia "Spectrum auction").
- BUILDING_HZ_KIDNEY_EXCHANGE_CLEARINGHOUSE: South Korea 1991, United States 2000, New England Program for Kidney
  Exchange (mid-2000s), Dutch national programme 2004; Gale and Shapley 1962 (Wikipedia "Kidney paired donation").
- BUILDING_HZ_HABITAT_LEDGER_OFFICE: extrapolation; SEEA Central Framework 2012 (as the technology).
- BUILDING_HZ_NATURAL_CAPITAL_REGISTRY: extrapolation; SEEA Ecosystem Accounting 2021, Dasgupta Review 2021 (as the
  technology).

Great-people names (`gp_names_LE.tsv`): life dates from their Wikipedia articles (all dead; none living).

## 6. For other batches

- Civics (IA-IE): "Planned Accounts" (Economy, at National Accounts) and "Market Design" (Economy, at Mechanism
  Design), as the scout proposed; a Welfare-category "Statistical Office" fits Political Arithmetic.
- Projects (JB): "System of National Accounts" (UN, 1953) - an international project, all teams a small gold bonus.
- Stories (EA-EC): "The Price Revolution" (silver of Potosi and the prices of Castile), "The Water Computer" (the
  MONIAC shown at the LSE), "Can Forecasters Forecast?" (Cowles 1933).

## 7. Doubts / for the coordinator

- Price Theory moved to the MEDIEVAL era in the plan; its wonder, the School of Salamanca, is 16th century. Kept (the
  quantity theory was born there); if the coordinator prefers, it can move to Political Arithmetic's column instead.
- Phillips Machine: about a dozen were built; a World Wonder stands for the first (LSE, 1949).
- Five technologies are provisional: prices follow the plan at the next run of `gen_le.py`.
