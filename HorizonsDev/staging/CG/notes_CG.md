# Batch CG - "the Grove" (horticulture and designed landscapes), round 8 "Crescendo"

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cg.py`; the batch's own
rules are checked by `_work\verify_cg.py`. Re-run after any change:

    python HZ\staging\CG\_work\gen_cg.py            (add --words for the length of every pedia and quote)
    python HZ\staging\CG\_work\verify_cg.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CG"

State (2026-11-15): verify_cg `15 buildings (NW 2, REG 9, WW 4; 2 for space cities), 7 technologies, 0 problems`;
validate_r8 `ERRORS: 0 WARNINGS: 0`; `names_r8.py --batch CG --mine CG`: 0 clashes.

## Technologies (plan rows; texts in the GameText file)

| tech | era | cost col | advisor | flavours | effect |
|---|---|---|---|---|---|
| Paradise Gardens | Classical | 38 | culture | culture 5, growth 3, gold 1 | `bGoodyTech:1` |
| Glasshouses | Renaissance | 54 | growth | growth 5, science 3, culture 2 | - |
| Landscape Gardens | Renaissance | 54 | culture | culture 6, gold 2, growth 2 | - |
| Silviculture | Renaissance | 55 | economy | production 5, growth 3, gold 2 | - |
| Public Parks | Industrial | 70 | growth | growth 5, culture 4, gold 1 | `iHealth:1` (parks as the health of the crowded town) |
| Gene Banks | Atomic | 85 | science | science 6, growth 4 | - |
| Ecopoiesis | Transhuman | 118 | science | science 6, growth 5 | - |

Two effects in seven (cap: a third). Each pedia names the non-pack technology it leads to (Floristry, Hydroponics,
Wildlife Conservation, New Urbanism, Novo Paleontology, Astroecology). Following DECISIONS_R8 6 the texts do not depend on
which technology the tree draws the arrow from (only Ecopoiesis says it "grows out of the closed ecosystems of habitats").

## Buildings

Costs: the house table at each technology's cost_col (x1 / x2 / x6); Earth `iHurryCostModifier` 100, space 10000.

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Chahar Bagh | REG | Paradise Gardens | 261 | +1 happy, +1 health, +2 culture | fresh water; never obsolete |
| Gardens of Pasargadae | WW | Paradise Gardens | 1566 | +1 happy, +3 culture (doubles), +1 happy in every city with a Chahar Bagh, Great Artist 2, tourism 4 | pop 4, Chahar Bagh |
| Orangery | REG | Glasshouses | 455 | +1 happy, +1 gold, +1 culture; +1 health with Lemons, +1 happy with Bananas | Glassware (Glass Blowing, col 31); never obsolete |
| Scholar's Garden | REG | Landscape Gardens | 455 | +1 research, +2 culture, education 3 | Library |
| Stowe Gardens | WW | Landscape Gardens | 2730 | +2 happy, +5 culture (doubles), Great Statesman 2, tourism 10 | pop 6; Scholar's Garden, Castle Garden or City Park |
| Forester's Lodge | REG | Silviculture | 475 | +2 production, +1 health, +1 production with Prime Timber, air pollution -5 | forest, ancient or young forest in the city's reach (`PrereqOrFeature`, `CvCity.cpp` 20296-20330: a plot of the city with the feature, owned, or neutral when Strict Vicinity is off) |
| Tharandt Forest Academy | NW | Silviculture | 950 | +3 research, 1 Scientist slot, every Forester's Lodge +1 research, education 10, Great Scientist 1 | pop 5, Forester's Lodge |
| Allotment Gardens | REG | Public Parks | 870 | +2 food, +1 health, +1 happy | Community Garden (never obsolete, never replaced); never obsolete |
| Parks Department | REG | Public Parks | 870 | +2 health, +1 happy, +1 culture, -1 gold, air pollution -10 | City Park |
| Central Park | WW | Public Parks | 5220 | +3 happy, +3 health, +6 culture (doubles), +1 happy in every city with a City Park, Great Engineer 2, tourism 10, air pollution -10 | pop 12, City Park |
| Royal Horticultural Society (capstone, `BUILDING_HZ_CAPSTONE_GROVE`) | NW | Public Parks | 1740 | every Orangery +1 research +1 culture, every Chahar Bagh +1 culture, every Allotment Gardens +1 gold; +3 culture, education 10, Great Artist 1; Tradition of the Grove | 3 Orangeries, 2 Chahar Baghs, 2 Allotment Gardens in the empire (scaled by map size; all three never obsolete) |
| Field Genebank | REG | Gene Banks | 1685 | -2 gold, +3 research, +1 food, 1 Scientist slot, +1 health each with Potatoes and Bananas | University or Laboratory |
| Vavilov Institute | WW | Gene Banks | 10110 | +8 research, 2 Scientist slots, +1 health in every city (`iGlobalHealth`), every Field Genebank +2 research, Great Scientist 2, education 10 | pop 10, Field Genebank |
| Ecopoiesis Test Beds | REG space (Mars) | Ecopoiesis | 6655 | +10 research, +2 health, +5 percent food | Space Colony - Martian |
| Pioneer Strain Library | REG space (all seven Sol categories) | Ecopoiesis | 6655 | +12 research, +1 health, 1 Scientist slot, education 3 | - |

Quotas (guide 4.1, T = 7): 9 ordinary (one or more for every technology), 4 World Wonders, 2 National Wonders (the
capstone and the Tharandt academy, a famous institution that is not a World Wonder), no units. Two space buildings
(guide 4.4). No per-citizen tags (DECISIONS_R8 8); no new specialists, no Preparedness (not the Grove's, guide 3).

Envelope checks (read with `content\r3\showb.py`): Rock Garden, Castle Garden, Palace Garden, Community Garden (early
gardens); City Park, Botanical Gardens, Tree Nursery, Lumber Camp, Rain Garden, State Park; Classical wonders Baray,
Hammam, Pont du Gard, Hanging Gardens; Renaissance Versailles, Globe Theatre, Rudolphine; Industrial Crystal Palace,
Giverny, Gateway Arch; Atomic Svalbard, Biosphere 2; NWs National Science Foundation, Department of Education, National
Weather Service, Bureau of Farm Management; space FB4 Martian Tensegrity Domes / Microbiome Vats / Areosynoptic Bureau,
FB6 Natural History Annex / Orbital Solarium Gardens. Where unsure I stayed below the comparison (the live Greenhouse
and Arboretum carry unusually large numbers; I did not follow them).

### Decisions

* Capstone = the Royal Horticultural Society (founded 1804 as the Horticultural Society of London): a royal society of
  long standing (DECISIONS_R8 2). It sits on Public Parks (5th of 7), never obsoletes, `bNeverCapture`, carries exactly
  the tradition block immediately before `<MapCategoryTypes>` (`USE_TRADITION = True`), requires and strengthens three
  ordinary buildings that never obsolete. With the Cloud's capstone it opens DG's Institute of Planetary Ecology.
* Story subjects of batch ZG/ZF are left to the stories (DECISIONS_R8 5): Cyrus the Younger and Lysander at Sardis
  (ZG, Paradise Gardens) - hence Bacon, not Xenophon, as the Paradise Gardens quotation; the Visingso oaks (ZG,
  Silviculture); the cloned Przewalski's horse (ZG, Gene Banks); the Leningrad seed keepers of the siege (ZF; also round
  7's Seed Bank pedia) - the Vavilov Institute pedia does not tell the siege. `verify_cg.py` searches the pedias for
  these words.
* Ownership: WT owns what grows on terraformed open land (its Biocrust Inoculum Works and Pioneer Soil Crust on green
  Mars), DG the institutes; my two late buildings are the sealed test chambers (red Mars) and the strain collection
  (any space city). Round 7 owns physic gardens, Kew (HR Kew Gardens, Linnaean Garden), the Seed Bank (TB) and
  Svalbard: no building of mine repeats them.
* Not proposed as re-homes: Paradise Garden (core, on Weather Control) - its pedia is the biblical Eden and its numbers
  are Transhuman (6905 hammers, two free specialists, pollution -200): moving it 81 columns earlier would be absurd;
  Tree Nursery (generic plant nursery, would arrive 10 columns later); Panspecies Gene Bank (a future building);
  Gardens by the Bay (Biophilic Design was not picked).
* Stowe's gate lists Castle Garden and City Park beside my Scholar's Garden so that a civilization without a Library
  in that city can still build it.

## Re-home proposals (rehome_CG.tsv)

`tools\rehome_check.py` reads only the round-7 plan and answers "cannot be answered" for round-8 technologies; every
row was run against a live technology of the same frozen cost column (DECISIONS_R8 1).

| Type | old -> new | proxy | verdict |
|---|---|---|---|
| Greenhouse (core) | Agricultural Engineering -> Glasshouses | Mercantilism (54) | SAFE-EARLIER (66 -> 54, nothing stranded); live numbers high for col 54 (+16 happy, +22 gold): coordinator may keep it where it is |
| City Park (core) | Civil Engineering -> Public Parks | Animation (70) | SAFE-LATER, nothing stranded (68 -> 70); merge entry restates GreatPeopleUnitType |
| Svalbard Global Seed Vault (core WW) | Conservation Biology (round 7 re-home) -> Gene Banks | Astrobiology (85) from Genetics | SAFE-LATER (84 -> 85); from its present Conservation Biology (87) it comes 2 columns EARLIER; World Conservation Trust helped |
| Ecopoiesis Core (Horizons OH) | Ecosynthesis -> Ecopoiesis | Nanomorphics (118) | SAFE-EARLIER (132 -> 118); still waits for the Wilderness Cylinder (124) |
| Martian Ecopoiesis Bureau (FutureBuildings) | Planetary Terraforming -> Ecopoiesis | Nanomorphics (118) | SAFE-EARLIER (125 -> 118) |
| Martian Ecopoiesis Reactor (Pepper2000) | Paraterraforming -> Ecopoiesis | Nanomorphics (118) | SAFE-EARLIER (124 -> 118) |

## Quotations

| tech | quotation | source / check |
|---|---|---|
| Paradise Gardens | "God Almighty first planted a garden. And indeed it is the purest of human pleasures." - Francis Bacon | Essays (1625), "Of Gardens", opening; verified verbatim in Project Gutenberg ebook 575 (the original prints "GOD" as a capital opening) |
| Glasshouses | "...in winter, they were withdrawn, and placed under the protection of frames glazed with mirror-stone." - Pliny the Elder | Natural History XIX.23 (Tiberius's cucumbers), trans. Bostock and Riley (1855); verified verbatim on Perseus (1999.02.0137, book 19 chapter 23) |
| Landscape Gardens | "Consult the Genius of the Place in all; That tells the Waters or to rise, or fall." - Alexander Pope | Epistle IV, to Richard Boyle, Earl of Burlington (1731); wording as quoted in Wikipedia "Genius loci" (the line break rendered as "; "). Wikisource did not open; Walpole's "leaped the fence" line could not be reached and was not used |
| Silviculture | "Men seldom plant trees till they begin to be wise, that is, till they grow old, and find by experience the prudence and necessity of it." - John Evelyn | Sylva (text of the 4th edition, 1706, reprinted 1908, Project Gutenberg 20778): verified verbatim; the original capitalises Trees, Wise, Old, Experience, Prudence, Necessity (modernised) |
| Public Parks | "And all this magnificent pleasure-ground is entirely, unreservedly, and for ever the people's own. The poorest British peasant is as free to enjoy it in all its parts as the British queen." - Frederick Law Olmsted | Walks and Talks of an American Farmer in England (1852), Birkenhead Park; verified in the Internet Archive scan (walkstalksofamer00olmsuoft, djvu text) |
| Gene Banks | "The greatest service which can be rendered any country is to add an useful plant to its culture; especially, a bread grain; next in value to bread is oil." - Thomas Jefferson | Memoir, Correspondence, and Miscellanies (1829), vol. 1, p. 144, as given by Wikiquote "Thomas Jefferson" (sourced section). A Jack Harlan line ("stand between us and catastrophic starvation") could not be verified and was dropped |
| Ecopoiesis | "Mars is believed to be lifeless, but it may be possible to transform it into a planet suitable for habitation by plants, and conceivably humans." - McKay, Toon and Kasting, 1991 | first sentence of the abstract of "Making Mars habitable", Nature 352 (1991) 489-496; verified in PubMed 11538095. Sagan's "Mars belongs to the Martians" could not be verified at a source and was not used |

## Sources of the facts

English Wikipedia articles read as source text (raw wikitext) on 2026-11-15, and their cited sources where shown:
Pasargadae (90 km NE of Shiraz, Cyrus 559-530 BC, gardens over about 3 km from the tomb to Tall-i Takht, Ali Sami
1949-55, Stronach 1961-63, earliest chahar bagh, WHS 2004), Paradise garden (stone watercourses as axes, cypress /
pomegranate / cherry, Islam to Spain by the 13th century, Babur), Persian gardens (pairidaeza > paradeisos > paradisus,
Eden, Mughal four requirements, juy ditches against evaporation, qanats, nine gardens WHS 2011), Greenhouse (Tiberius;
Sanga Yorok 1450s, ondol, steaming cauldron, cob, oiled hanji; 1438 annals), Sanga Yorok (about 1459, royal physician),
Orangery (Italian Renaissance origin, Dutch stoves, south windows, solid north walls, status, entertaining), Versailles
Orangerie (Hardouin-Mansart, more than 1,000 trees in boxes, May-October outdoors), George Clifford III and Hartekamp
(four hothouses, first indoor banana 1736, Linnaeus 1736-38, Hortus Cliffortianus), Joseph Paxton (Chiswick 1823,
Great Conservatory 1836-41, largest glass building, Birkenhead Park), Chinese garden and Ji Cheng (Ming dynasty)
(scholar gardens, white wall, study or library, Lake Tai rocks, framed views, Yuanye 1631, borrowed scenery, temple
chanting), Humble Administrator's Garden (Wang Xianchen, retired 1510, garden 1513, lotus pond), Classical Gardens of
Suzhou (eight in Suzhou + one in Tongli, 1997/2000), English landscape garden (Kent, Bridgeman, Whig patrons, Grand Tour,
Claude, replacing the French formal garden, spread across Europe), Genius loci (Pope), Stowe Gardens (Bridgeman from
1711, Vanbrugh, Gibbs, Kent from 1731, Elysian Fields, Brown head gardener March 1741 to autumn 1751, Cobham's Cubs
against Walpole, "sermon in stone", ruined Temple of Modern Virtue, Kent's Chinese House perhaps England's earliest
chinoiserie, New Inn 1717, Jefferson bought the guidebooks), Capability Brown (1716-1783, more than 170 parks),
Sylva (read 15 October 1662, printed 1664), French forestry ordinance of 1669 (drafted after Colbert's inquiry),
Jean-Baptiste Colbert (finance, navy 1669), Hans Carl von Carlowitz (Freiberg, 1713, first comprehensive treatise,
Nachhaltigkeit), Heinrich Cotta (post 1810, Tharandt 1811, arboretum, Goethe 1813, Humboldt, "child of the forest"),
Royal Saxon Academy of Forestry (state support 1816, TU Dresden), Dietrich Brandis (Inspector General 1864; mentored
Schlich, Schenck, Pinchot), Gifford Pinchot (Nancy, first chief 1905, governor), Englischer Garten (1789, Thompson /
Rumford, among the largest), Birkenhead Park (1843 act, 226 acres of marsh, plots sold, Paxton, opened 5 April 1847;
Olmsted's visit 1850), Central Park (17 squares 165 acres, 778 acres approved 1853, work from 1857, Greensward Plan
April 1858, eight lakes and ponds by damming, 843 acres, first landscaped park in the US, most visited urban park in the
US), Frederick Law Olmsted ("father of American landscape architecture"), Prospect Park and Emerald Necklace (Olmsted),
Parc des Buttes Chaumont (1867, quarry, Alphand), Jean-Charles Alphand (Bois de Boulogne 1854, Service des Promenades
et Plantations 1855, Bois de Vincennes, director of public works from 1871), Allotment (gardening) (Schreber movement
Leipzig after 1864; 244,268 plots 1873, about 1,500,000 in 1918, Act of 1908; world wars), Royal Horticultural Society
(7 March 1804 at Hatchards, Wedgwood, Banks, Aiton, Knight's fruit research, Chiswick 1821, Paxton 1823, shows from
1833, Royal from 1861, Albert president 1858-61, Chelsea, Wisley), David Douglas (worked for the society, Douglas fir
seed 1826), Chelsea Flower Show, Vavilov Institute of Plant Industry (1921, 148,000 samples by 1933, one of the top
gene banks), Nikolai Vavilov (Iran 1916, centres of origin, arrest 1940, death in Saratov 1943), Jack Harlan (PI 178383
collected 1948, stripe rust resistance in the early 1960s), CGIAR (19 May 1971), Gene bank, Ex situ conservation and
Seed bank (field gene banks, recalcitrant seeds, in vitro, cryobanks at -196 C, IRRI field collections), International
Potato Center (Lima 1971), Frozen zoo (San Diego, 1972 per Wikipedia, 1975 in other accounts: "the 1970s"),
Terraforming and Terraforming of Mars (Haynes's word, DLR lichen 34 days 2012, NIAC / Techshot Mars Ecopoiesis Test Bed
2014, 7 cm canisters), Robert Haynes (geneticist, Canadian, 1931-1998), Chroococcidiopsis (Mars-like UV and desiccation
up to seven years, EXPOSE-R2 2014), Lichen (ESA 2005 open-space survival), Planetary protection (Outer Space Treaty
Article IX).

## What I am unsure of

* Sweeping phrases not tied to one source: "for more than a thousand years" (Chinese scholar gardens: Wikipedia gives
  a scholar-garden tradition from 221-618 AD on), "the roses and other flowers grown in such gardens were the stock of
  Floristry", "in May the trees were carried out" (Versailles practice generalised), the duties of a forester in the
  Forester's Lodge pedia (general description). The Glasshouses pedia says only that a banana "was grown indoors" at
  Hartekamp in 1736 (Wikipedia: "the first indoor banana tree"); its flowering, in Linnaeus's Musa Cliffortiana, was
  not fetched.
* Balance: the Vavilov Institute's `iGlobalHealth 1` copies the Classical wonders that have it (Hanging Gardens,
  Hammam, Baray); Central Park's +1 happiness per City Park is player-wide (like TK's Strasbourg clock). The capstone's
  counts scale with map size (no `bForceNoPrereqScaling`, as in TK and TB).
* `iPrereqPopulation` on the wonders is continuous (as on live wonders); none of these buildings feeds people.
* No units: no Grove technology plainly brings one the mod lacks (Park Ranger exists).
