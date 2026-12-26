# Batch CB - "the Brush" (the visual arts), round 8 "Crescendo"

Author `r8-cb`, 2026-11-15. Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in
`_work\gen_cb.py`; the batch's own rules are checked by `_work\verify_cb.py`. Re-run after any change:

    python HZ\staging\CB\_work\gen_cb.py
    python HZ\staging\CB\_work\verify_cb.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CB"

Final state: verify_cb `0 problems`; validate_r8 `ERRORS: 0 WARNINGS: 0`; `names_r8.py --batch CB`: 0 clashes.
The generator reads `TECH_PLAN_R8.tsv` (costs follow the plan's `cost_col`) and the live building schema (tags are
emitted in schema order, so the capstone's `FreePromoTypes` stands immediately before `MapCategoryTypes`).
`USE_TRADITION = True`. No Preparedness, no new specialists, no units (no Brush technology plainly brings one).

## Technologies (plan rows; texts in the GameText file)

| tech | era, cost col | advisor | flavours | effect |
|---|---|---|---|---|
| Figurines | Pre, 9 | culture | culture 5, religion 3, growth 1 | `bGoodyTech:1` (a Prehistoric craft; may come from a hut) |
| Fresco Painting | Anc, 26 | culture | culture 6, religion 2, gold 1 | - |
| Landscape Painting | Med, 48 | culture | culture 6, growth 2, gold 1 | - |
| Lithography | Ren, 57 | economy | gold 4, culture 4, science 3 | - |
| Public Museums | Ren, 60 | culture | culture 7, science 4 | - |
| Comics | Ind, 70 | culture | culture 5, gold 4, growth 1 | - |
| Generative Art | Inf, 93 | culture | culture 6, science 5 | - |

Each pedia names the live technology the plan says it leads to (Animism, Ornamentation, Romanticism and Wildlife
Conservation, Photography, Psychology, Pop Art, Augmented Reality); predecessors are mentioned only as history that
stays true if the architect moves an arrow (DECISIONS 6). Comics gained the AND prerequisite Journalism in the plan
after I wrote; the pedia's newspapers cover it without naming the tech.

## Buildings (costs = house table at cost_col, x1 / x2 / x6; all Earth, iHurryCostModifier 100)

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Mammoth Ivory Carver | ordinary | Figurines | 50 | +1 gold +2 culture; obsolete at Wildlife Conservation | Ivory; storage pit / granary / market chain (the Boneworker list) |
| Egyptian Blue Workshop | ordinary | Fresco Painting | 160 | +1 gold +1 culture, provides Dye, +1 air pollution | Sand; copper ore / ingots / wares; a potter's kiln (Terracotta Workshop list) |
| Akrotiri | WW | Fresco Painting | 960 | +4 culture (doubles), +1 happy in every city with a Fresco Mural (player-wide), Great Artist 2, tourism 3 | coastal, pop 4, Egyptian Blue Workshop or Fresco Mural |
| Scroll Painters' Studio | ordinary | Landscape Painting | 368 | +3 culture, 1 Artist slot, education 2 | Paper or Silk |
| Travelers among Mountains and Streams | WW | Landscape Painting | 2208 | +5 culture (doubles), every Landscape Painters' Colony +2 culture, Great Artist 2, tourism 3, education 5 | pop 6, Scroll Painters' Studio |
| Lithographic Press | ordinary | Lithography | 515 | +2 gold +1 research +2 culture, education 3 | Paper; Trading Post or Shopping District |
| Poster Printer | ordinary | Lithography | 515 | +1 happy, +2 gold +1 culture, +5 percent gold, tourism 1 | Dye; Lithographic Press in the city |
| Plaster Cast Gallery | ordinary | Public Museums | 580 | +3 culture, +10 percent Great People rate, education 5 | Museum or Art Gallery |
| British Museum | WW | Public Museums | 3480 | +5 research +5 culture (doubles), +1 happy in every city with a Museum, Great Scientist 2, education 15, tourism 6 | pop 8, Museum |
| Royal Academy of Arts (`BUILDING_HZ_CAPSTONE_BRUSH`) | NW capstone | Public Museums | 1160 | every Scroll Painters' Studio +2 culture, every Lithographic Press +1 gold +1 culture; +4 culture, education 10, Great Artist 1, `PROMOTION_HZ_TRADITION_BRUSH` | 2 Scroll Painters' Studios + 2 Lithographic Presses (neither ever obsoletes; counts scale with map size) |
| Comic Book Publisher | ordinary | Comics | 870 | +1 happy, +3 gold +2 culture, education 2 | Paper; Trading Post or Shopping District |
| Manga Studio | ordinary | Comics | 870 | +3 culture, 2 Artist slots | Comic Book Publisher in the city |
| Generative Art Studio | ordinary | Generative Art | 2405 | +3 research +5 culture, 1 Artist slot, education 5 | power, Computers |
| Cybernetic Serendipity | WW | Generative Art | 14430 | +6 research +8 culture, +10 percent culture, every Generative Art Studio and Digital Art Museum +1 research +2 culture, Great Artist 2, tourism 5, education 10 | pop 12, power, Generative Art Studio or Digital Art Museum |

Quotas (4.1, T = 7): 9 ordinary (at least one per technology), 4 World Wonders, 1 National Wonder (the capstone; no
second NW - the Brush's famous institutions are the academy and the museum, used as capstone and World Wonder).
Envelope: ordinary buildings against Boneworker, Mask Carver, Jade Carver (col 7-9), Sculptor's and Terracotta
Workshops (26-27), Portrait Painter, Calligraphy School (48-51), Printer's Workshop, Book Publisher (col 50s),
Animation Studio (70), Digital Art Museum, Design Studio (91-93); wonders against Nok Sculpture Workshop, Sistine
Chapel, Louvre, Smithsonian, Hermitage, Internet Archive, Wikipedia, Gardens by the Bay. Where unsure I stayed below.
The capstone is on Public Museums (5th of 7 by column) and never obsoletes; both required buildings never obsolete.

## Decisions (overlaps and the standing rules)

* **Conservation laboratory -> batch CI.** I first had a "Conservation Studio" (Rathgen, Brandi). CI staged a
  "Conservation Laboratory" on World Heritage with the same subject and Rathgen as a great person, so (DECISIONS 5)
  it is theirs: my Public Museums building is now the Plaster Cast Gallery, and Rathgen left my great-people list
  (replaced by Mary Moser).
* **Ars Electronica -> Cybernetic Serendipity.** Ars Electronica is a living organisation (a Linz company since 1995),
  so DECISIONS 2 rules its name out. The Generative Art wonder is the historical exhibition Cybernetic Serendipity
  (ICA London, 1968) instead, with the same numbers.
* **Senefelder's laundry list belongs to story ZD E04** ("The laundry list on the stone"). My Lithography quotation was
  the laundry-list sentence; it is now another sentence of the same book (colour prints like oil paintings), and no
  CB text tells the anecdote.
* The Lion-man's carving hours are told by the round-1 wonder text; the Figurines pedia no longer repeats them.
* The British Museum and the Royal Academy are public bodies / academies of long standing (DECISIONS 2: fine).
* Re-homed things and new buildings do not share a subject: Fresco Mural (re-homed) is the generic painted wall,
  Akrotiri one historic site; Landscape Painters' Colony (re-homed) is the 19th-century colony, the Scroll Painters'
  Studio the Chinese ink studio; Comicbook Store (re-homed) is a shop, my comics buildings a publisher and a studio;
  Digital Art Museum (re-homed) a museum, mine a studio and an exhibition. The live Museum is not re-homed (RISKY).
* Not proposed: Museum (RISKY: Smithsonian and La Brea wait), Louvre / Smithsonian / Hermitage (museums with their own
  subjects and live gates), Kilns of Dolni Vestonice (round 1, a kiln site on Earth Oven), Van Eyck's Studio and
  Portrait Painter (oil painting), Calligraphy School (live Calligraphy tech), Cave Paintings / Lascaux (Petroglyphs).

## Re-home proposals (`rehome_CB.tsv`)

`tools\rehome_check.py` reads only the round-7 plan and answers "cannot be answered" for every round-8 technology, so
each row was run against a LIVE technology of the same cost column (DECISIONS 1 allows this):

| type | old -> new | proxy (cost col) | verdict |
|---|---|---|---|
| BUILDING_HZ_LION_MAN (round 1, HP) | Scraping -> Figurines | Personal Adornments (9) | SAFE-LATER, nothing stranded (6 -> 9; still obsoletes at Sculpture) |
| BUILDING_VENUS_OF_WILLENDORF | Carving -> Figurines | Personal Adornments (9) | SAFE-LATER, nothing stranded (7 -> 9; AND tech Ritualism stays) |
| BUILDING_FRESCO_MURAL | Ideograms -> Fresco Painting | Sculpture (26) | SAFE-LATER, nothing stranded (20 -> 26; Cave Paintings, which it replaces, stays active longer) |
| BUILDING_HZ_LANDSCAPE_PAINTERS_COLONY (round 1, AB) | Oil Painting -> Landscape Painting | Education (48) | SAFE-EARLIER (51 -> 48) |
| BUILDING_COMICBOOK_STORE | Pop Art -> Comics | Animation (70) | SAFE-EARLIER (78 -> 70) |
| BUILDING_DIGITAL_ART_MUSEUM | Digitization -> Generative Art | Rapid Prototyping (93) | SAFE-LATER, nothing stranded (91 -> 93); borderline subject |

None is moved centuries before its subject. Akrotiri accepts the Fresco Mural and Cybernetic Serendipity the Digital
Art Museum as alternatives, so both work whether or not those re-homes are accepted.

## Quotations (checked against the text named)

* Figurines - Ovid, Metamorphoses I.87-88, trans. Brookes More (1922), Perseus Digital Library: "...and so it was that
  shapeless clay put on the form of man till then unknown to earth." Verbatim from the Perseus page.
* Fresco Painting - Giorgio Vasari, Introduction to the Lives, Of Painting ch. V (XIX), sec. 81, trans. Louisa S.
  Maclehose, Vasari on Technique (1907), Project Gutenberg 73397: "...painting on the wall is the most masterly and
  beautiful, because it consists in doing in a single day that which, in the other methods, may be retouched day after
  day..." Verbatim from the downloaded text (the sentence begins "Of all the methods that painters employ,").
* Landscape Painting - Guo Xi, Linquan Gaozhi (The Lofty Message of Forests and Streams), in the translation quoted by
  Rene Grousset, The Rise and Splendour of the Chinese Empire, p. 195 (cited so by English Wikipedia, Guo Xi): "The
  mountains in spring are light and seductive as if smiling... the mountains in winter are sad and tranquil as if
  sleeping." Secondary source only (I could not open Grousset); the passage on the seasons is the best-known part of
  the treatise.
* Lithography - Alois Senefelder, The Invention of Lithography, trans. J. W. Muller (1911), section I part III,
  Project Gutenberg 40924: "...I can also produce pictures quite similar to oil paintings, so that nobody can discover
  that they have been printed, because they possess all the distinguishing points of paintings." Verbatim.
* Public Museums - Joshua Reynolds, Discourse VI (10 December 1774), Works 4th ed. (1809) vol. 1 pp. 157-158, as
  given by Wikiquote: "The mind is but a barren soil; a soil which is soon exhausted, and will produce no crop, or only
  one, unless it be continually fertilized and enriched with foreign matter."
* Comics - Rodolphe Topffer, preface to Histoire de M. Jabot (1833). French text verified twice in French Wikipedia
  (with citations): "Les dessins, sans ce texte, n'auraient qu'une signification obscure ; le texte, sans les dessins,
  ne signifierait rien." The English is my literal translation: "The drawings, without this text, would have only an
  obscure meaning; the text, without the drawings, would mean nothing."
* Generative Art - Ada Lovelace, Note G (1843), Scientific Memoirs vol. 3, as given by Wikiquote: "The Analytical
  Engine has no pretensions whatever to originate any thing. It can do whatever we know how to order it to perform."
* Inside a building pedia: Georg Nees, "There it was, the great temptation ... something 'useless' - geometrical
  patterns" (English Wikipedia, Georg Nees, from the ZKM exhibition "The Great Temptation"); Guo Xi's son on how his
  father began to paint (Arthur Waley's translation, Burlington Magazine, cited by English Wikipedia, Guo Xi) is
  paraphrased, not quoted.

## Sources of the facts

The web-search allowance was used up early; everything below was read directly (English Wikipedia unless noted, read
2026-11-15): Venus of Hohle Fels (6 cm, Sept 2008, oldest undisputed human image); Lion-man of Hohlenstein-Stadel
(mammoth ivory, flint knife, found 25 Aug 1939 in fragments, 31.1 cm, restorations 1987 and 2012-13); Caves and Ice Age
Art in the Swabian Jura (six caves, World Heritage 2017, oldest figurines and instruments); Vogelherd Cave (1931,
badger's den, horse, cave lions, bison; mammoth collected from natural deaths); Venus of Dolni Vestonice (31,000-27,000
years, fired clay, oldest ceramics, found in a fireplace); Fresco (buon fresco, carbonation, giornata, Minoan
oldest, Tarquinia, Pompeii); Scrovegni Chapel (completed around 1305); Holy Trinity (Masaccio) (c. 1426-28, one of the
first monumental paintings with linear perspective); Egyptian blue (CaCuSi4O10, c. 3250 BC, recipe, Vitruvius and
Vestorius at Puteoli, lost in the 4th century AD, Davy 1815, infrared luminescence); Minoan art (Egyptian blue as a
favourite background); the Aegeus Society page "The Blue Colour on the Akrotiri Wall-paintings" and Profi et al. 1977
(search snippets: Egyptian blue identified at Akrotiri); Akrotiri (prehistoric city) (eruption, 1967 Marinatos, Spring
Fresco 1970 standing in place, Blue Monkeys 1969, drains, three-storey houses, no bodies, one gold object, Museum of
Prehistoric Thera); Akrotiri Boxer Fresco; Minoan eruption; Guo Xi; Fan Kuan; Landscape painting (Wang Wei, Song,
literati, seals and poems, Patinir, Dutch, Friedrich, Hudson River School); Thomas Moran (1871 Hayden expedition,
Grant and Congress); Alois Senefelder and Lithography (1796, Gleissner, 1809 Lithographic Institute, gum arabic and
nitric acid, Engelmann 1837, Delacroix and Gericault); Solnhofen Limestone (Archaeopteryx lithographica); Nicephore
Niepce (led by lithography, bitumen on a lithographic stone, 1822 image); Jules Cheret (London 1859-66, father of the
modern poster, Maindron 1884, Maitres de l'Affiche 1895); Henri de Toulouse-Lautrec (Moulin Rouge posters); Alphonse
Mucha (Bernhardt posters); Capitoline Museums (1471, 1734); Ashmolean Museum (1683); British Museum (Sloane 71,000
objects, 20,000 pounds, 7 June 1753, 15 Jan 1759, Rosetta Stone 1802, Smirke 1823, Reading Room 1857, 43 m dome);
Louvre (10 Aug 1793, 537 paintings); Gustav Fechner (Vorschule der Aesthetik 1876, sizes of paintings); Royal Academy
of Arts and Summer Exhibition (10 Dec 1768, 34 founders incl. Gainsborough, Kauffman, Mary Moser; Reynolds; first
exhibition 25 April 1769, 136 works, every year since; Schools free, Turner, Constable, Blake; Diploma Works; no state
money); Cast Courts (Leoni, 1867 convention of 15 princes, opened July 1873, Trajan's Column, casts better preserved,
unique records); Rodolphe Topffer (1827, Goethe 1831, autography); French Wikipedia Rodolphe Topffer (the preface);
The Yellow Kid; Little Nemo; Gertie the Dinosaur (vaudeville act, 1914); Comic book (1933, 1938, page roles, Beano /
Dandy 2 million, Wertham 1954); Osamu Tezuka (New Treasure Island 1947); Tokiwa-so (1952-1982, Tezuka 1953-54, Fujiko
Fujio, collaborative prototype); Manga (1995: 1.9 billion books and magazines); Roy Lichtenstein (comic paintings from
1961); Computer art (Stuttgart Feb 1965, Howard Wise April 1965, Cybernetic Serendipity 1968); Georg Nees (Z64 plotter
1963, ALGOL, random arcs, the quotation); Harold Cohen (AARON from 1968, died 2016); Generative adversarial network
(2014); Text-to-image model (2022); Zarya of the Dawn (copyright, 2023); Cybernetic Serendipity (dates, exhibits, tour,
40,000 visitors, Computer Arts Society); Mary Moser (flower painter, founder).

## What I am unsure of

* From general knowledge, not fetched: that the earliest pots are far younger than the Dolni Vestonice figures (about
  20,000 years); "international bans" on the ivory trade (CITES 1989); handscrolls "unrolled section by section"; the
  Fisherman fresco's catch and the monkeys "among rocks" (only the fresco names were fetched); that the 1965 New York
  pictures were by Bell Laboratories researchers (Noll is named there; Julesz from memory); Tezuka's stories "drawn like
  films" (an interpretation); "began the experimental study of taste" for Fechner (he is generally called the founder of
  experimental aesthetics; the article only describes his method).
* Balance: the British Museum's +1 happiness in every city with a Museum and Akrotiri's +1 in every city with a Fresco
  Mural are player-wide (BuildingHappinessChanges, as TK's Strasbourg clock); in a 161-city empire that is a lot of
  happiness, but each is one point per city and the wonders are unique. The Egyptian Blue Workshop's free Dye is a real
  supply effect (Fresco Mural, Printer's Workshop and Van Eyck's Studio need Dye).
* Capstone counts (2 + 2) scale with map size; I did not set `bForceNoPrereqScaling`.
* Tool notes: `rehome_check.py` does not know round-8 technologies (proxies above). `hz_refs.json` does not list the
  pack's own buildings, so `verify_cb.py` takes live Types from `content\r8\names_existing_r8.tsv`.
