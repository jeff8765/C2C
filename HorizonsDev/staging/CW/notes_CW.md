# Batch CW - "the Wheel" (land transport), round 8 "Crescendo"

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cw.py`; the batch's own
rules are checked by `_work\verify_cw.py` (it reads the generated files). Re-run after any change:

    python HZ\staging\CW\_work\gen_cw.py
    python HZ\staging\CW\_work\verify_cw.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CW"

State 2026-11-15: verify_cw `0 problems`; validate_r8 `ERRORS: 0 WARNINGS: 0`; `names_r8.py --batch CW` 0 clashes.
Costs are read from `TECH_PLAN_R8.tsv` (cost_col x1 / x2 / x6), so a plan change only needs a re-run.

## Technologies (plan rows unchanged; texts in the GameText file)

| tech | cost col | advisor | flavours | effect |
|---|---|---|---|---|
| Sledges (Pre) | 12 | economy | production 4, growth 2 | `bGoodyTech:1` |
| Turnpike Roads (Ren) | 51 | economy | gold 5, production 2, growth 2 | `iGlobalTradeModifier:5` (the plain meaning: tolled, engineered roads made carriage cheaper) |
| Electric Tramways (Ind; `TECH_HZ_STREETCARS`) | 70 | growth | growth 4, gold 3, production 2 | - |
| Traffic Control (Ato) | 84 | economy | gold 4, production 3, science 2 | - |
| High-Speed Rail (Ato) | 85 | economy | gold 5, growth 3, production 2 | - |
| Electric Vehicles (Inf) | 98 | growth | growth 4, science 3, production 2 | - |
| Pressurized Rovers (Nan) | 109 | science | science 5, production 3, growth 2 | - |

Two effects in seven (cap: a third). Per DECISIONS_R8 6 the pedias do not name the neighbouring technologies of the
tree (arrows may still move); they describe the subjects around them.

## Buildings

All Earth buildings `iHurryCostModifier` 100; the two rover buildings are Moon / Mars buildings (10000, conquest 66).

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Sledge Maker | REG | Sledges | 68 | +1 production, +1 gold, +10 percent production of Stonehenge, Gobekli Tepe, Moai Statues, Ha'amonga 'a Maui, Hill of Tara | Wood or Prime Timber; obsolete with Machinery (as the Travois Maker) |
| Colossus of Djehutihotep | WW | Sledges | 408 | +2 culture (doubles), +10 percent worker speed (player-wide, `CvPlayer.cpp` 7556), Great Engineer 2, tourism 2 | pop 3, Sledge Maker |
| Stagecoach Office | REG | Turnpike Roads | 410 | +2 gold, +10 percent trade route yield | road chain (Roads ... Teleport Booth), Horse or Donkey; never obsolete |
| Horse Omnibus Depot | REG | Turnpike Roads | 410 | +1 happiness, +1 production, +1 gold | road chain, Horse or Donkey; obsolete with Mass Transit (the motor bus) |
| Holyhead Road | WW | Turnpike Roads | 2460 | +1 trade route, +25 percent trade route yield, every Stagecoach Office +1 gold, Great Engineer 2, tourism 2 | pop 6, Stagecoach Office |
| Interurban Railway | REG | Electric Tramways | 870 | +1 trade route, +2 gold | power; Street Cars, Railroad Station or Teleport Booth; never obsolete |
| Richmond Union Passenger Railway | WW | Electric Tramways | 5220 | +3 culture (doubles), +1 happiness in every city with Street Cars (player-wide), Great Engineer 2, tourism 3 | pop 8, power, Street Cars or Interurban Railway |
| Road Research Laboratory | REG | Traffic Control | 1605 | +3 research, +1 health, +10 percent trade route yield, education +3 | Asphalt Roads, Highway, Skyroad Control Tower or Teleport Booth |
| International Road Congress (`BUILDING_HZ_CAPSTONE_WHEEL`) | NW capstone | Traffic Control | 3210 | every Stagecoach Office +1 gold, every Interurban Railway +2 gold, +10 percent worker speed, +3 culture, education +5, Great Engineer 1, `PROMOTION_HZ_TRADITION_WHEEL` (block before MapCategoryTypes) | 2 Stagecoach Offices + 2 Interurban Railways in the empire (scaled by world size; neither obsoletes) |
| High-Speed Rail Station | REG | High-Speed Rail | 1685 | +3 gold, +15 percent trade route yield, air pollution -5 | power; Railroad Station, Maglev Station or Teleport Booth |
| Tokaido Shinkansen | WW | High-Speed Rail | 10110 | +2 trade routes, +25 percent trade route yield, +1 happiness in every city with a High-Speed Rail Station, Great Engineer 2, tourism 4 | pop 12, High-Speed Rail Station |
| Electric Bus Depot | REG | Electric Vehicles | 2985 | +1 health, +1 happiness, air pollution -10 | power; Bus Station or Teleport Booth |
| Pressurized Rover Garage | REG (Moon, Mars) | Pressurized Rovers | 4655 | +1 trade route, +8 production, +8 research | map categories LUNAR + MARTIAN |
| Mars Traverse Depot | REG (Mars) | Pressurized Rovers | 4655 | +12 research, 1 Scientist slot, education +3 | MARTIAN; Pressurized Rover Garage in the city |

Quotas (guide 4.1, T = 7): 9 ordinary (one or more on every technology), 4 World Wonders, 1 National Wonder; two
buildings for space cities (the thread ends in Nanotech). Envelope: ordinary buildings against Travois Maker,
Wheelwright, Carriage Builder, Railroad / Bus / Subway Station, Highway, Personal Rapid Train, Maglev Station; wonders
against Sahul Crossing, Nabta Playa, Via Appia, Golden Spike, Orient Express, Route 66; space buildings against
Docking Traffic Control, Sabatier Propellant Plant, Orbital Lyceum (flat effects only, no per-citizen numbers).

Decisions:
* Capstone: the round's naming rule forbids a living organisation's name, so the World Road Association (PIARC,
  founded 1909) appears as its founding body, the **International Road Congress** (Paris 1908), on Traffic Control
  (fourth of seven). The road thread's crown fits the tradition's effect (wheeled and supply units may use enemy
  roads).
* Road Research Laboratory is the historical (1933-1972) name of a body that is a private company today (TRL).
* No units. The thread's obvious unit, a mail coach / stagecoach, is a Renaissance wheeled transport that sits on
  batch MB's ground (Renaissance caravans and merchants); the round's units belong to the M batches.
* Re-homes and new buildings do not share a subject: Street Cars (re-homed) is the city tram service, my Tramways
  buildings are the interurban line and the Richmond system; Toll House (re-homed) is the tollgate, my Turnpike
  buildings are the coach office and the omnibus; Traffic Signals and Traffic Engineering Agency (re-homed) are
  signals and the discipline, my building is the research laboratory; EV Recharging Station (re-homed) is the car
  charger, my building is the bus depot.
* Overlaps with stories (DECISIONS_R8 5): batch ZE tells three Wheel stories - the water-pourer of Djehutihotep's
  colossus, the Rebecca riots, Sogo and Shima absent from the Shinkansen opening. My texts therefore leave out the
  water-pouring and the wet-sand experiment (tech pedia, Colossus pedia and splash) and the resignations of Sogo
  and Shima (High-Speed Rail and Tokaido Shinkansen pedias). The Colossus itself stays: a wonder is a thing, the
  story is the anecdote.
* Ownership (guide 4.6): no inns (CI), no posts (CD), no bridges (TA: the Menai Bridge is only mentioned).

## Re-home proposals (rehome_CW.tsv) - judged by hand (DECISIONS_R8 1)

`tools\rehome_check.py` reads only the round-7 plan and answers "cannot be answered" for every round-8 technology.
I checked each item's dependants in the live XML (every entry naming the Type, comments blanked), Python
(`Assets\Python`: none of the five is named) and the staged batches, against the cost columns of
`content\r7\cost_columns.tsv` (old) and `TECH_PLAN_R8.tsv` (new).

| type | old (col) | new (col) | verdict |
|---|---|---|---|
| BUILDING_STREET_CARS | Railroad (63) | Electric Tramways (70) | SAFE-LATER: only Public Transportation (Mass Transit, 70) names it, in an OR list it satisfies at 70 anyway. Asked for by the brief. |
| BUILDING_TOLL_HOUSE | Usury (45) | Turnpike Roads (51) | SAFE-LATER: nothing names it; its pedia is the turnpike-trust toll house |
| BUILDING_TRAFFIC_SIGNALS | Incandescent Lighting (68) | Traffic Control (84) | SAFE-LATER: Traffic Cameras (Knowledge Management, 89) needs it in the city - still later. Largest move (16 columns); the coordinator may keep it. |
| BUILDING_TRAFFIC_ENGINEERING_AGENCY | Chaos Theory (87) | Traffic Control (84) | SAFE-EARLIER |
| BUILDING_ELECTRIC_VEHICLE_RECHARGING_STATION | Fuel Cells (87) | Electric Vehicles (98) | SAFE-LATER: nothing names it; replacement Wireless EV Charging (108) and obsolete tech (129) stay later |

Not proposed: Sled Dog Trainer, Travois Maker, Wheelwright, Carriage Builder (dogs, the wheel, machinery - other
subjects), Bus Station / Subway Station / Cable Cars (Mass Transit, Motorized Transportation - their own subjects),
Chuo Shinkansen (maglev, Megacities), Lunar Rover unit (Apollo's open rover, Lunar Exploration), the pack's Rover
Trail (a tourism building of batch AB).

## Quotations (each checked against the text named)

* Sledges - "Lo, the way, upon which it came, was very difficult, beyond anything." Inscription in the tomb of
  Djehutihotep, Deir el-Bersha (about 1900 BC), Breasted, Ancient Records of Egypt I (1906), par. 696 - read in the
  archive.org full text of the Cornell copy (cu31924082479233).
* Turnpike Roads - Adam Smith, Wealth of Nations (1776), book V, ch. I, part III: "A highway, a bridge, a navigable
  canal, for example, may, in most cases, be both made and maintained by a small toll upon the carriages which make
  use of them." Project Gutenberg 3300 (its transcription has the misprint "made add maintained"). Round 7's batch TA
  already uses Smith's "Good roads, canals..." from book I; this is a different passage.
* Electric Tramways - James Joyce, Ulysses (1922), opening of episode 7 "Aeolus": "Before Nelson's pillar trams
  slowed, shunted, changed trolley, started for Blackrock, Kingstown and Dalkey, Clonskea, Rathgar and Terenure..."
  Project Gutenberg 4300 (curly apostrophe made ASCII).
* Traffic Control - Locomotives Act 1865, the red-flag rule: "...shall precede such Locomotive on Foot by not less than
  Sixty Yards, and shall carry a Red Flag constantly displayed..." as reproduced in Wikipedia "Locomotive Acts" (a
  statute; I could not open legislation.gov.uk's original). Considered and dropped: W. P. Eno's "concise, simple and
  just rules" (only a 1909 newspaper's rendering).
* High-Speed Rail - Charles Dickens, Dombey and Son (1848), ch. XX: "Away, with a shriek, and a roar, and a rattle,
  from the town, burrowing among the dwellings of men and making the streets hum, flashing out into the meadows for a
  moment..." Project Gutenberg 821.
* Electric Vehicles - Royal Swedish Academy of Sciences, press release of the Nobel Prize in Chemistry, 9 October
  2019: "Lithium-ion batteries have also enabled the development of long-range electric cars and the storage of
  energy from renewable sources, such as solar and wind power." Read on nobelprize.org (the page's text shows
  "Lithiumion" through a soft hyphen).
* Pressurized Rovers - David Scott, Apollo 15, on stepping onto the Moon at Hadley (July 1971): "As I stand out here in
  the wonders of the unknown at Hadley, I sort of realize there's a fundamental truth to our nature. Man must explore.
  And this is exploration at its greatest." Wikipedia "Apollo 15", quote box citing the Apollo 15 Lunar Surface
  Journal (NASA).

## Sources of the facts (English Wikipedia read as source text on 2026-11-15 unless named; web search was used up)

Djehutihotep (Hare nome, 12th dynasty, 6.8 m, 58 t, 172 haulers, painting destroyed 1890, photo 1889) and Breasted
pars. 696-699 (13 cubits of Hatnub stone, four double rows, the road made by youths, quarrymen and miners, the city
rejoicing); Zhokhov Island (sledge runner, polar bear and reindeer, from 6000 BC); Sled dog (dogs at Zhokhov 9,000
years ago); Sled (Sumer by 3200 BC); Qamutiik (lashed, not nailed; frozen-fish runners; moss and ice; explorers'
nailed sledges); Turnpike trust (1663 Act, 1706 trust, 1,000 trusts / 30,000 miles / 8,000 gates and side-bars in
the 1830s, Holyhead mail 45 -> 27 hours); A5 road (Act of Union, Holyhead Roads Act 1815, Menai Bridge 1826, Cadw
survey 1998-2000: 40 percent survives, 391 km); Mail coach (Palmer, 2 August 1784, fresh horses every 10-15 miles);
Stagecoach (Edinburgh-Leith 1610, 1658, Flying Coach 1754, 10 mph by 1836, Concord 1827, Overland Mail 1858, end by
the early 1840s); John Loudon McAdam (Bristol turnpikes 1816); Pierre-Marie-Jerome Tresaguet; Institution of Civil
Engineers (Telford first president); Horsebus (Pascal 1662, Baudry Paris 28 April 1828, Shillibeer 4 July 1829, LGOC
1855, last Paris 1913 / London 4 August 1914); Horsecar (1832, 415 companies, two-year horses); Gross-Lichterfelde
Tramway (16 May 1881, running rails); Richmond Union Passenger Railway (2 February 1888, 10 then 40 cars, 450 V, 12
miles, ~900 systems by 1895, ended 25 November 1949, IEEE Milestone); Interurban (Newark and Granville 1889, 15,580
miles in 1916, fifth-largest industry, Indianapolis 500 trains a day in 1926, Belgian vicinal 4,811 km in 1945);
Traffic light (Knight 1868 / explosion 2 January 1869, Cleveland August 1914, Potts 1920, Denver 1952, Toronto 1967);
J. P. Knight; William Phelps Eno (1903 code, stop sign, crosswalk, one-way streets); Road surface marking (Hines 1911,
Wayne County); Locomotive Acts; Transport Research Laboratory (RRL 1933, Harmondsworth, DSIR, Glanville, Blackmore's
mini-roundabout 1975, privatised 1996); Smeed's law (1949); John Glen Wardrop (traffic section, 1952); World Road
Association and fr.wikipedia "Association mondiale de la route" (France and Belgium 1907, Paris 1908 with ~2,000 from
28 countries, founded 27 April 1909, winter congresses from 1969, dictionary 1931, ECOSOC 1970, 122 countries);
Tokaido Shinkansen (1 October 1964, Olympics, 515.4 km, 210 km/h design, Hikari 4 h then 3 h 10, World Bank 80
million = ~15 percent, 5.3 billion passengers 1964-2012, Sogo, Shima); Shinkansen (standard gauge, ATC without
trackside signals, no passenger deaths from derailment or collision, 24 s average delay 2016, 10 billion
passengers); High-speed rail (China over two thirds in 2023); TGV (Paris-Lyon 1981, 574.8 km/h on 3 April 2007);
History of the electric vehicle (Trouve April 1881, Jenatzy 1899, 28 percent in 1900, CARB 1990s, Leaf December 2010,
10 million by 2020, 20 million by June 2022) and Electric car use by country (Norway 86.2 percent in 2021); Trolleybus
(Elektromote 29 April 1882); Electric bus (Shenzhen 16,359 buses, all electric from 1 January 2018); Lunokhod 1 (Luna
17, November 1970, 10.54 km, Mare Imbrium); Apollo 15 (27.9 km, MOLAB, Scott's words); Space Exploration Vehicle
(2008-2015, 12 wheels, two crew for 14 days, 125 km, suitports); Lunar Cruiser (JAXA rover, 30-45 day trips, not
before 2032); Crewed Mars rover (Case for Mars long-duration rover, DRA 5.0 rover for two with a radioisotope
generator). Great-people dates from each person's article.

## What I am unsure of

* Verified late: ICE network inaugurated 29 May 1991, scheduled service from 2 June 1991 (Wikipedia "Intercity
  Express"); City and South London Railway = first successful deep-level tube and first major electric railway (its
  article). Not verified at a source: "omnibus = Latin for everyone" (standard etymology), Telford's "deep stone
  foundations" (his known method; not in the A5 article).
* Balance: Sledge Maker's production bonus applies only to five megalith World Wonders and ends at Machinery; the
  Colossus's +10 percent worker speed is player-wide and permanent (Golden Spike gives 25). The capstone's counts
  scale with world size (2 and 2 at Standard).
* Traffic Signals re-home moves a live Industrial building 16 cost columns later - true to the subject, but a real
  delay for new games.
