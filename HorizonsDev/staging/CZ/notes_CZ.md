# Batch CZ - "the Beast" (people and animals), round 8 "Crescendo"

STATUS 2026-11-15: complete as briefed. Coordinator: the three re-homes are accepted in principle (still proposals
until the round-8 re-home tool confirms them); the worker-speed effect on Draught Animals stays. Reviewer:
`r8-rev-threads-4`. `validate_r8.py HZ\staging\CZ`: ERRORS 0, WARNINGS 0. `_work\verify_cz.py`:
0 problems. `names_r8.py --batch CZ --mine CZ`: 0 clashes. Author: agent r8-cz. Nothing outside `HZ\staging\CZ` was
written; the game was not started.

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cz.py`; the batch's own
rules are checked by `_work\verify_cz.py` (reads the generated files). Read-only helpers: `_work\look_cz.py` (prints
live XML entries by Type, comments blanked), `_work\eff_cz.py` (one-line effect summaries for envelope checks).

    python HZ\staging\CZ\_work\gen_cz.py
    python HZ\staging\CZ\_work\verify_cz.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CZ"

The generator reads `TECH_PLAN_R8.tsv` at run time (cost_col, names, order). While I wrote, the plan moved Assisted
Migration (x 145 -> 146, cost_col 118 -> 119, prerequisite Gaia Ecology -> Thermal Negation); its two buildings now cost
6905. Re-run the generator if the plan changes again.

## Technologies (plan rows; texts in the GameText file)

| tech | era, cost col | advisor | flavours | effect | leads to (named in pedia and strategy) |
|---|---|---|---|---|---|
| Honey Hunting | Pre, 4 | growth | growth 5, culture 2 | `bGoodyTech:1` | Adhesives |
| Draught Animals | Anc, 21 | growth | production 5, growth 4, gold 2 | `iWorkerSpeedModifier:5` (oxen and donkeys haul) | Plough, Piracy |
| Menageries | Anc, 31 | culture | culture 5, growth 2, gold 2 | - | Diplomacy, Weather Lore |
| Zoological Gardens | Ren, 60 | science | science 5, culture 4, growth 2 | - | Marine Biology |
| Ethology | Ato, 85 | science | science 7, growth 2, culture 2 | - | Ecological Engineering (+ Gene Banks, CG) |
| Rewilding | Inf, 88 | growth | growth 5, culture 3, science 3 | - | Industrial Ecology |
| Assisted Migration | Tra, 119 | growth | growth 6, science 4 | - | Astroecology |

Two effects in seven (cap: a third = 2). Two plan links are weak and the pedias say only what is defensible: Draught
Animals -> Piracy (pack trains filled the harbours' ships that raiders hunted) and Menageries -> Weather Lore (people
who lived with animals read weather in their behaviour). Ethology hangs from Astrobiology in the plan; the pedia does not
invent a link to it.

## What I made (cost = house table at the technology's cost_col; Earth hurry 100, space 10000)

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Honey Hunters' Camp | REG | Honey Hunting | 25 | +1 food, +1 happiness | forest or jungle in reach |
| Cuevas de la Arana | WW | Honey Hunting | 150 | +2 culture (doubles), every Honey Hunters' Camp +1 culture, Great Artist 1, tourism 2 | Honey Hunters' Camp |
| Ox Wagon Yard | REG | Draught Animals | 125 | +2 production, +10 percent production of `UNITCOMBAT_MOTILITY_ANIMAL_DRAWN` units; obsolete at Motorized Transportation | Wheelwright or Carriage Builder (its replacement) |
| Shepherd's Fold | REG | Draught Animals | 125 | +1 food, +1 gold | Sheep in reach (`PrereqVicinityBonuses`) |
| Royal Hunting Park | REG | Menageries | 200 | +1 happiness, +2 culture, +2 XP mounted and hunter units | - |
| Tower Menagerie | WW | Menageries | 1200 | +3 culture (doubles), +1 happiness, +1 happy in every city with a Royal Hunting Park (player-wide), Great Statesman 2, tourism 4 | pop 5; Royal Hunting Park, Governor's Menagerie or Zoo |
| Zoological Station | REG | Zoological Gardens | 580 | +4 research, 1 Scientist slot, education 3 | coastal (`bWater`) |
| Zoological Society of London (`BUILDING_HZ_CAPSTONE_BEAST`) | NW capstone | Zoological Gardens | 1160 | every Zoological Station +2 research, every Royal Hunting Park +1 culture; +3 research, +2 culture, education 10, Great Scientist 1; Tradition of the Beast | 2 Zoological Stations + 3 Royal Hunting Parks in the empire (neither obsoletes) |
| Tiergarten Schoenbrunn | WW | Zoological Gardens | 3480 | +4 culture (doubles), +2 happiness, every Zoo +1 culture, Great Scientist 2, tourism 6 | pop 8, Zoo |
| Ethology Field Station | REG | Ethology | 1685 | +4 research, +2 culture, education 5 | Ranger Station, Zoo or Zoological Station |
| Gombe Stream Research Centre | WW | Ethology | 10110 | +10 percent research, +3 culture (doubles), every Ethology Field Station +2 research, Great Scientist 2, education 10, tourism 3 | pop 10, Ethology Field Station |
| Reintroduction Centre | REG | Rewilding | 1925 | +2 health, +1 happiness, +3 culture, air and water pollution -25, tourism 3 | Ranger Station, State Park, National Park or Wildlife Corridor (round 7, live) |
| Faunal Translocation Station | REG space (Mars, Moon) | Assisted Migration | 6905 | +1 food on every worked TERRAIN_GREEN_MARS / TERRAIN_GREEN_MOON plot, +10 research, 1 Scientist slot, +2 happiness | none (any Martian or lunar city) |
| Martian Grazing Range | REG space (Mars) | Assisted Migration | 6905 | +1 commerce on every worked green Mars plot, +2 health, +2 happiness, +10 culture | green Mars in reach + Faunal Translocation Station |

Quotas (guide 4.1, T = 7): ordinary 9 (at least one per technology: 1/2/1/1/1/1/2), World Wonders 4, National Wonder 1
(the capstone; the thread's famous institution IS the capstone), units 0. Space buildings on the Transhuman technology: 2
(guide 4.4).

Capstone (guide 4.3): National Wonder, `bNeverCapture`, no ObsoleteTech, no replacement, on the 4th of 7 technologies;
`FreePromoTypes` = exactly `PROMOTION_HZ_TRADITION_BEAST` (batch NT; qualifying units per `staging\NT\traditions_NT.tsv`:
mounted, hunters, recon, explorers - +15 percent against animals) behind `USE_TRADITION = True`, placed immediately before
`MapCategoryTypes` as the guide asks. `PrereqAmountBuildings` counts scale with map size (not forced off, as round 7's
capstones). Not a station of any destiny (the Garden's station 1 needs GROVE and CLOUD); the Chronicle counts it.

Envelope checks (`eff_cz.py`): ordinary buildings against Hunting Instructions, Dance Hut, Butchery (col 4-5); Granary,
Potter's Hut, Wheelwright, Farm - Animal (Oxen) (21-25); Meeting Hall, Royal Monument, Cloud Observer's Hut (31); Zoo,
Petting Zoo, Animal Shelter (58); Astrobiology Lab, Robotics Lab (85); Stem Cell Lab, Science Symposium, Convention
Centre, Ranger Station / State Park (88); space: Low-Gravity Menagerie, round-8 batch WT's Biocrust Inoculum Works. Wonders
against PC Pedra Furada, Great Bath of Mohenjo-daro, Terracotta Army, Abu Simbel, International Dog Show, Statue of
Liberty, National Zoo, Skylab, round 7's Teddington Caesium Clock. Where unsure I stayed at or below the comparison.

Decisions:
* Live animals only: no unit or bonus of another batch (batch WA) is named; the only animals in XML are the live
  `BONUS_SHEEP`, the live unit combats MOUNTED / HUNTER / MOTILITY_ANIMAL_DRAWN. No new animal units.
* Ownership (guide 4.6): zoos, reserves, menageries, hunting parks are CZ. Avoided: breeding of livestock (round 7 TF -
  Pedigree Stock Farm etc.), conservation biology (TB - Red List, Wildlife Corridor, Seed Bank, Acclimatization Garden
  exists), gene banks / Frozen Zoo (CG), caravans (Caravan Post, Caravanserai exist), horse racing / studs for racing
  (CA), remounts (CR), guide dogs (CN, G27), wildlife film (CS). G05 (herders) -> Shepherd's Fold; G21 (falconry,
  kennels, studs) only touched through the Royal Hunting Park: Falconer, Falconry School, Dog Kennels and Hawking Hut
  exist, so a mews or kennel building would repeat them.
* Not re-homed: the Zoo (proxy check RISKY: 7 stranded dependants, 184 subdued animals join it) - the thread builds next
  to it instead (Schoenbrunn needs a Zoo; the Field Station accepts one); Martian Zoo, Interstellar Zoo (off-map,
  Milky Way), Low-Gravity Menagerie (fantasy tech) - none of them is assisted migration.
* The Assisted Migration buildings follow WT's pattern (`TerrainYieldChanges` on the green terrains; `PrereqOrTerrain`
  construction-only) and use no WT or DG Type. The station needs no green land, so it is useful in domes from Assisted
  Migration on and pays more as Planetary Terraforming turns plots green.

## Re-home proposals (`rehome_CZ.tsv`)

`tools\rehome_check.py` does not know round-8 technologies: every `TECH_HZ_*` of my thread answers "not a technology of
the game or of the round-7 plan ... VERDICT: cannot be answered" (exit 3). A tool limit, reported here for `main`. I ran
each row against a LIVE technology with the same cost column as a proxy (the tool measures in cost columns):

| type | old | new | proxy run | verdict |
|---|---|---|---|---|
| BUILDING_FARM_ANIMAL_OXEN "Farm - Animal (Oxen)" | Trade (25) | Draught Animals (21) | TECH_POTTERY (21) | SAFE-EARLIER, nothing stranded |
| BUILDING_GOVERNORS_MENAGERIE "Unit Reward - Governor's Menagerie" | Monarchy (31) | Menageries (31) | TECH_LINGUISTICS (31) | SAFE-SAME, nothing stranded; but Menageries also needs Falconry, so in research order it can come later than today; a ConstructCondition of BUILDING_ENCLOSURE_BIRD names it (not stranded) |
| BUILDING_REWILDERNESS "Rewilderness" | Gaia Ecology (116) | Rewilding (88) | TECH_CLONING (88) | SAFE-EARLIER; it still waits for BUILDING_CHEMOSYNTHESIS_PLANT_FARM (column 106) |

## Quotations (each checked against a primary text or a cited edition)

* Honey Hunting - "And his meat was locusts and wild honey." Matthew 3:4, KJV; biblegateway.com (KJV).
* Draught Animals - "Where no oxen are, the crib is clean: but much increase is by the strength of the ox." Proverbs 14:4,
  KJV; biblegateway.com.
* Menageries - "Once in three years came the navy of Tharshish, bringing gold, and silver, ivory, and apes, and
  peacocks." 1 Kings 10:22, KJV (the verse begins "For the king had at sea a navy of Tharshish with the navy of Hiram:");
  biblegateway.com. (Mencius 1A2, King Hui at his deer park, was my first choice; ctext.org refuses automated reading
  and Wikisource had no page, so it was dropped.)
* Zoological Gardens - Darwin to Susan Darwin, [1 April 1838], Darwin Correspondence Project DCP-LETT-407: "the keeper
  showed her an apple, but would not give it her, whereupon she threw herself on her back, kicked & cried, precisely
  like a naughty child." The manuscript's "&" is written "and" (no "&" allowed in game text); first letter capitalised.
* Ethology - Nobel Prize in Physiology or Medicine 1973, motivation "for their discoveries concerning organization and
  elicitation of individual and social behaviour patterns" (as listed in en.wikipedia "List of Nobel laureates in
  Physiology or Medicine"; nobelprize.org refused the fetch, 403). An epigraph from a primary document, as the guide
  allows.
* Rewilding - Aldo Leopold, A Sand County Almanac (1949), "Thinking Like a Mountain": "I now suspect that just as a deer
  herd lives in mortal fear of its wolves, so does a mountain live in mortal fear of its deer." (en.wikiquote "Aldo
  Leopold", sourced to pp. 130-133).
* Assisted Migration - Darwin, On the Origin of Species (1859, 1st ed.), ch. VI "Difficulties on Theory": "The endemic
  productions of New Zealand, for instance, are perfect one compared with another; but they are now rapidly yielding
  before the advancing legions of plants and animals introduced from Europe." Verified verbatim in Project Gutenberg
  ebook 1228 (downloaded and searched).

## Sources of the facts (read 2026-11-15)

The session's web-search budget was used up when I started; every fact below was checked by fetching the page directly.
* English Wikipedia: Cuevas de la Arana (Bicorp, river Escalona, figure on lianas, about 8,000 years, found by Jaume Gari
  i Poch, World Heritage "Rock art of the Iberian Mediterranean Basin"); Honey hunting (smoke, Gurung twice a year, Apis
  laboriosa, rope ladders, mawals and tigers, Zeidler, nest holes about six metres up); Secondary products revolution
  (Sherratt 1981; Near East 4th millennium, Europe by the start of the 3rd; traction, milk, wool, riding, pack);
  Bronocice pot (mid-4th millennium BC, four-wheeled wagon with shaft; Uruk pictographs contemporary); Donkey
  (domesticated in Africa 5,000-7,000 years ago, Nubia); Old Assyrian period (about 1,000 km Assur-Kanesh, six weeks,
  donkey caravans); Kultepe (over 22,000 tablets - not used in the end); Mesta (1273 charter, 1.7-3.5 million sheep a year
  in the 16th century, dissolved 5 Nov 1836, wool export); Transhumance (Polish St Wojciech's Day to Michaelmas, Bakhtiari
  into the mid-20th century, prehistoric); Lion Hunt of Ashurbanipal (c. 645-635 BC, Nineveh, crates, Ashurnasirpal II's
  15 lions and 50 cubs caged and bred); Ptolemy II Philadelphus (Ptolemaia procession, 270s BC, the animal list);
  Menagerie (Abul-Abbas at Aachen 1 July 802; Tower menagerie gifts); Tower of London (lion keepers paid 1210-1212,
  leopards c. 1235, polar bear 1252 fishing on a chain, elephant died 1258, three half-pence or a cat or dog, Wellington,
  1831 and 1835); Zoological Society of London (April 1826, Raffles, Davy, Jardin des Plantes model, "interest and amuse
  the public", charter 1829, gardens 1828 / public 1847, Tower menagerie 1831, Proceedings 1830 -> Journal of Zoology,
  Whipsnade 1931 "first open zoological park", Institute of Zoology 1960-61); Tiergarten Schonbrunn (Francis Stephen,
  Jadot 1745, opened to guests summer 1752, pavilion 1759, elephant 1770, giraffe 1828, 1906 birth, 17 ha, 2 million
  visitors, oldest still operating); Stazione Zoologica Anton Dohrn (1872, bench system, more than fifty tables a year by
  1909, journals, specimens, aquarium, German government, Huxley, Darwin; Balfour, Lankester, Weismann, Just, Morgan);
  Przewalski's horse (last wild 1969, eleven founders, 16 released in Mongolia 1992); Ethology (1930s founders, Nobel
  1973); Konrad Lorenz (Der Kumpan in der Umwelt des Vogels 1935, imprinting, greylag geese); Jane Goodall (Gombe 14 July
  1960, no degree, Leakey's funding, David Greybeard termite fishing, Leakey's "redefine tool" reply, hunting monkeys, war
  of 1974-1978, died 1 October 2025); Gombe Stream National Park (Lake Tanganyika, research centre 1967); Rewilding
  (term in print 1990, Soule and Noss 1998, cores corridors carnivores, Oostvaardersplassen 1980s and its starvations,
  Knepp 2001 - not used); History of wolves in Yellowstone (last killed 1926, 14 wolves from near Hinton, Alberta, January
  1995, Lamar Valley pens, released March 1995, 17 more in 1996, elk decline, willow and aspen, beaver colonies 1 -> 9);
  Arabian oryx (extinct in the wild by 1972, Phoenix Zoo and FFPS herd 1962, Oman from 1980, vulnerable 2011); Assisted
  migration (term 2004, McLachlan-Hellmann-Schwartz 2007, Hoegh-Guldberg 2008, Torreya Guardians 2004 and their North
  Carolina plantings, western swamp tortoise 2016, invasion risk); Pleistocene Park (Kolyma, horses, moose, reindeer,
  musk oxen, wisent, yaks; grazing turns tundra into grassland, trampled snow, albedo; mammoth steppe).
* Project Gutenberg: Origin of Species 1st ed. (ebook 1228); Xenophon, Anabasis, trans. Dakyns (ebook 1170), I.2 -
  Celaenae: "a palace and a large park full of wild beasts, which he used to hunt on horseback, whenever he wished to give
  himself or his horses exercise" (paraphrased in the Royal Hunting Park pedia; 401 BC is the year of the march).
* Darwin Correspondence Project (letter 407), biblegateway.com (three KJV verses).

## What I am unsure of

* Not separately fetched, kept because they are general knowledge and worded generally: beeswax and resin as an early
  hafting glue (Honey Hunting pedia; the Border Cave paper of 2012 could not be opened - pnas.org and PubMed refused);
  oxen pulling the trek wagons of southern Africa in the 19th century; Tinbergen's work with models and gull chicks; the
  Greek word paradeisoi for Persian parks; Plymouth and Woods Hole stations both opened in 1888; the Schoenbrunn
  enclosures "laid out around" the pavilion (the article says the pavilion is the historic centre). Removed because I
  could not verify: the Border Cave date, a Red Sea station, Mir quail, the number of Schoenbrunn enclosures, rock art of
  India and southern Africa.
* Draught Animals' `iWorkerSpeedModifier:5` - the whitelist allows it; the "plain meaning" (draught animals haul for
  workers) is arguable. Drop it if the reviewer prefers no effect.
* Balance: Honey Hunters' Camp (+1 food +1 happiness for 25 hammers, never obsolete) is generous for a Prehistoric
  building but gated on woods; the Royal Hunting Park has no gate. The capstone needs coastal cities (Zoological
  Stations); an empire without a coast cannot build it.
* Jane Goodall died on 1 October 2025 (Wikipedia); she is named in two texts and as a great person on that basis.
* Konrad Lorenz is named in the Ethology pedia for imprinting; I left him out of the great-people names (he joined the
  Nazi party in 1938 - Wikipedia).
