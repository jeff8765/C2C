# Batch EB - stories of round 11 "Grandeur", part 2 (threads RK RO RD RA RT RE RL RY RN RZ)

Author `r11-eb`, 2026-11-28. This file is written by `_work\gen_eb.py` from `_work\notes_head_eb.md` (this head),
the story table of the generator and `_work\notes_tail_eb.md` (decisions, checks, sources, doubts).

Files: `Modules\Horizons\Horizons_EB_CIV4EventTriggerInfos.xml`, `Horizons_EB_CIV4EventInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_EB_CIV4GameText.xml`, `art_EB.tsv` (20 event pictures), `stories_EB.tsv`
(columns `trigger era rank thread tech` for batch LG's pacer data), `_work\gen_eb.py`, `_work\verify_eb.py`,
`_work\factcheck_EB.md`.

Shape (PRIMER_R11 4.12, DECISIONS_R11 11): `EVENTTRIGGER_HZ_EB_E<nn>_<NAME>` + `EVENT_HZ_EB_E<nn>_<NAME>_1`,
`<nn>` = era number of the technology; once per civilization (not recurring), `bPickCity`, `iMinPopulation` by era
(round 8's table), `iWeight -1`, `PythonCanDo hzGrandeurStoryTurn`, `iPercentGamesActive 100`, AndPreReqs = the one
technology, ObsoleteTechs = the gateway two eras later (none for Transhuman and Stellar). Stories of the sea (RO,
RN) need a coast plot among the picked city's plots, as round 8's sea stories. ONE choice, costless: gold (at most
half of round 8's era envelope `GOLD_GAIN_MAX`, game-speed scaled), a permanent +1 happy or +1 health, festival
turns or one free live specialist in the picked city. No culture (a culture choice can become unavailable near the
int32 culture ceiling, and an `iWeight -1` trigger whose only choice is unavailable re-fires every turn), no
`iTechPercent`, `iFood`, `Properties`, `BuildingExtra*`, `iMaxPillage`, plot changes, no building requirement.
Ranks: within each era the story whose thread comes first in decision 11's EB list (RK RO RD RA RT RE RL RY RN
RZ) is rank 2, the other rank 3.

Nanotech, Transhuman and Stellar stories are vignettes in the game's present of a future era, each built on a real
proposal or a real present-day custom that the text names with its year (Blacic 1985, NASA's 1975 summer study,
Cockell 2013, the Antarctic Midwinter Day, the 2019 Antarctic accent study, O'Neill's Island Three).

## The 10 x 10 table (thread x era; rN = rank in the era)

| thread | 01 Anc | 02 Cla | 03 Med | 04 Ren | 05 Ind | 06 Ato | 07 Inf | 08 Nan | 09 Tra | 10 Ste |
|---|---|---|---|---|---|---|---|---|---|---|
| RK Kiln |  |  |  |  | The glass that made no lens (r2) |  |  | Glass made without water (r2) |  |  |
| RO Harbor |  | The name under the plaster (r2) |  |  |  | A harbour towed across the sea (r2) |  |  |  |  |
| RD Cradle |  |  | The tokens of the foundlings (r2) |  |  |  |  | A class born aboard (r3) |  |  |
| RA Alms |  |  |  | The beggars' New Year (r2) |  |  |  |  | A meal paid forward (r2) |  |
| RT Tomb |  |  |  |  | An empty tomb of wood and plaster (r3) |  | Names for the bones (r2) |  |  |  |
| RE Feast | A sixth added day (r2) |  |  |  |  |  |  |  | Midwinter greetings (r3) |  |
| RL Tongue |  |  |  | The silent court (r3) |  |  |  |  |  | A new accent (r2) |
| RY Street |  |  | A new town in the meadows (r3) |  |  |  |  |  |  | The street overhead (r3) |
| RN Net | The tunny and the white rock (r3) |  |  |  |  | A closed season for the halibut (r3) |  |  |  |  |
| RZ Dome |  | A guest star in the Southern Gate (r3) |  |  |  |  | One neutrino from a blazar (r3) |  |  |  |

## The twenty stories (generated)

| Era / rank | Thread | Technology (source, column; until) | Story | City | Choice | People | Source |
|---|---|---|---|---|---|---|---|
| E01 r2 | RE | TECH_HZ_NEW_YEAR_FESTIVALS (plan, col 34; until MEDIEVAL_LIFESTYLE) | A sixth added day | pop >= 3 | Keep the new feast at the turn of the year. (5 festival turns) | the priests of Egypt in synod at Canopus under Ptolemy III | Wikipedia "Decree of Canopus" (read 2026-11-28): dated year 9 of Ptolemy III = 7 March 238 BC; adds a sixth day every fourth year so that the calendar stays synchronized with the seasons; honoured Ptolemy III and Berenice; the reform failed and was only put in force by Augustus in 26 or 25 BC. Second check (same page): the sixth day is added every fourth year to the five days of the "Opening of the Year" ceremonies, because "the rise of Sothis advances to another day in every 4 years". The page has no wording about winter feasts falling in summer, so the text does not claim it. |
| E01 r3 | RN | TECH_HZ_FISH_SALTING (plan, col 33; until MEDIEVAL_LIFESTYLE) | The tunny and the white rock | pop >= 3, coast | Salt the catch and ship it to every market of the coast. (gold 40-60) | the fishers of Byzantium, as Strabo describes them | Strabo, Geography 7.6.2 (Loeb translation on LacusCurtius, read 2026-11-28): the pelamydes are hatched in the marshes of Lake Maeotis, move along the Asian shore as far as Trapezus and Pharnacia, then pass Chalcedon but "take such fright at a certain white rock which projects from the Chalcedonian shore" that they cross to the other side and are carried into "the Horn of the Byzantines", which "affords the Byzantines and the Roman people considerable revenue". "Golden Horn" is only the editor's note, so the text says "the Horn". |
| E02 r2 | RO | TECH_HZ_ARTIFICIAL_HARBORS (plan, col 45; until RENAISSANCE_LIFESTYLE) | The name under the plaster | pop >= 4, coast | Let the builder's name stand, and charge every ship a light due. (gold 80-120) | Sostratus of Cnidus and the lighthouse of Alexandria, as Lucian tells it | Wikipedia "Lighthouse of Alexandria" (read by the reviewer 2026-11-28): Strabo reported that Sostratus of Cnidus had a dedication to the "Saviour Gods" inscribed in metal letters on the lighthouse; Pliny the Elder stated that Sostratus was the architect (disputed, so the text calls him only the builder); "In his second century AD educational treatise How to Write History, Lucian claimed that Sostratus hid his name under plaster which bore the name of Ptolemy, so that when the plaster eventually fell off, Sostratus's name would" appear. Searched in every GameText of the game and of staging: the anecdote is told nowhere (round 7's NV promotion names Sostratus only as the architect). |
| E02 r3 | RZ | TECH_HZ_STAR_CATALOGUES (plan, col 40; until RENAISSANCE_LIFESTYLE) | A guest star in the Southern Gate | pop >= 4 | Give the star watchers a seat at court. (free Scientist) | the astronomers of the Han court | Wikipedia "SN 185" (read 2026-11-28): Book of the Later Han, "the 10th month, on the day Guihai [December 7, Year 185]", a guest star "in the middle of the Southern Gate"; "The size was half a bamboo mat. It displayed various colors"; it "remained visible in the night sky for eight months" and disappeared in the 6th month of the next year; SN 185 is also known as RCW 86 (its remnant). |
| E03 r2 | RD | TECH_HZ_FOUNDLING_HOSPITALS (plan, col 55; until INDUSTRIAL_LIFESTYLE) | The tokens of the foundlings | pop >= 5 | Keep every token safe in the hospital ledger. (+1 happy) | the mothers and children of the Foundling Hospital, London | Wikipedia "Foundling Hospital" and "Foundling Museum" (read 2026-11-28): first children admitted 25 March 1741 into a temporary house in Hatton Garden; mothers left "marked coins, trinkets, pieces of fabric or ribbon, playing cards, as well as verses and notes" as identification; "a system of balloting with red, white and black balls was adopted"; "the tokens are in the care of the museum". RD's tech text names Coram and 1739, not the tokens. |
| E03 r3 | RY | TECH_HZ_PLANNED_TOWNS (plan, col 59; until INDUSTRIAL_LIFESTYLE) | A new town in the meadows | pop >= 5 | Measure out the new streets and sell the plots. (free Engineer) | Bishop Richard Poore and the people of Old and New Sarum | Wikipedia "Salisbury Cathedral" (read 2026-11-28): the move was sought "possibly due to deteriorating relations between the clergy and the military at Old Sarum"; "The foundation stones were laid on 28 April 1220 by William Longespee, 3rd Earl of Salisbury, and by Ela of Salisbury"; Richard Poore oversaw the early years of construction from 1220; "A legend tells that Bishop Poore shot an arrow in the direction he would build the cathedral". Wikipedia "Salisbury": the clergy "were refused permission to reenter the city walls following their rogations and processions"; "The town was laid out on a grid"; the arrow "is certainly a legend". Not used: wind and water as reasons (not found), "chequers" (not found), who laid the stones (the text says only "were laid"). |
| E04 r2 | RA | TECH_HZ_POOR_RELIEF (plan, col 75; until ATOMIC_LIFESTYLE) | The beggars' New Year | pop >= 6 | Serve the soup to every poor family of the city. (+1 health) | Benjamin Thompson, later Count Rumford, and the poor of Munich | Wikipedia "Rumford's Soup" (read 2026-11-28): "equal parts of pearl barley or barley meal and dried peas", potatoes in later versions, "for Bavarian workhouses and military workhouses"; Wikipedia "Benjamin Thompson" (en, de): eleven years in Bavaria, "establishing workhouses for the poor", workhouses built "to remove the beggars from the streets". VERIFY RESOLVED by the reviewer (2026-11-28): Popular Science Monthly 73 (July 1908), "Count Rumford" (Wikisource): "On New Year's Day, 1790, 2,600 beggars in Munich and vicinity were arrested. Thompson made the first arrest with his own hands; all were treated gently"; rooms "clean, warm and well lighted", "generous compensation for all labor performed", "no ill usage or harsh language was permitted"; a House of Industry "equipped for spinning and weaving", halls for knitters. Popular Science Monthly 25 (1884) gives the same date. The soldiers and the soup at noon on that day were taken out: Wikipedia "Rumford's Soup" dates the soup to about 1800 (de: 1795), so the text now says it came later; "well known throughout Germany", "set up his soup kitchens in many German cities". |
| E04 r3 | RL | TECH_HZ_SIGN_LANGUAGES (plan, col 75; until ATOMIC_LIFESTYLE) | The silent court | pop >= 6 | Teach the signs to every page of the palace. (gold 300-450) | the deaf attendants (dilsiz) of the Ottoman palace and the sultans who learned their signs | Wikipedia "Ottoman Sign Language" (read 2026-11-28): used from the 15th to the early 20th century; deaf pages, doormen and companions were "valued for their ability to communicate silently"; "several sultans preferred that sign language be used in their presence"; Osman II (r. 1618-1622) "was perhaps the first sultan to learn to sign"; the Ralamb Costume Book (1658) "contains drawings of signing dilsiz". |
| E05 r2 | RK | TECH_HZ_OPTICAL_GLASS (plan, col 94; until INFORMATION_LIFESTYLE) | The glass that made no lens | pop >= 8 | Keep the failed glass for the laboratory. (free Scientist) | Michael Faraday | Wikipedia "Faraday effect" (read 2026-11-28): the heavy glass, "containing equal proportions of silica, boracic acid and lead oxide, that he had made during his earlier work on glass manufacturing"; "On 13 Sept. 1845, in paragraph #7504, under the rubric Heavy Glass". Wikipedia "Michael Faraday" (summary): in the seven years after 1824 he worked on optical-quality heavy glass, borosilicate of lead. The text gives no committee names (not confirmed). |
| E05 r3 | RT | TECH_HZ_HUMANITARIAN_LAW (live, col 86; until INFORMATION_LIFESTYLE) | An empty tomb of wood and plaster | pop >= 8 | Raise the empty tomb again in stone. (+1 happy) | Edwin Lutyens and the crowds at the Cenotaph, Whitehall | Wikipedia "The Cenotaph" (read 2026-11-28): built "in wood and plaster by the Office of Works" for the Peace Day parade of 19 July 1919 (unveiled quietly the day before); "Lutyens apparently produced the design very quickly"; "members of the public began laying flowers and wreaths"; rebuilt in Portland stone and unveiled by George V on 11 November 1920; inscription "THE GLORIOUS DEAD". No other text of the pack tells the Cenotaph (RT's capstone names Lutyens only for the war cemeteries). |
| E06 r2 | RO | TECH_HZ_COASTAL_ENGINEERING (plan, col 116; until NANOTECH_LIFESTYLE) | A harbour towed across the sea | pop >= 10, coast | Hire out the harbour engineers to rebuild ports after the war. (gold 800-1200) | the builders of the Mulberry harbours | Wikipedia "Mulberry harbour" (read 2026-11-28): two harbours, A off Omaha and B at Gold / Arromanches; A was "damaged on 19 June by a violent storm" (three days); B was used for months after D-Day (the page gives both "ten months" and "eight months" and two sets of totals, so the text gives no figures); components Phoenix caissons, Whales (floating roadways), Beetles, Bombardons. |
| E06 r3 | RN | TECH_HZ_FISHERIES_MANAGEMENT (plan, col 116; until NANOTECH_LIFESTYLE) | A closed season for the halibut | pop >= 10, coast | Close the grounds in winter, and let the stock grow back. (+1 health) | the halibut fishers of the North Pacific and the signers of the Halibut Treaty of 1923 | Wikipedia "Halibut Treaty" (read by the reviewer 2026-11-28): a 1923 Canadian-American agreement on fishing in the northern Pacific; the halibut "at that time, was in severe decline"; it created a commission for the study of the fishery (the International Fisheries Commission, "initially intended just as a study institute"; "originally had four members", half Canadian, half American; later the International Pacific Halibut Commission); "a provision for a closed season, so halibut could not be fished during the more dangerous winter months" (16 November to 15 February); signed in March 1923 by Ernest Lapointe and Charles Evans Hughes (the day is left out); "the first treaty negotiated by and signed only by Canada, independent of Britain". Searched in every GameText of the game and of staging: not told anywhere. |
| E07 r2 | RT | TECH_FORENSICS (live, col 121; until TRANSHUMAN_LIFESTYLE) | Names for the bones | pop >= 12 | Lend the laboratory to families still searching for their dead. (gold 1500-2000) | the last Russian imperial family and those killed with them | Wikipedia "Execution of the Romanov family" (read 2026-11-28): burial site discovered in 1979 by Alexander Avdonin; disinterred in 1991; identity "confirmed by forensic and DNA analysis and investigation in 1994"; state funeral in 1998 in the Peter and Paul Cathedral; a second grave found in 2007 with "Alexei and a sister - either Anastasia or Maria" (so the text says "a son and a daughter"). The helper report of the first check: Wikipedia "Romanov family remains" is a 404. |
| E07 r3 | RZ | TECH_HZ_MULTI_MESSENGER_ASTRONOMY (plan, col 132; until TRANSHUMAN_LIFESTYLE) | One neutrino from a blazar | pop >= 12 | Train our astronomers to answer every alert. (free Scientist) | the IceCube Neutrino Observatory and the telescopes that answered it | Wikipedia "TXS 0506+056" (read 2026-11-28): "On September 22, 2017" IceCube detected a neutrino of "~290 tera-electronvolts"; the blazar was "found to be in a flaring state of high gamma ray emission"; distance "5.7 billion light-years"; papers in Science, 12 July 2018. RZ's tech text tells SN 1987A and GW170817, not this event. |
| E08 r2 | RK | TECH_LUNAR_MANUFACTURING (live, col 141; until GALACTIC_LIFESTYLE) | Glass made without water | pop >= 14 | Sell the dry glass to every habitat of the Sun. (gold 2500-3500) | the glassmakers of a lunar base, after James D. Blacic's 1985 proposal | VERIFY RESOLVED by the reviewer (2026-11-28): Wikipedia "Lunar resources" cites Blacic, James D. (1985), "Mechanical Properties of Lunar Materials Under Anhydrous, Hard Vacuum Conditions: Applications of Lunar Glass Structural Components"; Wikipedia "Lunar habitation": "Blacic has studied the mechanical properties of lunar glass and has shown that it is a promising material for making rigid structures, if coated with metal to keep moisture out". Taken out: "the geophysicist" (not on the pages) and "its beams bend before they break" (no source). RK's Regolith Glass text says only "studies of the 1980s"; the story names the proposal. |
| E08 r3 | RD | TECH_HZ_SPIN_GRAVITY (live, col 144; until GALACTIC_LIFESTYLE) | A class born aboard | pop >= 14 | Make the first day of school a holiday in the habitat. (+1 happy) | the children of an orbital habitat, after NASA's 1975 summer study | Wikipedia "Stanford torus" (read 2026-11-28): 1975 NASA summer study, published 1977 as Space Settlements: A Design Study (SP-413); "10,000 permanent residents"; "1.8 km in diameter and rotates once per minute"; mirrors; "Schools ... student population of 10 percent of total population" (written "a tenth" in the text). The live technology is TECH_HZ_SPIN_GRAVITY (decision 11; reviewer). |
| E09 r2 | RA | TECH_HZ_LIFE_SUPPORT_RIGHTS (plan, col 165; until never) | A meal paid forward | pop >= 14 | Let every canteen keep a board of meals paid forward. (+1 health) | the residents of a space habitat, keeping the custom of the caffe sospeso of Naples | Wikipedia "Suspended coffee" (read by the reviewer 2026-11-28): a caffe sospeso is "a cup of coffee paid for in advance as an anonymous act of charity"; the tradition began in the working-class cafes of Naples, where someone who had experienced good luck paid the price of two coffees and drank one, and a poor person enquiring later whether a sospeso was available was served a coffee for free; Naples declared an annual Suspended Coffee Day in December 2011. Searched in every GameText of the game and of staging: not told anywhere. The guarantee of air, water and warmth is the technology itself (RA's text); the story adds charity beyond it. |
| E09 r3 | RE | TECH_HZ_STATION_FESTIVALS (plan, col 165; until never) | Midwinter greetings | pop >= 14 | Send the greetings and hold the midwinter feast. (8 festival turns) | the crews of the far habitats, keeping the Antarctic custom of Midwinter Day | Wikipedia "Midwinter Day" (read 2026-11-28): Antarctic Midwinter Day on June 20 or 21; "exchange of greetings from among the overwintering crews"; card exchanges; "National leaders, such as the President of the US and the Prime Minister of the UK, also send greetings". RE's tech text names the custom (Scott's Discovery); this story is a future vignette, not a retelling. |
| E10 r2 | RL | TECH_HZ_COLONY_DIALECTS (plan, col 170; until never) | A new accent | pop >= 14 | Print the first dictionary of habitat speech. (free Artist) | the children of the far habitats, after the first study of an Antarctic accent (2019) | Wikipedia "Antarctic English" (read 2026-11-28, twice): an accent "was first reported in 2019" (Harrington, Gubian, Stevens and Schiel, "Phonetic change in an Antarctic winter", Journal of the Acoustical Society of America 146 (5): 3327-3332); researchers tracked the speech of scientists "over the course of a winter period in Antarctica"; the vowel of "food" and the second vowel of "window" became more fronted; the changes were very slight. Not used (not found): the station (Rothera), the crew size, the nationalities. The text says "a crew wintering in Antarctica", "within one winter", "begun to drift". RL's tech text tells Pitcairn and the light delay, not this study. |
| E10 r3 | RY | TECH_COLONY_ARCOLOGY (live, col 168; until never) | The street overhead | pop >= 14 | Plant the valley floors with orchards and parks. (+1 health) | the citizens of a space cylinder, after Gerard O'Neill's Island Three | Wikipedia "O'Neill cylinder" (read 2026-11-28): Physics Today 1974 and The High Frontier 1976; two counter-rotating cylinders "6.4 kilometers (4 mi) or 8.0 kilometers (5 mi) in diameter and 32 kilometers (20 mi) long"; "three are transparent windows, three are habitable land surfaces"; "Large mirrors are hinged at the back of each stripe of window"; rotation "about twenty-eight times an hour". The thread RY has no Stellar technology: the story uses the live TECH_COLONY_ARCOLOGY (decision 11). |

## Decisions

- **Era placement.** Ancient had only two thread technologies of EB's ten threads (RE New Year Festivals, RN Fish
  Salting), so those two threads open the table; Stellar has only RL's Colony Dialects, so RY (the Street, with no
  Stellar technology) takes the live **TECH_COLONY_ARCOLOGY** (Stellar, new-grid column 170, not disabled) - a
  city built as one structure fits the thread of city planning. Every other story uses its own thread's
  technology of that era. Eras are read from `TECH_PLAN_R11.tsv` where the plan holds the row (8 stories) and from
  the draft otherwise (11) - if the architect moves a draft technology to another era, re-run `gen_eb.py` and
  `verify_eb.py`: the Type name (`E<nn>`) follows the era and the verifier refuses an era that loses or gains a
  story (then swap the story with a thread neighbour of the right era).
- **Rewards.** One costless choice per story (decision 11, PRIMER 4.12): 6 x gold (Ancient 40-60 up to Nanotech
  2,500-3,500; always at most half of round 8's era envelope, game-speed scaled), 4 x +1 health, 3 x +1 happy,
  5 x one free specialist (Scientist 3, Engineer 1, Artist 1), 2 x festival turns (5, 8). No culture (an `iWeight -1` trigger whose only choice is unavailable near the culture
  ceiling would re-fire every turn), no building requirement and no thread building named (no cross-batch Type:
  R11-F4 stays silent and EB installs or comes out on its own).
- **Sea stories** (Tunny, Obelisk ship, Mulberry, Herring) require a coast plot among the picked city's plots
  (round 8's ZD pattern); the others need nothing but `iMinPopulation`.
- **Future eras** (Nanotech to Stellar, six stories) are written in the game's present as vignettes, each naming
  the real proposal or present-day custom it builds on with its year, never claiming that it was built.
- **Pacer.** `PythonCanDo hzGrandeurStoryTurn` (batch LG, staged in `staging\LG\Python\Contrib\HzGrandeur.py`).
  `validate_r11.py` raised no objection to the hook name (no ERROR, no WARNING), so the accepted finding of the
  brief did not arise. `stories_EB.tsv` uses absolute ranks 2 / 3, which `gen_lg.py` (STORY_BATCHES EB base 2)
  accepts.

## Checks (last run)

- `python tools\names_r11.py --batch EB`: `batch EB: 0 clash(es)`.
- `python tools\validate_r11.py staging\EB`: `ERRORS: 0  WARNINGS: 11` - all eleven R11-K1 (a draft technology the
  plan does not hold yet).
- `python staging\EB\_work\verify_eb.py`: `VERIFY_EB: 0 problems` (20 triggers, 20 events, 60 text keys, 20 art
  rows; every era ranks 2 and 3; every thread 2).
- `gen_eb.py` self-check: 0 problems; popup bodies 78-93 words.
- Fact check: `_work\factcheck_EB.md` - every statement CONFIRMED on a page read today, except four marked VERIFY
  (Rumford's New Year's Day 1790; the North Sea herring closure, worded "late 1970s"; Blacic 1985; and nothing
  else claimed of Cockell beyond his book's title).

## Doubts / for the reviewer

- VERIFY items above; each has a fallback wording in the story's source line.
- Two stories touch subjects whose main facts are told in another text in one clause (Antarctic Midwinter in RE's
  tech text, Cockell in RA's): both are future vignettes, not retellings.
- Ottoman palace story: "the ruler himself" learning signs follows "several sultans preferred that sign language be
  used in their presence" and Osman II "perhaps the first sultan to learn to sign".
- The Romanov story is told soberly (no detail of the killing); the reward is the laboratory's help to other
  families (gold), not a celebration.

## Ideas for other batches

- WM / JB: the Canopus Decree as a project of calendar reform ("The Sixth Added Day"); the Afsluitdijk closure
  (1932) is free as a story or wonder subject (only named in RO's tech text).
- EC or a later story round: Agata Smeralda (first foundling of the Innocenti, 1445) if RD agrees to drop the
  clause from its tech text; the Pacific halibut treaty of 1923 (first treaty to manage a fishery).
- Wonder batches: the Cenotaph (Whitehall) is not a building of the pack; Salisbury Cathedral (live core?) - check
  the registry before use.

## Sources (summary; details per story in the table above and in `_work\factcheck_EB.md`)

Wikipedia (en) pages read 2026-11-28 through the page-fetch helper: Decree of Canopus; SN 185; Portus; Vatican
obelisk; Foundling Hospital; Foundling Museum; Salisbury Cathedral; Salisbury; Rumford's Soup; Benjamin Thompson
(en, de); Ottoman Sign Language; Faraday effect; Michael Faraday; The Cenotaph; Mulberry harbour; Execution of the
Romanov family; TXS 0506+056; Stanford torus; Charles Cockell; Midwinter Day; Antarctic English; O'Neill cylinder.
Primary texts on LacusCurtius: Strabo, Geography 7.6.2 (Loeb); Suetonius, Claudius 20; Pliny, Natural History
16.201-202 (Latin). Helper reports: `content\r11\research\factfetch\fetch_041_ac0900d01a.md`,
`fetch_046_a361cb187b.md`, `fetch_050_ab64a2149b.md`.

## Review (r11-rev-m2, 2026-11-28) - details in `_work\review_EB.md`

- On the FINAL plan: Regolith Glass and Spaceborn Childhood moved to Transhuman, Ancient DNA to Nanotech, Remembrance
  was dropped. The stories keep their eras on live technologies: TECH_LUNAR_MANUFACTURING, TECH_HZ_SPIN_GRAVITY,
  TECH_FORENSICS, TECH_HZ_HUMANITARIAN_LAW.
- REPLACED: the obelisk ship of Portus (told in WN's Breakwater text) by Sostratus' name under the plaster
  (`..._E02_NAME_UNDER_THE_PLASTER`); the North Sea herring closure (told in RN's Fisheries Quota Board text) by the
  Halibut Treaty of 1923 (`..._E06_HALIBUT_TREATY`); the Every Breath vignette (it retold RA's own Life-Support Rights
  and audit-office texts) by a scene of meals paid forward after the caffe sospeso (`..._E09_MEAL_PAID_FORWARD`).
- VERIFY items resolved: Rumford 1 January 1790 (Popular Science Monthly 1908 / 1884; soldiers and the soup of that
  day taken out - the soup dates from about 1795-1800); Blacic 1985 (Wikipedia Lunar resources, Lunar habitation).
- Unplaced spare rows of the draft and dropped rows after `TECH_PLAN_R11.final` no longer count (gen + verify).
