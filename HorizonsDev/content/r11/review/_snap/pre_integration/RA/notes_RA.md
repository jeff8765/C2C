# Batch RA - the Alms (round 11 "Grandeur", thread of charity and welfare)

Author `r11-ra`, 2026-11-28. Generator `_work\gen_ra.py` (one table; every XML / tsv / json file is written from it),
checker `_work\verify_ra.py` (derived from `verify_rd.py`), fact check `_work\factcheck_RA.md`. Run from `HZ`:

    python staging\RA\_work\gen_ra.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\RA\_work\verify_ra.py     quotas, prices, values, space caps, texts, sources
    python tools\validate_r11.py staging\RA  ERRORS: 0 (9 warnings: draft-only technologies, unchecked prices)
    python tools\names_r11.py --batch RA     0 clashes

STATUS 2026-11-28 (REVIEWED by r11-rev-t3 on the FINAL plan; `_workeview_RA.md` overrides this file where they differ): no RA technology dropped; capstone trimmed to the rule; Bara Imambara's continent-wide happiness removed; Carnegie quotation verified; single-source facts checked and corrected. Original status ~06:40: complete and PROVISIONAL for four technologies. verify_ra 0 problems, validate_r11 ERRORS 0,
names 0 clashes. The capstone carries `PROMOTION_HZ_TRADITION_ALMS` (batch NA has staged it; the generator found it).

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` (05:23, no `.final` marker) holds three of the seven RA technologies: Almsgiving (CLASSICAL, new
grid 46, cost_col 40, OR Collegia, required by Plague Medicine), Pious Endowments (MEDIEVAL, 57, cost_col 49, OR
Chancery, AND Common Law, required by Jurisprudence), Poor Relief (RENAISSANCE, 75, cost_col 60, OR Psychiatry,
required by Labor Unions). The other four take a PROVISIONAL cost_col (middle of the live era): Mutual Aid and
Philanthropy 67 (Industrial), Welfare State 79 (Atomic), Life-Support Rights 115 (Transhuman). No `spare` row
(Development Aid, Cash Transfers) is placed; `weave\plan_by_thread_r11.tsv` does not exist. When the plan is final:
re-run the generator (prices follow) and `verify_ra.py` (wonder values follow the price). No text names a neighbour
technology, so nothing needs rewriting if the plan moves a cell. If a technology is dropped the generator stops; move
its buildings to the nearest RA technology and delete its TECHS entry.

## What I made

Two of seven technologies carry a whitelist effect: Almsgiving `iHappiness:1`, Mutual Aid `iHealth:1`.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Community Chest | BUILDING_HZ_COMMUNITY_CHEST | REG | Almsgiving | +1 happiness, -1 gold, crime -3 |
| Pillars of Ashoka | BUILDING_HZ_PILLARS_OF_ASHOKA | WW | Almsgiving | +3 culture (doubles), +1 happiness, +1 health in every city of the continent, Great Prophet 2, tourism 2; pop 5, Community Chest |
| Imaret | BUILDING_HZ_IMARET | REG | Pious Endowments | +1 health, +1 happiness, +1 culture, -1 gold, crime -3 |
| Fuggerei | BUILDING_HZ_FUGGEREI | WW | Pious Endowments | +3 culture (doubles), +3 happiness, +1 health, crime -10, Great Merchant 2, tourism 2; pop 6, river, Community Chest / Imaret / Almshouse |
| Monte di Pieta | BUILDING_HZ_MONTE_DI_PIETA | REG | Poor Relief | +1 happiness, +1 gold, crime -5 |
| Bara Imambara | BUILDING_HZ_BARA_IMAMBARA | WW | Poor Relief | +4 culture (doubles), +2 happiness, +1 happiness in every city of the continent, Great Engineer 2, tourism 3; pop 7, river, a charity building |
| Friendly Society Hall | BUILDING_HZ_FRIENDLY_SOCIETY_HALL | REG | Mutual Aid | +1 health, +1 happiness, crime -5 |
| Settlement House | BUILDING_HZ_SETTLEMENT_HOUSE | REG | Philanthropy | +1 happiness, education +8, crime -6 |
| Hull House | BUILDING_HZ_HULL_HOUSE | WW | Philanthropy | +4 culture (doubles), +3 happiness, education +20, crime -20, Great Statesman 2, tourism 2; pop 9, Settlement House |
| Social Security Office | BUILDING_HZ_SOCIAL_SECURITY_OFFICE | REG | Welfare State | +2 happiness, +1 health, -2 gold, crime -10 |
| Beveridge Committee | BUILDING_HZ_CAPSTONE_ALMS | NW capstone | Welfare State | every Community Chest +1 happiness (player-wide), every Friendly Society Hall +1 gold +1 research, every Settlement House +1 research +1 culture; +4 culture, crime -10, Great Statesman 2, tradition ALMS; needs 3 Community Chests, 2 Friendly Society Halls, 2 Settlement Houses |
| Common Provision Office | BUILDING_HZ_COMMON_PROVISION_OFFICE | REG orbital | Life-Support Rights | +2 health, +2 happiness, -5 gold, crime -10 |
| Life-Support Audit Office | BUILDING_HZ_LIFE_SUPPORT_AUDIT_OFFICE | REG orbital | Life-Support Rights | +3 happiness, +4 research, crime -20 |

Counts: ordinary 8 (= T + 1; 6 Earth, 2 orbital on the latest technology), World Wonders 4 (= round(7 / 2), one per
technology on the first five), National Wonder 1 (the capstone), units 0. By era: Classical 2, Medieval 2,
Renaissance 2, Industrial 3, Atomic 2, Transhuman 2.

Design: the scout page asks for health, happiness and stability. Every building gives happiness, most a little health,
and "stability" is CRIME reduction (the live Philanthropic Organization and Workhouse use crime -5 too); charity costs
gold where the giver pays (Community Chest, Imaret, Social Security Office, Common Provision Office - the live
Almshouse is -1 gold), and earns a little where it was a bank (Monte di Pieta). Nothing obsoletes (no XR folding), no
food, no population, no growth percent. Capstone: on Welfare State, the thread's sixth of seven technologies (PRIMER
4.2 "a mid/late tech"; guide 4.1 says "a mid technology" - Welfare State is the climax of the Earth thread and the
Beveridge Committee the body that crowned it; the coordinator may prefer Mutual Aid, in which case the display name
must change). Values (verify_ra, `wonder_rebalance.value()`): Ashoka 14.6 / need 13.4, Fuggerei 16.1 / 15.3, Bara
Imambara 29.5 / 14.2, Hull House 31.1 / 26.0 (provisional column), capstone 62.0 / 50.9 (trimmed from 88 after the RP ruling of DECISIONS 10; 1.5 x Atomic median x
investment 6,480 = own 2,560 + 3 x 280 + 2 x 770 + 2 x 770, provisional). Bara Imambara is about the era's upper
quartile because of its continent-wide happiness (the relief work fed a whole province); a reviewer may trim
`iAreaHappiness` if that is too much - it would still pass at 4 culture + 2 happiness.

Precedents for the strong lines: `iAreaHealth` / `iAreaHappiness` on a World Wonder (Mammisi of Dendera, RD, and many
core wonders); `BuildingHappinessChanges` on a capstone (RD's International Union for Child Relief).

### Space buildings and the round-9 caps (ROUND9_GUIDE 5, by hand; verify_ra and R11-SPACE check them)

Both on Life-Support Rights (Transhuman), map categories exactly CISLUNAR + SOLAR_SYSTEM, hurry 10000, conquest 66,
ratings 1/1/1/1, cost = rule_REG. Caps for Transhuman: flat commerce 60, production 15, happiness + health 5, one
percent modifier of at most 3.

| building | flat commerce | production | happiness + health | percent modifiers | food / per-citizen |
|---|---|---|---|---|---|
| Common Provision Office | -5 gold | 0 | 2 + 2 = 4 | none | none |
| Life-Support Audit Office | 4 research | 0 | 3 + 0 = 3 | none | none |

Crime -10 / -20 are property sources "as live buildings of the era (10-35)". The subject is deliberately NOT the
air reserves themselves (YP's District Air Reserves) nor a general ombudsman (FutureBuildings' Colony Ombudsman Office):
these are the rights side - provision paid from a common account, and independent metering.

## Units

None. An honest unit of the thread would be a relief worker or almoner, but the game has no charity mechanic for a
unit: healers fight disease (the Remedy's and the Cradle's), law enforcement fights crime, and an "Almoner" that
spreads happiness like a missionary does not exist in the engine. The Bell (round 8) holds disaster relief, the units
plan holds the medics. The task brief accepts none.

## Re-homes (`rehome_RA.tsv`; judged with `tools\rehome_check_r11.py` - all three technologies are placed)

1. `BUILDING_ALMSHOUSE` (Civil Service) -> Almsgiving: SAFE-EARLIER (cost column 42 -> 40.5; new grid 48 -> 46).
2. `BUILDING_FOUNDATION` (Usury) -> Pious Endowments: SAFE-LATER (45 -> 49.5; new grid 51 -> 57, d = +6).
3. `BUILDING_WORKHOUSE` (Social Contract) -> Poor Relief: SAFE-LATER (55 -> 60.5; new grid 67 -> 75, d = +8).
None is an XR target (`content\balance\replace\targets.tsv`). All PROVISIONAL until the `.final` marker.
Not proposed: Philanthropic Organization (Humanism 62 -> Philanthropy, d about +20), Welfare Office (Labor Unions 84 ->
Welfare State, d about +17), Credit Union (Applied Economics, banking), the civics Charity / Philanthropic / Poor Laws /
Friendly Societies (civics are never re-homed).

## For other batches

- **JB (projects)**: "Marshall Plan" (1948) and "Universal Declaration of Human Rights" (1948) as world projects;
  NOT "Beveridge Report" - the capstone (Beveridge Committee) tells that story.
- **JC (corporations)**: a members-owned "Cooperative Wholesale" great company is XA's ground (Rochdale, Cooperative
  Store) - check XA first.
- **EA / EB / EC (stories)**: the nobles who worked by night at the Bara Imambara; the Fuggerei's rent of one guilder;
  Ida May Fuller's first monthly Social Security cheque (January 1940); a Carnegie library offered to a city; the
  imaret's soup (a free meal for a city in famine - cap any food effect); Endow the Realm (a waqf in N cities).
- **ID (civics in live categories)**: a Welfare civic "Habitat Guarantee" (scout) could strengthen
  BUILDING_HZ_COMMON_PROVISION_OFFICE; Zakat / Tithe-like civics could name BUILDING_HZ_COMMUNITY_CHEST.
- **Spare technologies**: Development Aid (Marshall Plan, Point Four, Colombo Plan) and Cash Transfers (Progresa,
  Bolsa Familia) - if the architect places one, it needs texts and one building here (a "Development Agency" /
  "Benefit Payment Centre").

## Doubts

- Four of seven columns are provisional (above). Hull House and the capstone are valued at provisional prices.
- The Carnegie quotation ("The man who dies thus rich dies disgraced.") is famous and I believe exact, but the page
  read did not contain it: marked VERIFY in `techs_RA.tsv`. Fallback: an epigraph from the essay's title.
- The Bara Imambara day-and-night story is a tradition; the text says "Tradition says". Its start year differs
  between sources (1780 in the infobox, 1784 in the text): the pedia says "the famine years of the 1780s ... finished
  in 1784".
- The Beveridge Report's publication day differs between sources (November 1942; 1 or 2 December): texts say "late
  in 1942" / "at the end of 1942".
- Imaret: Wikipedia names the Mihrisah Sultan imaret (Eyup) the only Ottoman imaret still doing its original work, so
  the text does not claim that the Jerusalem kitchen still runs (only that it worked under British rule).
- Facts marked "memory" in the fact check were seen in one source only (the scout page or my own knowledge); a
  reviewer may want a second source for them.
- While reading the model batch I ran `staging\RD\_work\gen_rd.py` once (05:54 file times in RD); it rewrote RD's
  generated files from RD's own table. The file sizes are byte-for-byte the same as before the run, so nothing changed
  in substance, but RD's files carry the new time stamps.

## Sources

Technologies:
- Almsgiving: Leviticus 19:9-10 (corners and gleanings); Mishnah tamchui / kuppah (scout page and draft row, Mishnah
  Peah 8:7 - memory); Ashoka Rock Edict 2 and Pillar Edict 7 (Wikipedia "Edicts of Ashoka", Hultzsch translation,
  read 2026-11-28); dana (Wikipedia "Dana (Buddhism)" via scout; memory); Justin Martyr, First Apology 67 (memory);
  Basil's Basileias (Wikipedia "Basil of Caesarea", read: bishop in 370, poorhouse, hospice and hospital); zakat
  (Wikipedia "Zakat", read: one of the Five Pillars, Quran 9:60). Quote: Deuteronomy 15:11, King James Version.
- Pious Endowments: Wikipedia "Waqf" (read: meaning "confinement and prohibition", first waqf a grove of 600 date
  palms, oldest dated deed 876, resemblance to the English trust "speculated", Gaudiosi 1988, Hudson 2003; the hadith
  of Umar's land at Khaybar, quoted); Fan Zhongyan's charitable estate 1050 (draft row / scout; Wikipedia "Fan
  Zhongyan" confirms the estate, not the year); Merton College statutes 1264 (draft row; memory). Quote: Sahih
  al-Bukhari, as quoted by Wikipedia "Waqf".
- Poor Relief: Wikipedia "Mount of piety" (read: Perugia 1462, Franciscans Barnabas of Terni, Bernardine of Feltre,
  Michele Carcano); Leisnig common chest 1523 and Ypres 1525 (draft row / scout; memory); Wikipedia "Juan Luis Vives"
  (read: De subventione pauperum, Bruges, 1525 or 1526 - no year in the text); Wikipedia "Poor Relief Act 1601" (read:
  poor rate collected by overseers, royal assent 19 December 1601). Quote: Boswell's Life of Johnson, 1770 (Wikiquote
  "Samuel Johnson", read).
- Mutual Aid: friendly societies and Rose's Act 1793 (draft row / scout; memory - the Wikipedia page read did not give
  the act); first building society Birmingham 1775, Rochdale 1844 (scout); Wikipedia "Franz Hermann Schulze-Delitzsch"
  (read: first Vorschussverein at Delitzsch 1850); Raiffeisen 1864 (scout; Wikipedia "Friedrich Wilhelm Raiffeisen"
  read: mayor of Heddesdorf 1852-1865, no year for the society); Kropotkin, Mutual Aid 1902 (Wikipedia, read). Quote:
  the book's title.
- Philanthropy: Wikipedia "George Peabody" (read: Peabody Donation Fund, April 1862); Wikipedia "The Gospel of Wealth"
  (read: "Wealth", North American Review, June 1889); about 2,500 Carnegie library buildings (draft row: 2,509;
  memory); Nobel prizes 1901, Rockefeller Foundation 1913, hookworm and yellow fever, Mexican Agricultural Program 1943
  (draft row / scout; memory). Quote: Carnegie, "Wealth" - VERIFY.
- Welfare State: German social insurance of the 1880s (memory); Wikipedia "Folkhemmet" (read: Hansson, 18 January
  1928); Wikipedia "Social Security Act" (read: signed 14 August 1935); New Zealand Social Security Act 1938 (draft
  row); Wikipedia "Beveridge Report" and Wikiquote "William Beveridge" (read: Cmd. 6404, five giants, para 8 wording);
  Wikipedia "National Health Service (England)" (read: 5 July 1948); UDHR articles 22 and 25 (draft row; memory).
  Quote: Beveridge Report part 1 para 8.
- Life-Support Rights: Wikipedia "Charles S. Cockell" (read: Extraterrestrial Liberty 2013 and the edited volumes
  2015-2023); his 2008 essay (draft row: "An Essay on Extraterrestrial Liberty", JBIS 2008); NASA SP-413 (1977)
  per-person budgets (draft row; RD's notes read the text). Quote: UDHR article 3.

Buildings and wonders:
- Community Chest: kuppah collected by two and given out by three (Mishnah Peah 8:7 - memory); Justin Martyr, First
  Apology 67 (memory); zakat recipients (Wikipedia "Zakat", read); chests with several locks, as Leisnig's (memory).
- Pillars of Ashoka: Wikipedia "Pillars of Ashoka" (read: twenty survive, 12-15 m, up to 50 tons, Mauryan polish,
  Sarnath capital the State Emblem of India 1950) and "Edicts of Ashoka" (read: Rock Edict 2 two kinds of medical
  treatment, herbs and roots, trees and wells; Pillar Edict 7 banyans, mango groves, wells, drinking places; Rock
  Edict 11 the gift of the dhamma). Rest houses left out: not in the translation read.
- Imaret: Wikipedia "Imaret" (read: public soup kitchens of the Ottoman Empire, 14th-19th c., part of a kulliye, waqf
  funding, the Mihrisah imaret the only one still at work) and "Haseki Sultan Imaret" (read: 1552, Hurrem Sultan, at
  least 500 people twice a day, still working under British rule).
- Fuggerei: Wikipedia "Fuggerei" (read: founded 1516, built 1514-1523 under Thomas Krebs, 52 houses by 1523, church
  1582, 67 houses / 147 apartments, one Rhenish guilder = 0.88 euro, three daily prayers, Franz Mozart 1681-1694,
  bomb damage and rebuilding, trust of 1520, oldest public housing complex still in use).
- Monte di Pieta: Wikipedia "Mount of piety" (read: Perugia 1462, Franciscans, pledges, about two thirds of value, one
  year, interest to cover costs); Fifth Lateran Council 1515 (memory - not on the page read); spread to Spain, France,
  the Low Countries, the Americas, later savings banks (memory).
- Bara Imambara: Wikipedia "Bara Imambara" (read: Asaf-ud-Daula, groundbreaking 1780, completed 1784, famine-time
  employment, the day / night tradition, Kifayatullah of Delhi buried in the hall, central hall 50 x 16 m, over 15 m
  high, no beams, Bhul Bhulaiya with 489 doorways); river Gomti at Lucknow (memory; used only for the river gate and
  the splash).
- Friendly Society Hall: Wikipedia "Friendly society" (read: sick allowance, doctor, funeral); public-house meetings,
  annual walk and feast, affiliated orders' halls (memory); Act of 1793 (scout; memory).
- Settlement House: Wikipedia "Settlement movement" (read: Toynbee Hall, Whitechapel, 1884; volunteers living in poor
  districts); Samuel and Henrietta Barnett, Arnold Toynbee, Beveridge a resident (memory); American settlements and
  social work (memory).
- Hull House: Wikipedia "Hull House" (read: Addams and Starr, 18 September 1889, 800 S. Halsted, mansion of 1856, 13
  buildings by 1911, kindergarten, day care, baths, gymnasium, first public playground, classes, concerts, museum, most
  buildings demolished in the 1960s for the University of Illinois Chicago); Nobel Peace Prize 1931, Kelley, Lathrop,
  Hamilton (memory; RG's notes cite Hamilton at Hull House).
- Social Security Office: Social Security Board field offices from 1936, first monthly benefits January 1940
  (memory); Britain's national insurance 1948 (memory).
- Beveridge Committee: Wikipedia "Beveridge Report" (read: Social Insurance and Allied Services, Cmd. 6404, published
  November / 2 December 1942, five giants); committee appointed June 1941, a committee of officials, queues to buy it,
  copies for the forces (memory).
- Common Provision Office: universal basic services (scout page: UCL 2017), SP-413 per-person budgets (draft row);
  extrapolation, stated in the text.
- Life-Support Audit Office: Cockell (as above); extrapolation of utility regulators and ombudsmen, stated in the
  text.
- Great people (`gp_names_RA.tsv`): Basil (Wikipedia, read), Zubaidah, Fan Zhongyan, Hurrem Sultan (Haseki page, read),
  Vives (read), Louise de Marillac, Peabody (read), Octavia Hill, Raiffeisen (read), Jane Addams (Hull House page,
  read), Beveridge, Per Albin Hansson (Folkhemmet page, read); life dates from memory. None is among the game's
  great-person names or another batch's (registry and staged gp_names searched 2026-11-28; Jakob Fugger is PJ's).
