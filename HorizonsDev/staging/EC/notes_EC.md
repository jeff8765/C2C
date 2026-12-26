# Batch EC - stories of round 11 "Grandeur", part 3

Author `r11-ec`, 2026-11-28. Generator `_work\gen_ec.py` (ONE table: every name, number and text), checker
`_work\verify_ec.py`. Files: `Modules\Horizons\Horizons_EC_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_EC_CIV4GameText.xml`, `art_EC.tsv`, `stories_EC.tsv` (for batch LG's
pacer data: `trigger era rank thread tech`), this file (the table below is written by the generator).

Rules (DECISIONS_R11 11, PRIMER 4.12, memory note c2c-event-authoring-gotchas): twenty true stories, two per thread
(RX the Helix, RR the Gear, RV the Screen, RQ the Quest, LB the Beacon, LF the Frost, LQ the Quantum, LE the Ledger,
LM the Mirror, LA the Fathom) and exactly two per era, Ancient (01) to Stellar (10); EC's ranks are 4 and 5 in every
era (the earlier thread of the batch order RX RR RV RQ LB LF LQ LE LM LA gets 4). Every trigger: `iWeight -1`,
`PythonCanDo hzGrandeurStoryTurn` (batch LG's pacer, not written yet), once per civilization (not recurring),
`bPickCity`, `iMinPopulation` by era (round 8's ladder), `AndPreReqs` = the one technology, `ObsoleteTechs` = the
era gateway two eras later (none for Transhuman and Stellar). ONE choice per story, with no cost of any kind and no
culture (a positive `iCulture` choice can be unavailable in a city near the int32 culture ceiling, and a trigger whose
only choice is unavailable re-fires every turn): gold (game-speed scaled, round 8's era envelope), festival turns,
+1 health or +1 happiness (permanent, city), or one free live specialist. Never `iTechPercent`, `iFood`,
`iFoodPercent`, `<Properties>`, `BuildingExtraHappies/Healths`, `iMaxPillage`, plot changes, `AdditionalEvents`.

Technology of a story: the thread's own technology of that era (plan rows of round 11, else the draft) where one
exists; else a fitting LIVE technology of that era at live column 25 or later (decision 3). Future eras (Nanotech,
Transhuman, Stellar) are sober vignettes in the future tense of the game, each built on a real, named proposal.

## 1. The layout (thread x era), written first

| thread | 01 Anc | 02 Cla | 03 Med | 04 Ren | 05 Ind | 06 Ato | 07 Inf | 08 Nan | 09 Tra | 10 Ste |
|---|---|---|---|---|---|---|---|---|---|---|
| RX Helix | | | | | Oxford debate 1860 | | | island gene drive (vignette) | | |
| RR Gear | | Demetrius' snail c. 310 BC | | | | | | | | Daedalus wardens (vignette) |
| RV Screen | | | eclipse in a dark room 1544 | | | | Mariner 4 in pastels 1965 | | | |
| RQ Quest | | | | | Nansen meets Jackson 1896 | Bathysphere bolt 1932 | | | | |
| LB Beacon | Feast of Lamps at Sais | | | | | | | | | laser beacon (vignette) |
| LF Frost | ice house of Terqa c. 1780 BC | | | | | | | | torpor crew (vignette) | |
| LQ Quantum | | | | Papin's safety valve 1679 | | | Feynman's quantum simulation 1982 | | | |
| LE Ledger | | | | Tableau economique 1758 | | Schelling's focal point 1960 | | | | |
| LM Mirror | | | Charlemagne's swims at Aachen | | | | | two hours a day (vignette) | | |
| LA Fathom | | divers of Byzantium 190s AD | | | | | | | Titan submarine (vignette) | |
| per era | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

Rejected because another text of the pack already tells the episode (searched in every GameText of the installed
game and of `staging`, encyclopedia texts included): the Laws of Eshnunna price line (TI), the Babylonian
Astronomical Diaries (JA project, XA), Scyllias the diver (UR), the Puy de Dome ascent (LQ's own technology text),
Guericke's hemispheres (LQ wonder), the Paris lanterns and medal of 1667-69 (LB's own texts), Glaisher's ascent (XB
biography), Biosphere 2 and Mars-500 (BL, BH, DV, core), the Bose-Einstein condensate of 1995 (BL), the first
instant replay and Earthrise (RV, FB, FW), Kitty Wilkinson (CO), the Guinea Pig Club and Sandow's competition (LM),
Frederic Tudor's ice (LF), the MONIAC (LE's Phillips Machine), the first spectrum auctions and the Flood-Dresher
game of 1950 (LE), the NASA study of self-copying factories (BR, WI), Forward's laser sails (AO, BQ, BY), the HOPE
Callisto study (BY, RQ), Thales and the olive presses (ZA), Halley's Breslau annuities (TN), the Micius satellite
(FW, LQ), Ptolemy II's procession (ZG), Thucydides' divers at Syracuse (UR), the Excelsior jump (RQ). Planned and
dropped: Franklin's street lamp (the Beacon's Ancient slot was the better fit; idea left below), John Evelyn's
Papin supper (not confirmed by two fetches).

## 2. The stories (generated table; sources of every claim)

| E | rank | Thread | Technology (source; until) | Story | City | Choice | People | Source |
|---|---|---|---|---|---|---|---|---|
| 01 | 4 | LB | TECH_CANDLE_MAKING (live; until MEDIEVAL_LIFESTYLE) | The night of the lamps | pop >= 3 | Give every household oil for its lamps. (4 festival turns) | the people of Sais and of all Egypt, as Herodotus saw them | Herodotus, Histories 2.62 (Macaulay translation, Wikisource; fetched, reports fetch_055 item 2 and fetch_057 item 3): on the night of the sacrifice at Sais all burn "a multitude of lights in the open air round their houses"; "the lamps are saucers full of salt and oil mixed, and the wick floats by itself on the surface", and it burns the whole night; those who do not come to Sais also light lamps that night; the festival is called the Feast of Lamps (Lychnocaia). Herodotus wrote in the fifth century BC. |
| 01 | 5 | LF | TECH_CUISINE (live; until MEDIEVAL_LIFESTYLE) | A house for ice | pop >= 3 | Serve the court cool drinks all summer. (4 festival turns) | Zimri-Lim, king of Mari, and the servants of his palace | Wikipedia "Ice house (building)" (fetched, report fetch_055 item 1): a cuneiform tablet from about 1780 BC records that Zimri-Lim, king of Mari, built an ice house at Terqa "which never before had any king built"; ice houses of the region kept winter ice for cooling drinks. Terqa lies on the middle Euphrates upstream of Mari (Wikipedia "Terqa"). NOT stated (not confirmed): the letter about washing the ice, the exact use at Mari. |
| 02 | 4 | RR | TECH_HZ_AUTOMATA (plan; until RENAISSANCE_LIFESTYLE) | The snail that walked by itself | pop >= 4 | Build the snail again for next year's festival. (4 festival turns) | Demetrius of Phalerum, governor of Athens, and his critic Demochares | Polybius 12.13.11 (Paton translation, LacusCurtius, fetched, report fetch_055 item 3): Demochares charged Demetrius of Phalerum with vanity, among other things that "a snail moved by machinery went in front of his procession, spitting out saliva, and that donkeys were marched through the theatre"; Polybius reports this while defending Demochares against Timaeus. Wikipedia "Demetrius of Phalerum": governed Athens 317-307 BC. The festival is not named in the source, so the popup names none. |
| 02 | 5 | LA | TECH_SIEGE_WARFARE (live; until RENAISSANCE_LIFESTYLE) | Ships that sailed home by themselves | pop >= 4, coast | Pay the divers a bounty for every boat. (gold 160-220) | the divers of Byzantium during the siege by Septimius Severus | Cassius Dio, Roman History 75 (74).12 (Cary translation, LacusCurtius, fetched, report fetch_055 item 4): the Byzantine divers would "cut their anchors under water and drive in the ships' sides nails that were attached by ropes to the friendly shore", so that the ships "appeared to be sailing up all by themselves"; the siege lasted three years (193-196 AD, the standard dating; Dio gives "three years"). |
| 03 | 4 | RV | TECH_HZ_CAMERA_OBSCURA (plan; until INDUSTRIAL_LIFESTYLE) | The eclipse on the wall | pop >= 5 | Teach every student to watch the sky through a pinhole. (free Scientist) | Gemma Frisius, Flemish astronomer and physician | Wikipedia "Camera obscura" (fetched, report fetch_055 item 5): Gemma Frisius observed the solar eclipse of 24 January 1544 with a camera obscura and published the "first published picture of camera obscura" in De Radio Astronomico et Geometrico (1545). The place of the observation was not confirmed, so the popup names none. |
| 03 | 5 | LM | TECH_HZ_BARBERING (plan; until INDUSTRIAL_LIFESTYLE) | A hundred in the bath | pop >= 5 | Open the springs to the townspeople too. (+1 health) | Charlemagne and his court at Aachen, as Einhard describes them | Einhard, Life of Charlemagne ch. 22 (Turner translation, Fordham Medieval Sourcebook, fetched, report fetch_055 item 6): he delighted in the warm springs and swam so well that none could surpass him; for this he built his palace at Aix-la-Chapelle and lived there constantly in his last years; he invited sons, nobles, friends and at times his bodyguard, "so that a hundred or more persons sometimes bathed with him". Einhard gives no frequency, so the popup says "often". |
| 04 | 4 | LQ | TECH_HZ_AIR_PRESSURE (plan; until ATOMIC_LIFESTYLE) | The pot that would not burst | pop >= 6 | Cook nourishing broth for the city's poor. (+1 health) | Denis Papin, French physicist in London | Wikipedia "Denis Papin", "Pressure cooking", "Steam digester" (fetched, report fetch_055 item 7): in 1679 Papin invented the steam digester, the ancestor of the pressure cooker, "a vessel with a safety valve". Papin worked in London with Robert Boyle and the Royal Society in those years (VERIFY RESOLVED by the reviewer 2026-11-28, Wikipedia "Denis Papin": "he first visited London in 1675, where he worked with Robert Boyle from 1676 to 1679 ... During this period, Papin invented the steam digester, a type of pressure cooker with a safety valve. He first addressed the Royal Society in 1679 on the subject of his digester, and remained mostly in London"). REJECTED after two fetches: John Evelyn's supper of 12 April 1682 ("bones as soft as cheese") - no fetched page confirmed it, so the story no longer tells it. |
| 04 | 5 | LE | TECH_HZ_POLITICAL_ARITHMETIC (plan; until ATOMIC_LIFESTYLE) | The whole economy on one page | pop >= 6 | Have the table printed for every treasury clerk. (gold 600-900) | Francois Quesnay, physician at the court of Versailles, and his disciple Mirabeau | Wikipedia "Francois Quesnay" (quoting the 1911 Britannica, fetched, report fetch_055 item 8): the Tableau was "printed in 1758 in the Palace of Versailles under the king's immediate supervision, some of the sheets, it is said, having been pulled by the royal hand"; Quesnay was physician to Louis XV at Versailles. Mirabeau named writing, money and the Economical Table the three great inventions: Adam Smith, Wealth of Nations IV.9 (Wikisource) and the Quesnay page. The zigzag of the annual product between the productive class (farmers), the proprietors and the sterile class (artisans) is the Tableau's well-known form (Wikipedia "Tableau economique"). |
| 05 | 4 | RX | TECH_HZ_NATURAL_SELECTION (plan; until INFORMATION_LIFESTYLE) | Grandfather or grandmother? | pop >= 8 | Print both speeches and sell them on the street. (gold 1000-1500) | Samuel Wilberforce and Thomas Henry Huxley at the Oxford meeting of 1860 | Wikipedia "1860 Oxford evolution debate" (fetched, report fetch_055 item 9): Saturday 30 June 1860 at the Oxford University Museum during the British Association meeting (the lead says 7 July; the body and the standard histories say 30 June); more than a thousand people; Wilberforce asked whether it was through his grandfather or grandmother that Huxley claimed descent from a monkey; Huxley would not be ashamed to have a monkey for his ancestor, but would be ashamed to be connected with a man who used his great gifts to obscure the truth; no verbatim record exists. |
| 05 | 5 | RQ | TECH_HZ_POLAR_EXPLORATION (plan; until INFORMATION_LIFESTYLE) | You are Nansen, are you not? | pop >= 8 | Ring the bells for their homecoming. (5 festival turns) | Fridtjof Nansen, Hjalmar Johansen and Frederick Jackson | Wikipedia "Nansen's Fram expedition" (fetched, report fetch_055 item 10): Nansen and Johansen left the Fram on 14 March 1895 for the pole with dogs, sledges and kayaks, turned back, wintered on Franz Josef Land in a hut of stones and walrus skins, and at Cape Flora on 17 June 1896, after hearing a dog bark, met Frederick Jackson of an English expedition: "You are Nansen, aren't you?" - "Yes, I am Nansen." |
| 06 | 4 | RQ | TECH_HZ_BATHYSCAPHES (plan; until NANOTECH_LIFESTYLE) | The bolt that shot across the deck | pop >= 10 | Rebuild the hatch, and test it twice. (free Engineer) | William Beebe, Otis Barton and the crew of the Bathysphere | Wikipedia "Bathysphere" (fetched, report fetch_055 item 11): in 1932 an unmanned test dive brought the sphere up nearly full of water under pressure; as the hatch was opened "the brass bolt hurtled into the steel winch thirty feet away across the deck and sheared a half-inch notch", followed by "a solid cylinder of water"; the dives were made off Bermuda (Nonsuch Island) by William Beebe and Otis Barton (same page; RQ notes). |
| 06 | 5 | LE | TECH_HZ_GAME_THEORY (plan; until NANOTECH_LIFESTYLE) | Meet me in New York | pop >= 10 | Hold the great market at the same hour every week. (gold 1500-2200) | Thomas Schelling and the students he questioned | Wikipedia "Focal point (game theory)" (fetched, report fetch_055 item 12): Schelling asked students where and when to meet a stranger in New York without communicating; the most common answer was noon at (the information booth at) Grand Central Terminal; reported in The Strategy of Conflict (1960). |
| 07 | 4 | RV | TECH_HZ_VOLUMETRIC_CAPTURE (plan; until TRANSHUMAN_LIFESTYLE) | Mars by numbers | pop >= 12 | Frame the pastel picture in the city hall. (5 festival turns) | the engineers who received the first pictures from Mariner 4 | Wikipedia "Mariner 4" (fetched, report fetch_055 item 13; re-read by the reviewer 2026-11-28: "the team used a pastel set from an art supply store to hand-color (paint-by-numbers style) a numerical printout of the raw pixels"): flyby of Mars on 14 and 15 July 1965, the first close-up pictures of another planet, sent as digital data. Not stated (not confirmed): the place of the colouring, "strips". |
| 07 | 5 | LQ | TECH_HZ_QUANTUM_ENTANGLEMENT (plan; until TRANSHUMAN_LIFESTYLE) | Nature is not classical | pop >= 12 | Give the young listeners a laboratory of their own. (free Scientist) | Richard Feynman and his lecture Simulating Physics with Computers | Wikipedia "Quantum simulator" (reference list, fetched, report fetch_057 item 2): R. P. Feynman, "Simulating Physics with Computers", International Journal of Theoretical Physics 21 (1982) 467-488; the article is the origin of the idea that quantum systems should be simulated by a quantum computer (Wikipedia "Quantum computing": "Feynman's 1982 conjecture"). Wikiquote "Richard Feynman" places the closing words "Nature isn't classical, dammit, and if you want to make a simulation of nature, you'd better make it quantum mechanical" on p. 486 (VERIFY RESOLVED by the reviewer 2026-11-28: Wikiquote "Richard Feynman", read in full, prints these words from the paper; the popup's paraphrase "nature is not classical, and a simulation of nature had better be quantum mechanical" is faithful and quotes nothing). The conference of May 1981 at Endicott House was not confirmed, so the popup names only the printed lecture. |
| 08 | 4 | RX | TECH_HZ_DE_EXTINCTION (live; until GALACTIC_LIFESTYLE) | The island and the mice | pop >= 14 | Let the islanders choose the day of release. (+1 happy) | a future conservation team, after the gene-drive proposal of 2003 | Wikipedia "Gene drive" (fetched, report fetch_055 item 15): gene drives proposed by Austin Burt in 2003; a model of 2022 found that releasing 256 drive-carrying mice could eliminate an island population of 200,000 in about 25 years. Wikipedia "Gough Island": introduced house mice prey on the chicks of the Tristan albatross and the Atlantic petrel. Not stated (not confirmed): "eaten alive", caged-insect trials. The vignette is the future of the game: an island governed by the city, no real island named. |
| 08 | 5 | LM | TECH_HZ_MICROGRAVITY_FITNESS (plan; until GALACTIC_LIFESTYLE) | A suit that pulls | pop >= 14 | Build an exercise hall for the crews and the city. (+1 health) | future crews of long flights, after the Soviet Penguin Suit of the late 1960s | Wikipedia "Adeli suit" (read by the reviewer 2026-11-28): "a special elastic suit, invented by the Russian Center for Aeronautical and Space Medicine in the late 1960s"; "a fully functional prototype ... called the "Penguin Suit"", which "provided deep compression force on the skin, muscle, and bone even in weightlessness"; the ADELI suit derived from it "was first tested in 1971" and "is currently used to treat children with physical disabilities resulting from cerebral palsy". Wikipedia "Weightlessness": a penguin suit "contains sewn-in elastic bands to maintain a stretch load on antigravity muscles". Searched in every GameText: told nowhere. |
| 09 | 4 | LF | TECH_CRYONICS (live; until never) | A crew that sleeps to Mars | pop >= 14 | Give the sleep researchers a ward of their own. (+1 health) | future crews of long voyages, after the torpor-habitat studies for NASA (2013, 2016) | NASA NIAC pages (fetched, report fetch_057 item 5): "Torpor Inducing Transfer Habitat for Human Stasis to Mars", Phase I 2013 (crew habitat mass "5-7 mt ... compared to 20-50 mt"), Phase II 2016 ("non-cryonic torpor sleep states", "prolonged hypothermia"). Not stated (not confirmed): intravenous feeding, the medical use of cooling after cardiac arrest, a waking crewmate, the galley and gym. |
| 09 | 5 | LA | TECH_HZ_EXTRATERRESTRIAL_SUBMERSIBLES (plan; until never) | A submarine for a sea of methane | pop >= 14 | Give the sea scientists a share of the honours. (free Scientist) | future engineers, after the Titan submarine study for NASA (2014) | NASA, "Titan Submarine: Exploring the Depths of Kraken" (14 June 2014, NIAC, Oleson, Glenn Research Center; fetched, report fetch_057 item 4): a fully autonomous submarine for Kraken Mare, "sprawling over some 1000 km, with depths estimated at 300 m"; Wikipedia "Titan Submarine": NIAC Phase I 2014, Kraken or Ligeia Mare. Kraken Mare is a sea of liquid hydrocarbons, chiefly methane and ethane (live pack text FB5 Kraken Mare Port). Not stated (not confirmed): mission length, carrier, direct-to-Earth link, sea temperature. |
| 10 | 4 | RR | TECH_FUSION_SPACECRAFT (live; until never) | Robots that mend the starship | pop >= 14 | Give the engineers who built the wardens a workshop. (free Engineer) | future engineers, after the Project Daedalus study (1973-1978) | Wikipedia "Project Daedalus" (fetched, report fetch_055 item 20): a study of the British Interplanetary Society, 1973-1978, for an uncrewed fusion rocket to fly to Barnard's Star in about 50 years; it would carry "a number of robot wardens" for repairs during the flight. Not stated (not confirmed): the number and mass of the wardens. The live wonder Project Daedalus (AO) describes the engine and the flight, not the wardens. |
| 10 | 5 | LB | TECH_HZ_INTERSTELLAR_LASER_LINKS (live; until never) | A beacon of one colour | pop >= 14 | Fire the first flash at a festival of the whole city. (6 festival turns) | future signal engineers, after the proposal of Robert Schwartz and Charles Townes (1961) | Wikipedia "Search for extraterrestrial intelligence" (Optical SETI section, fetched, reports fetch_055 item 19 and fetch_057 item 6): Robert Schwartz and Charles Townes, "Interstellar and Interplanetary Communication by Optical Masers", Nature, 1961. Townes as a co-inventor of the maser and laser is standard history (Nobel prize 1964). Not stated (not confirmed or contradicted): that a laser would outshine the Sun; nanosecond pulses. A laser beam spreads far less than a radio beam from a dish of the same size (shorter wavelength) - textbook optics. |

## 3. Choices and numbers

One choice per story, no cost of any kind, no culture. Gold choices stay inside round 8's era envelope (ZD's
`GOLD_GAIN_MAX`: Ancient 120, Classical 250, Medieval 350, Renaissance 1000, Industrial 1800, Atomic 2500,
Information 5000, Nanotech 8000, Transhuman and Stellar 12000; iGold + iRandomGold, `bGameSpeedScale` 1). The others:
festival turns 4-6 (`iHappyTurns`), permanent +1 health or +1 happiness (`iHealth` / `iHappy`, city), or one free
live specialist (Scientist, Engineer). Per era the two rewards differ in kind. `iAIValue` 1 as round 8.

Live technologies used where the thread has no technology of the era (decision 11), all at live column 25 or later
(`weave\grid_after.tsv` x_old, checked by the generator and by `verify_ec.py`): TECH_CANDLE_MAKING (27, Ancient),
TECH_CUISINE (29, Ancient), TECH_SIEGE_WARFARE (37, Classical), TECH_FUSION_SPACECRAFT and
TECH_HZ_INTERSTELLAR_LASER_LINKS (Stellar, live round-8 pack technology; EA's Bazaar story uses the same technology -
two stories on one technology in different ranks do not collide).

## 4. Fact check (`_work`-free: the two helper reports are in `content\r11\research\factfetch\`)

Two page-fetch helper calls: `fetch_055_a9eab53085.md` (all twenty subjects) and `fetch_057_a2416b4ff4.md` (seven
items the first could not settle). Every claim the popups make is in the source column above; what the helpers could
NOT confirm was taken out of the texts:

- Mari: the letter about washing the ice and the use of the ice at Mari (only the tablet's words are told).
- Polybius: no festival name (the source says only "his procession").
- Gemma Frisius: no place of observation.
- Papin: John Evelyn's "bones as soft as cheese" supper of 12 April 1682 could not be found on any fetched page;
  the story was rewritten around the confirmed digester with its safety valve (1679). "In London" is standard
  history but not quoted by a helper - VERIFY.
- Nansen: the words are the page's ("You are Nansen, aren't you?" - "Yes, I am Nansen"), told without quotation marks.
- Mariner 4: no place (Pasadena), pastels not crayons.
- Feynman: the paper (International Journal of Theoretical Physics 21, 1982) is confirmed; the closing words are
  paraphrased, not quoted (the helper saw them only in a summary of Wikiquote) - the reviewer may verify and quote.
  The 1981 conference was not confirmed, so the popup names the printed lecture only.
- Gene drive: no "eaten alive" and no caged-insect claim; the 2022 model figures (256 mice, 200,000, about 25
  years) are the Gene drive page's.
- Space exercise: no vacuum cylinders / seatless cycle; the figures are the page's (1-1.5 percent a month, at
  least two hours a day).
- Titan submarine: only the NASA page's facts (Kraken Mare about 1,000 km, depths about 300 m, fully autonomous,
  2014); no mission length, carrier, link or temperature.
- Laser beacon: no "outshines the Sun" (the SETI page reports the Cyclops study found that too difficult) and no
  nanosecond pulses; only the textbook point that a laser beam spreads less than a radio beam.
- Daedalus: "robot wardens" without number or mass.
- Quesnay: the zigzag between farmers, landlords and craftsmen is the Tableau's well-known form (not quoted by a
  helper).

Episode checks against the pack (every GameText of the installed game and of `staging`, encyclopedia texts
included): none of the twenty episodes is told elsewhere. Overlaps that remain and why they are accepted: the
Bathysphere, Excelsior and Polar texts of RQ do not tell the bolt or Cape Flora; RV's Camera Obscura text says only
that astronomers watched eclipses through pinholes (no Frisius, no 1544); AO's wonder Project Daedalus describes the
engine and flight, not the wardens; LA's Titan Submarine unit / Kraken Mare Survey Station and BL's Torpor Research
Laboratory describe the same proposals as buildings and units - the vignettes are scenes, not the history again.

## 5. Checks (last runs)

- `python HZ\tools\names_r11.py --batch EC`: 0 clashes.
- `python HZ\tools\validate_r11.py HZ\staging\EC`: ERRORS 0, WARNINGS 10 (R11-K1: ten thread technologies are only
  in the draft so far). The validator did not object to the pacer name `hzGrandeurStoryTurn` (batch LG has started
  staging; nothing to accept).
- `python _work\gen_ec.py`: self-check OK (20 stories, bodies 75-90 words).
- `python _work\verify_ec.py`: OK (two per era with ranks 4 and 5, two per thread, one costless choice each, no
  forbidden tag, obsolete gateways, text keys, art rows, pacing rows, cut-off).

## 6. Doubts and open items

- Ten technologies are still draft-only; when the plan places them in another era, re-run `gen_ec.py`: the Type's
  era number follows, but the "two per era" rule may then break - the verifier will say which era.
- TECH_HZ_BARBERING carries Charlemagne's swims (bathing as care of the body; the Mirror's Barbers' Bathhouse sits
  on the same technology).
- Feast of Lamps uses the live TECH_CANDLE_MAKING (Ancient, column 27) - the Beacon thread starts in the
  Renaissance.

## 7. Ideas for other batches

- Franklin's four-paned street lamp for Philadelphia (Autobiography) - a Beacon story or pedia line not yet told.
- Phantasmagoria (Robertson, Paris 1790s) and Nollet's chain of monks (electric shock, c. 1746) - not told anywhere.
- The Writer (Jaquet-Droz) is RR's wonder; the Nysa automaton of Ptolemy II's procession is already in ZG.
- John Evelyn's "philosophical supper" (1682) if a reviewer can confirm it from a copy of the diary.

## Review (r11-rev-m2, 2026-11-28) - details in `_work\review_EC.md`

- On the FINAL plan: Digital Imaging moved to Atomic (Mariner 4 moves to the Screen's TECH_HZ_VOLUMETRIC_CAPTURE),
  Gene Drives to Transhuman (live TECH_HZ_DE_EXTINCTION), Induced Torpor was dropped (live TECH_CRYONICS).
- REPLACED: the Two Hours a Day vignette (it repeated LM's Microgravity Fitness text) by the Soviet Penguin Suit
  (`EVENTTRIGGER_HZ_EC_E08_SUIT_THAT_PULLS`).
- VERIFY items resolved: Papin in London 1679 (Wikipedia Denis Papin); Feynman's closing words (Wikiquote; the popup
  paraphrases faithfully); Oxford 30 June 1860 (Wikipedia 1860 Oxford evolution debate body, Samuel Wilberforce).
- Taken out as unconfirmed: the torpor crew's waking crewmate, galley and gym; Daedalus' orders by radio.
