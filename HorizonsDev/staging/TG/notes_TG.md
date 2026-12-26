# Batch TG - "the Forge" (round 7 "Tapestry"): notes

Generator `_work\gen_tg.py` (one table set: TECHS/TT, SPEC/T/A, REHOME, GP, HINTS) writes every file of the batch;
checker `_work\verify_tg.py`. `_work\fill_quotes.py` was a one-off editor that put verified quotations into the
generator's table (kept for the record; running it again changes nothing). Re-run generator and checker after any
change; never hand-edit the generated files.

## What is in the batch

8 technologies (texts + `techs_TG.tsv`), 10 ordinary buildings, 4 World Wonders, 1 National Wonder (capstone),
no units, 4 re-home proposals, 12 great-people names, 2 hints, 28 art rows (8 technology icons, 15 building icons, 5 wonder splashes).

| technology | ordinary | wonders |
|---|---|---|
| Charcoal Burning (Anc, cc 23) | Coppice Wood (+ re-home Charcoal Burner) | - |
| Glazing (Anc, cc 25) | Faience Workshop (+ re-home Glaze Maker) | Imperial Kilns of Jingdezhen (AND Aesthetics) |
| Blast Furnace (Med, cc 43) | Water-Blown Furnace, Finery Forge | Iron Lion of Cangzhou |
| Coke Smelting (Ren, cc 59) | Coke Ovens | The Iron Bridge; NW Freiberg Mining Academy (capstone) |
| Vulcanization (Ind, cc 65) | Rubber Goods Works (AND Refining) (+ re-home Factory (Rubber)) | - |
| Aluminum Smelting (Ind, cc 65) | Electrolytic Refinery, Alumina Refinery (+ re-home Smelter (Aluminum)) | - |
| Rare Earth Processing (Inf, cc 87) | Rare Earth Separation Plant | Bayan Obo Mines |
| Programmable Matter (Tra, cc 114) | Catom Foundry | - |

## Decisions

* **Effects on technologies**: only Charcoal Burning carries one (`iFeatureProductionModifier:10`: the plain meaning
  of the craft is turning woodland into fuel). 1 of 8, inside the third.
* **Re-homes, and what I did NOT propose**: Charcoal Burner, Glaze Maker, Factory (Rubber) (it makes Vulcanized
  Rubber from rubber + sulphur: that is vulcanization), Smelter (Aluminum). Not proposed: Terracotta Workshop
  (terracotta is unglazed), Foundry (casting, not the blast furnace), Smelter (Steel) (crucible steel is its own live
  tech), Rubber Plant (makes synthetic rubber from chemicals, not vulcanization), Rare Earth Mineral Mine (mining,
  not separation chemistry; the tool says SAFE-LATER but the move would only delay it). Following the guide, no new
  building duplicates a re-homed subject: my Charcoal Burning building is the coppice that feeds the burner, my
  Glazing building is faience, my Aluminum Smelting buildings are the alumina refinery (the stage before the
  smelter) and the electrolytic copper refinery (electrometallurgy).
* **Wonders (4)**: Jingdezhen (Glazing), Iron Lion of Cangzhou (Blast Furnace), The Iron Bridge (Coke Smelting),
  Bayan Obo (Rare Earth Processing). Considered and left out to keep the quota: the Iron Pillar of Delhi (wrought,
  bloomery iron - it would have needed Iron Working as AND tech) and a Hall-Heroult potline (would duplicate the
  re-homed Smelter (Aluminum)).
* **Capstone**: Freiberg Mining Academy (Bergakademie Freiberg, 1765) on Coke Smelting (4th of 8). Requires 2 x
  Water-Blown Furnace and 1 x Coke Ovens in the empire (scaled by map size; neither obsoletes). It gives +1 research (review R7: was +2)
  to every Water-Blown Furnace, Finery Forge, Coke Ovens, Electrolytic Refinery, Alumina Refinery, Rare Earth
  Separation Plant and Catom Foundry the player owns (GlobalBuildingExtraCommerces), +4 research, education +10 and
  Great Scientist points in its city.
* **Obsolescence**: Coppice Wood obsoletes with TECH_HZ_COKE_SMELTING (coke replaced charcoal - the real story);
  Finery Forge with TECH_STEEL (wrought iron gave way to steel). Everything else stays.
* **Envelope** (live comparisons read with `content\r3\showb.py`): Ancient - Charcoal Burner, Glaze Maker, Brick
  Mason, Forge; Medieval - Smelter (Steel), Armourer, Foundry (x52); Renaissance - Cottage Industry (+15 percent),
  Ironworks NW; Industrial - Factory (Rubber), Cement Mill (+3P +2g), Rubber Plant; Information - Smart Grid,
  Factory (Electrolyte Cells); Transhuman - Self-Assembly Factory (+50P), Animamaterial Factory (+50P +20g +3r),
  Claytronic Tower. Wonders: Circus Maximus, Porcelain Tower, Six Harmonies Pagoda, Golden Spike, Brooklyn Bridge
  (HZ), ArXiv, Biosphere 2, Palm Islands.

## Bonus timing (TechCityTrade) - things the coordinator should know

* `BONUS_BAUXITE_ORE` and `BONUS_ALUMINUM_INGOTS` trade only from TECH_INDUSTRIALISM (old column 72); Aluminum
  Smelting is cost column 65. The Alumina Refinery (and the re-homed Smelter (Aluminum), which also needs Mine
  (Bauxite)) therefore wait for Industrialism; the Electrolytic Refinery (copper ingots, column 24) works at once, so
  the technology unlocks something usable immediately. Coordinator option (not mine to change): reveal / trade
  bauxite with TECH_HZ_ALUMINUM_SMELTING.
* `BONUS_VULCANIZED_RUBBER` trades from TECH_REFINING. My Rubber Goods Works therefore carries TECH_REFINING as an
  AND tech (same cost column 65). The re-homed Factory (Rubber) would produce the bonus before Refining with no
  effect until Refining. Coordinator option: move the bonus's TechReveal / TechCityTrade to TECH_HZ_VULCANIZATION.
* `BONUS_CLAYTRONIC_ATOMS` trades from TECH_ANIMAMATERIALS (116): the Catom Foundry's +10 percent with it starts
  then; the building's main yield does not depend on it.

## Bonus-technology proposals (coordinator's request, 2026-11-14)

`rehome_TG.tsv` now also holds, besides the four accepted building rows:
* three more SAFE-EARLIER building rows for the aluminium chain: Mine (Bauxite), National Smelter - Aluminum,
  Smith (Aluminum) (Industrialism -> Aluminum Smelting; `rehome_check.py` verdicts in the `why` column);
* ten bonus rows (kind `bonus-reveal` / `bonus-trade`, one of each per bonus): BONUS_BAUXITE_ORE,
  BONUS_ALUMINUM_INGOTS, BONUS_ALUMINUM_WARES (Industrialism -> Aluminum Smelting), BONUS_VULCANIZED_RUBBER
  (Refining -> Vulcanization). `verify_tg.py` checks that old_tech is the bonus's live TechReveal / TechCityTrade and
  that the move is earlier.
* BONUS_CLAYTRONIC_ATOMS (Animamaterials -> Programmable Matter), added after r7-tg's review: the Catom Foundry now
  MAKES one Claytronic Atoms (ExtraFreeBonuses) instead of +10 percent with them. If the rows are refused, its atoms
  count from Animamaterials; its own yield never depended on them.

`hz_validate.py` today reports 10 ERRORs on these bonus rows ("kind must be building or unit", "listed twice"): the tool
does not know the new kinds yet - not a content fault. If the bonus rows are dropped, every building still works as
written: the Rubber Goods Works carries Refining as an AND technology; the Alumina Refinery carries Industrialism as an AND technology
while the switch BAUXITE_ROWS_APPLIED is False; the Electrolytic Refinery gives Aluminum Smelting a building usable at once; the
technology strategy and hint no longer name Industrialism, so they are true either way.
## Validator / tool notes

* `hz_validate.py` run with a RELATIVE path (`python tools\hz_validate.py staging\TG`) reports every gp name and hint
  as "also in batch TG": `other_gp_names` / `check_hints` compare an absolute path with a relative one. With the
  absolute path the batch is clean. A tool fault, not a content one.

## Facts and sources

### Quotations (all checked 2026-11-14; wording as shown in the game)

| technology | quotation (author) | source |
|---|---|---|
| Charcoal Burning | "The best charcoal is made from the closest wood ... wherefore these are used in silver-mines for the first smelting of the ore." (Theophrastus) | Enquiry into Plants V.9, tr. Hort (Loeb 1916); https://en.wikisource.org/wiki/Enquiry_into_Plants/Volume_1/Chapter_75 - the ellipsis replaces "such as aria (holm-oak), oak, arbutus; for these are the most solid, so that they last longest and are the strongest;" |
| Glazing | "I was forced to burn the tables and the flooring of my house, to cause the melting of the second composition." (Bernard Palissy) | Discours admirables (1580), tr. Henry Morley, Palissy the Potter (1852) vol. II p. 223 - found and checked in the scan by reviewer r7-tg (replaces the Smiles passage used before). |
| Blast Furnace | "He invented a water-power reciprocator for the casting of agricultural implements ... Thus the people got great benefit for little labor." (Book of the Later Han) | Hou Hanshu, biography of Du Shi (AD 31), tr. Needham, SCC 4.2 p. 370; https://en.wikipedia.org/wiki/Du_Shi . Needham's "(iron)" left out; the ellipsis marks the sentence on push-bellows between the two. |
| Coke Smelting | "He not discouraged, had the coal coak'd into Cynder, as is done for drying Malt, and it then succeeded to his satisfaction." (Abiah Darby) | Abiah Darby's undated letter, usually dated about 1775 (T. S. Ashton); transcription quoted at https://unenumerated.blogspot.com/2006/01/letter-from-industrial-revolution.html (UMass Dartmouth copy). |
| Vulcanization | "He was surprised to find that the specimen, being carelessly brought in contact with a hot stove, charred like leather." (Charles Goodyear) | Gum-Elastic and Its Varieties (New Haven, 1853), wording from the scan of the 1853 printing (archive.org gumelasticitsva121853good), chosen by the coordinator; replaces the "sows and no one reaps" line. |
| Aluminum Smelting | "Dissolving alumina in a fused bath composed of the fluorides of aluminium and a metal more electropositive than aluminium, and then passing an electric current through the fused mass." (Charles Martin Hall) | Epigraph from a primary document: US patent 400,766, claim 1 (filed 9 July 1886, granted 2 April 1889); https://patents.google.com/patent/US400766A/en (OCR read; first letter capitalised). Jewett's famous "make a fortune" remark was rejected: it is a paraphrase of an anecdote first printed in 1955. |
| Rare Earth Processing | "These earths form a group to themselves; chemically, they are so much alike that it taxes the utmost skill of the chemist to effect even a partial separation ..." (William Crookes) | Genesis of the Elements, Royal Institution lecture 18 Feb 1887, Chemical News 55 no. 1422 (25 Feb 1887) p. 83; https://archive.org/details/s713id13691570/page/83/mode/1up . Said of the rare earths (strict fit, found by reviewer r7-tg); the sentence continues and is cut at the ellipsis. The earlier "These elements perplex us" line was about the elements in general and was replaced. |
| Programmable Matter | "The ultimate display would, of course, be a room within which the computer can control the existence of matter. A chair displayed in such a room would be good enough to sit in." (Ivan Sutherland) | The Ultimate Display, Proc. IFIP Congress 1965 pp. 506-508; https://worrydream.com/refs/Sutherland_1965_-_The_Ultimate_Display.pdf |

### Facts in the texts and their sources

Checked by a fact-checking agent and by me (the session's web-search budget ran out part way; the rest was read
directly from the pages below). Corrections made: faience/glazes "from about 4000 BC" (not the 5th millennium);
China's cast iron "from the 5th century BC" (blast furnaces proper are Han); Europe's furnaces "in Sweden and
elsewhere" in the 12th-13th centuries, spread in the 15th; Darby "a Quaker who had cast brass and iron pots in
Bristol" (not a brass founder); Coalbrookdale Newcomen cylinders from 1723, cast-iron rails from 1767; Iron Bridge
built 1777-79, opened 1 Jan 1781; Iron Lion figures and its name Zhenhai Hou ("Sea-Suppressing Howler", not "Lion
King"); Hancock filed 21 Nov 1843; Pembrey refinery "around 1870" (sources say 1869 or 1870); Gadolin "identified"
the earth later named yttria; Bayan Obo rare earths "in the 1930s"; Freiberg - claim that other schools were modelled
on it removed; the "dazzling" gloss of tjehenet removed (weak source); by-product coke ovens left undated.

* Charcoal / copper smelting by about 5000 BC: CONFIRMED by reviewer r7-tg - Wikipedia "Smelting": earliest evidence between 5500 and 5000 BC at Plocnik and Belovode, Serbia.
* Faience, Djoser tiles, Middle Kingdom hippos: https://en.wikipedia.org/wiki/Egyptian_faience , https://brooklynmuseum.org/objects/3366
* Glazing, Shang stoneware (13th c. BC), Ishtar Gate: https://en.wikipedia.org/wiki/Chinese_ceramics , https://en.wikipedia.org/wiki/Ishtar_Gate
* Blast furnace (China, Lapphyttan, spread in Europe): https://en.wikipedia.org/wiki/Blast_furnace ; Du Shi: https://en.wikipedia.org/wiki/Du_Shi
* Finery forge, Oregrund iron: https://en.wikipedia.org/wiki/Oregrounds_iron
* Coke, beehive ovens (2-3 days), heaps: https://en.wikipedia.org/wiki/Coke_(fuel) ; Darby: https://en.wikipedia.org/wiki/Abraham_Darby_I ; Coalbrookdale: https://en.wikipedia.org/wiki/Coalbrookdale
* Iron Bridge: https://en.wikipedia.org/wiki/The_Iron_Bridge
* Coppicing (cycles, species, decline, charcoal): https://en.wikipedia.org/wiki/Coppicing
* Vulcanization, Goodyear, Hancock, Brockedon, Dunlop: https://en.wikipedia.org/wiki/Charles_Goodyear , https://en.wikipedia.org/wiki/Thomas_Hancock_(inventor) , https://en.wikipedia.org/wiki/Vulcanization
* North British Rubber Co. (Norris and Parmelee, arrived January 1856 to work a Goodyear patent per Wikipedia 'Hunter Boot Ltd' citing Woodruff 1955; Canmore says Hancock's - the text now names no patent): https://canmore.org.uk/collection/677855 , https://www.scotsman.com/arts-and-culture/lost-edinburgh-birthplace-welly-boot-1527833
* Aluminium (Hall, Heroult, cryolite, prices, Napoleon III story, Washington Monument): https://en.wikipedia.org/wiki/Hall%E2%80%93H%C3%A9roult_process , https://en.wikipedia.org/wiki/History_of_aluminium , https://en.wikipedia.org/wiki/Charles_Martin_Hall
* Bayer process (Carl Josef Bayer 1887/88, red mud): https://en.wikipedia.org/wiki/Bayer_process ; Ajka 2010 (10 dead): https://en.wikipedia.org/wiki/Ajka_alumina_plant_accident
* Electrolytic copper refining (Elkington 1865, Pembrey, anode slime): https://onemine.org/documents/origins-of-electrorerefining-birth-of-the-technology-and-the-world-s-first-commercial-electrorefinery , https://en.wikipedia.org/wiki/Anode_slime
* Rare earths (Ytterby 1787, Spedding, Mountain Pass, NdFeB 1984, separation): https://en.wikipedia.org/wiki/Ytterby , https://en.wikipedia.org/wiki/Neodymium_magnet , https://en.wikipedia.org/wiki/Rare-earth_element
* Bayan Obo (1927 iron, rare earths 1930s, 45 percent of world output 2005, waste): https://en.wikipedia.org/wiki/Bayan_Obo_Mining_District , https://en.wikipedia.org/wiki/Baotou
* Iron Lion of Cangzhou: https://en.wikipedia.org/wiki/Iron_Lion_of_Cangzhou
* Jingdezhen (Jingde 1004, imperial kiln 1369, Gaoling, Yuan blue-and-white, d'Entrecolles 1712/1722): https://en.wikipedia.org/wiki/Jingdezhen , https://en.wikipedia.org/wiki/Jingdezhen_porcelain
* Freiberg (1765, Werner, Humboldt 1791-92, indium 1863, germanium 1886): https://en.wikipedia.org/wiki/Freiberg_University_of_Mining_and_Technology
* Programmable matter / claytronics (Toffoli and Margolus 1991; CMU 2002, Intel): https://en.wikipedia.org/wiki/Programmable_matter , https://en.wikipedia.org/wiki/Claytronics
* Great people (dates and deeds): Wikipedia biographies of each; Gadolin wording follows https://en.wikipedia.org/wiki/Ytterby . Charles Goodyear is NOT among them (batch QG already uses him); Bessemer and Dunlop are live names.

## Unsure

* **Bauxite timing** (above): the Alumina Refinery and the re-homed Smelter (Aluminum) wait for Industrialism; the
  coordinator may prefer to move bauxite's trade technology to TECH_HZ_ALUMINUM_SMELTING (not my file).
* **Factory (Rubber) re-home** produces Vulcanized Rubber that only counts from Refining, unless the bonus moves too.
* **Crookes quotation**: replaced by the strict-fit rare-earth sentence of the same lecture (review of r7-tg).
* **Hall quotation** is a patent claim - honest but dry; Jewett's anecdote was rejected as unverifiable wording.
* **Jingdezhen on Glazing + Aesthetics**: the imperial kilns are Ming (1369), far later than an Ancient technology;
  the AND tech Aesthetics (Porcelain) and the Porcelain Workshop gate keep it in the porcelain age, cost at column 38.
* **Bayan Obo as a "wonder"**: real, the largest rare-earth deposit, but a polluting mine; the text says so plainly,
  and the building's effects carry heavy pollution and -2 health.
* **Freiberg capstone strength**: +1 research on seven building types (the round-7 review halved it from +2) empire-wide; with many furnaces this can add up
  (Guild (Blacksmiths) gives +5 gold per forge for comparison). Easy to tune in `gen_tg.py`.

## Review by r7-tg (2026-11-14) - applied

Applied with `_work\fix_review.py`: Palissy furniture quotation (Morley 1852), ellipsis in the Du Shi quotation, strict-fit Crookes sentence, no patent named for the North British Rubber Company. Left to the coordinator: Water-Blown Furnace on iron ore with a river gate instead of iron ingots, and the furnace / Coke Ovens production percentages against Forge (+15), Foundry (+25) and Cottage Industry (+15).

## Review by r7-tg, part 2 (2026-11-14) - applied with `_work\fix_review2.py`

* **Bauxite switch** `BAUXITE_ROWS_APPLIED` at the top of `gen_tg.py` stands at **False** (rows not yet accepted): the Alumina Refinery carries TECH_INDUSTRIALISM as an AND technology, iCost 950 (cost column 72), so its wait is stated, not hidden in a resource, and nothing of the batch is dead if the bauxite rows are refused. If the coordinator applies the BONUS_BAUXITE_ORE rows, set it True and re-run: AND tech gone, iCost 710.
* Catom Foundry makes Claytronic Atoms; two BONUS_CLAYTRONIC_ATOMS rows added to `rehome_TG.tsv`.
* Glazing pedia: true glass "first made in Mesopotamia or Syria" (Wikipedia, History of glass: coastal north Syria, Mesopotamia or Egypt, mid-third millennium BC).
* The reviewer re-read the 23 texts against the raw pages and found them in agreement (list in its message to team-lead).

## Coordinator's decisions (2026-11-14) - applied with `_work\fix_lead.py`

* Vulcanization quotation: Goodyear's hot-stove sentence (1853 printing).
* Water-Blown Furnace needs BONUS_IRON_ORE (trade from Iron Working) and a river (`bRiver` 1, as the live Watermill); its strategy says so, and the Iron Lion of Cangzhou and the Freiberg Mining Academy strategies say they therefore need river cities. The Finery Forge (furnace in the city) follows.
* Production: Water-Blown Furnace +5 percent (was +10); Coke Ovens +5 percent and +5 with iron ingots (was +10 / +10); texts adjusted.
* Claytronic atoms accepted as built. `BAUXITE_ROWS_APPLIED` stays False; all bonus rows wait for the tools engineer.
* No art row changed (the furnace's icon already shows a water wheel).

## All rows ACCEPTED (coordinator, 2026-11-14) - applied with `_work\fix_accepted.py`

* The tools engineer found a module merge entry on a live bonus SAFE; all seven building rows and all ten bonus rows are accepted. The bonus rows now carry tool verdicts (bauxite ore, aluminum ingots / wares, claytronic atoms SAFE-EARLIER; vulcanized rubber SAFE-SAME); the validator knows the two kinds and reports 0 errors.
* `BAUXITE_ROWS_APPLIED = True`: the Alumina Refinery has no Industrialism requirement, iCost 710.
* Rubber Goods Works: the AND technology Refining was only the hedge for the vulcanized-rubber timing, so it is DROPPED (cost column unchanged, 65).
* Texts state the applied case: Aluminum Smelting reveals bauxite and brings the whole aluminium chain at once (technology strategy, Alumina Refinery strategy, hint 2); the Factory (Rubber) makes vulcanized rubber from Vulcanization on; the Catom Foundry's atoms count from Programmable Matter.
* `verify_tg.py` now reads the accepted bonus rows as the bonuses' technologies and checks that every bonus row carries a SAFE verdict.
* The earlier sections on bonus timing and the switch describe the state before acceptance and are kept as history.
