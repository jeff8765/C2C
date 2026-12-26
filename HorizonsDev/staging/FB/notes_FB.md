# Batch FB - three religions (round 8 "Crescendo", family "Faith and firms", guide 8.1)

Author `r8-fb`, 2026-11-14. Everything (names, numbers, texts, art briefs) is in `_work\gen_fb.py`; run it, then
`_work\verify_fb.py` (batch rules) and `python HZ\tools\hz_validate.py HZ\staging\FB`. Never hand-edit the XML.

## Files

| file | what |
|---|---|
| `techs_FB.tsv` | the three founding technologies (header of the coordinator's brief: `type name era leaf_under advisor flavors quote_source note`) |
| `Modules\Horizons\Horizons_FB_CIV4ReligionInfo.xml` | 3 ReligionInfos, TGA 32 / 33 / 34 |
| `Modules\Horizons\Horizons_FB_CIV4BuildingInfos.xml` | 18 buildings (per faith: temple, monastery, cathedral, holy-city shrine, two of its own) |
| `Modules\Horizons\Horizons_FB_CIV4UnitInfos.xml` | 3 missionaries |
| `Modules\Horizons\Horizons_FB_CIV4ArtDefines_Unit.xml` | their art defines: live missionary models cloned, new Type and Button only (pattern of batch UA) |
| `Modules\Horizons\zDepend_Horizons_FB_CIV4UnitInfos.xml` | `UNIT_PROPHET` merge: ReligionSpreads 100 for the 3 faiths + Buildings = the 3 shrines + restated FormationType (FAITH 6.1 step 5) |
| `XML\GameText\Modules\Horizons\Horizons_FB_CIV4GameText.xml` | 75 keys: per faith name / adjective / pedia / quote / strategy (keys of the founding tech, the live convention), buildings (name, pedia, strategy), missionaries (name, pedia) |
| `art_FB.tsv` | 35 rows: 3 tech icons, 3 religion buttons (+ `_D` twin noted in the brief), 3 glyph requests (cells 8614/8615, 8616/8617, 8618/8619), 3 unit icons, 18 building icons, 5 splashes (3 shrines, 2 National Wonders) |
| `hints_FB.json` | two loading-screen hints |

## What was made

| name | class | gate | one-line effect | cost |
|---|---|---|---|---|
| **Manichaeism** (`RELIGION_HZ_MANICHAEISM`, TGA 32) | religion | `TECH_HZ_MANICHAEISM` (Classical leaf under The Codex + Dualism) | spread 40; global 1 gold 1 culture; holy city 3 culture; free Manichaean Elect | - |
| Manichaean Elect | missionary | Manichaean Monastery | spreads 80 | 110 |
| Manichaean Temple | temple | religion | +1 happy, +1 state-rel happy, +1 gold, +1 culture, Priest, edu 1 | 252 |
| Manichaean Monastery | monastery | religion | +2 culture, +2 percent research, heals, edu 2; trains the Elect | 252 |
| Bema Hall | cathedral | temple + city council | +1 happy, +2 state-rel, +2 percent culture, 2 Priests, incense +1 happy, edu 4 | 252 |
| Cao'an Temple | shrine | Great Prophet in the holy city | +4 culture (doubling), 3 Priests, GlobalReligionCommerce | - |
| Manichaean Scriptorium | regular | monastery + scrolls / paper / books | +3 culture, +1 research, Artist, edu 3 | 252 |
| Arzhang | National Wonder | scriptorium | +6 culture; +1 culture in every Manichaean Temple and Scriptorium; +2 Great Artist | 504 |
| **Spiritism** (`RELIGION_HZ_SPIRITISM`, TGA 33) | religion | `TECH_HZ_SPIRITISM` (Industrial leaf under Pedagogy + Journalism) | spread 15; global 1 gold 1 culture; holy city 1 research 3 culture; free Spiritist Medium | - |
| Spiritist Medium | missionary | Spiritist Study Society | spreads 80 | 110 |
| Spiritist Center | temple | religion | +1 happy, +1 health, +1 state-rel, +1 culture, Priest, edu 1 | 710 |
| Spiritist Study Society | monastery | religion + paper / books | +1 research, +2 culture, +2 percent research, heals, edu 3 | 710 |
| Spiritist Federation House | cathedral | center + city council | +1 happy, +2 state-rel, +2 percent culture, 2 Priests, incense, edu 4 | 710 |
| Tomb of Allan Kardec | shrine | Great Prophet | +4 culture (doubling), 3 Priests, GlobalReligionCommerce | - |
| Spiritist Hospital | regular | `TECH_MEDICINE` + center | +2 health, +1 happy, Doctor | 770 (Medicine, cost_col 67) |
| Spiritist Publishing House | National Wonder | study society + paper / books | +2 research +4 culture; +1 culture per Center, +1 research per Study Society; +2 Great Prophet | 1420 |
| **Gaianism** (`RELIGION_HZ_GAIANISM`, TGA 34) | religion | `TECH_HZ_GAIANISM` (Information leaf under Conservation Biology + Ecology) | spread 10; global 1 research 1 culture; holy city 1 research 3 culture; free Gaian Missionary | - |
| Gaian Missionary | missionary | Gaian Retreat | spreads 80 | 110 |
| Gaian Circle | temple | religion | +1 happy, +1 health, +1 state-rel, +1 culture, Priest, edu 1 | 1925 |
| Gaian Retreat | monastery | religion | +1 research, +2 culture, +2 percent research, heals, edu 3 | 1925 |
| Gaian Assembly | cathedral | circle + city council | +1 happy, +1 health, +2 state-rel, +2 percent culture, 2 Priests, edu 4 | 1925 |
| Sanctuary of the Living Earth | shrine | Great Prophet | +4 culture (doubling), +1 health in the area (as Cao Dai's shrine), 3 Priests | - |
| Natural Burial Ground | regular | circle | +1 health, +1 happy, +1 culture | 1925 |
| Gaian Ecovillage | regular | circle | +1 food, +1 health, +1 culture | 1925 |

All Earth-only (`MAPCATEGORY_EARTH`), like every live religious building; for Gaianism that is also its meaning.
Religious buildings have no `PrereqTech` (live convention: the religion is the gate), `bNeverCapture`, the four
`iCost*Modifier 1`, `ReligionChanges` 2 / 1 / 3 / 1 and Priest slots 1 / 0 / 2 / 3 exactly as the Shinto, Jain,
Baha'i and Cao Dai sets.

## Decisions

* **Costs.** The live religious buildings cost the house table at their founding technology's cost column (Jain 270
  at 39, Baha'i 630 at 62, Cao Dai 950 at 72 - all three match exactly). FB does the same; National Wonders x2; the
  Spiritist Hospital, which also needs Medicine, is costed at Medicine (cost_col 67). The founding techs are not yet
  in `TECH_PLAN_R8.tsv`, so the generator uses ESTIMATES (parent's cost_col + 1: Manichaeism 37, Spiritism 65,
  Gaianism 88); it reads the plan's `cost_col` automatically once the row exists - **re-run `gen_fb.py` after the
  architect places the techs** (verify_fb warns while the estimate is in use).
* **Leaf placement (techs_FB.tsv).** Manichaeism under The Codex (the faith's famed books) and Dualism (its doctrine);
  Spiritism under Pedagogy (Kardec was a Pestalozzian teacher) and Journalism (the Revue spirite, 1858); Gaianism
  under Conservation Biology and Ecology. All `ADVISOR_RELIGION`, flavours in the live range (RELIGION 10).
* **Missionary names** follow the live habit of native titles (Imam, Kannushi, Daoshi): the Manichaean Elect
  (al-Biruni: the Elect were commanded to wander and preach), the Spiritist Medium; Gaianism has no clergy, so plainly
  "Gaian Missionary" and its pedia says so.
* **Movies / sounds reused** (live practice, FAITH 1.1): Manichaeism the Zoroastrian founding movie and sounds,
  Spiritism the Baha'i movie with its sound, Gaianism the Druid movie (as Cao Dai). Building construct sounds reused.
* **Shrine / wonder splash.** Shrines and National Wonders get `MovieDefineTag ART_DEF_MOVIE_HZ_<KEY>` and a splash
  row, like the pack's wonders (the art pipeline makes the movie define). Building art defines
  `ART_DEF_BUILDING_HZ_<KEY>` are left to the art pipeline as in round 7 (TK did the same).
* **Gaianism, sober.** Gaianism has no institutions of its own today. Where the texts describe what a Gaian body
  WOULD build (the Assembly, the Sanctuary) they say "can be expected"; everything else is real: Lovelock, Margulis,
  Golding's naming, Schumacher College, the Council of All Beings (no living person named), natural burial, the
  Global Ecovillage Network, Earthrise and the Blue Marble. Natural burial and ecovillages are said NOT to be Gaian
  inventions.
* **Spiritism, from its own sources.** Doctrine as Kardec defined it (The Spirits' Book, the Codification, charity as
  the one condition of salvation, gratuitous mediumship); the Brazilian institutions as the movement describes them.
  No claim on whether mediumship is real; Faraday's ideomotor explanation is not mentioned either - the texts say what
  Spiritists hold and do.
* Missionaries carry no `<Strategy>` (no live UnitInfo does; the validator rejects the tag).
* The live zWIP module `RebalanceMonasteryScience` adds tech-scaled research to every live monastery; the new
  monasteries are absent from it (as any new monastery would be) - harmless.

## Proof

* `python _work\verify_fb.py` -> `verify_fb: 0 errors, 3 warnings` (the three warnings = estimated cost_col).
  It checks: religion tag paths against the live corpus, the fixed TGA 32-34, TGA unique / contiguous with live
  0-28 and FA's 29-31, TechPrereq new and in techs_FB.tsv, full tier set + 1 shrine + 2 own buildings per faith,
  cathedral needs temple, shrines without iCost, costs re-derived, missionary rules (UNITAI_MISSIONARY, own religion
  only, PrereqAndBuildings = its monastery), prophet merge = exactly the 3 faiths and 3 shrines + FormationType,
  ASCII / forbidden characters / quote format and length / tech pedia 120-200 words, display names against
  `names_existing_r8.tsv` and every other staged batch's GameText, art rows complete.
* `python HZ\tools\hz_validate.py HZ\staging\FB` -> ERRORS 63, all of the two kinds the brief says to list:
  (a) 60 x "unknown identifier RELIGION_HZ_* " - the tool has no ReligionInfo kind yet (it also warns that
  `Horizons_FB_CIV4ReligionInfo.xml` "does not match any known kind"; the engine DOES load it: I read
  `CvXMLLoadUtilitySetMod.cpp` 289-321, the name from its last `_civ4` on, `civ4religioninfo.xml`, matches the
  `CIV4ReligionInfo` of `CvXMLLoadUtilitySet.cpp` 801); (b) 3 x "no <iCost>" on the three shrines - live shrines have
  none, the Great Prophet builds them (FAITH 6.1 step 4). Warnings: "no <PrereqTech>" on religious buildings (live
  convention) and the founding-tech text keys "not referenced" (the tech XML comes from the weave tool).
* Engine facts used, read myself: `PrereqBonuses` is an OR list (`CvBuildingInfo.cpp` 2078 `m_aePrereqOrBonuses`,
  `CvCity.cpp` 2835-2845). Everything else from ENGINE_FACTS_R8_FAITH.

## Open / for the coordinator

1. Re-run `gen_fb.py` once `TECH_PLAN_R8.tsv` holds the three FB rows (costs follow the plan's cost_col).
2. Art: 3 religion buttons + `_D` twins, 6 glyph cells (two fonts each) - the font tool needs the cell-by-code
   variant (FAITH 3.2); 5 splashes; building art defines from the pipeline.
3. Game tests R1-R4 of FAITH 7 apply (founding popup, prophet builds the shrine via the merge, old save).

## Quotations (in the game) and their sources

* Manichaeism: "Wisdom and deeds have always from time to time been brought to mankind by the messengers of God...
  through me, Mani, the messenger of the God of truth to Babylonia." - Mani, Shabuhragan. Source: al-Biruni, *The
  Chronology of Ancient Nations*, trans. C. Edward Sachau (London 1879), p. 190 - read in the archive.org scan
  `chronologyofanci00biru` (djvu text, lines quoted verbatim; the ellipsis replaces the middle sentence about the
  Buddha, Zaradusht and Jesus).
* Spiritism: "To be born, to die, to be born again and to progress without ceasing: such is the Law." - inscription on
  the tomb of Allan Kardec. French text "Naitre, mourir, renaitre encore et progresser sans cesse, telle est la Loi"
  on the frontispiece of the dolmen (French Wikipedia "Allan Kardec", tomb section); translation mine.
* Gaianism: "The entire range of living matter on Earth, from whales to viruses, and from oaks to algae, could be
  regarded as constituting a single living entity." - James Lovelock, *Gaia: A New Look at Life on Earth* (OUP
  1979), introductory chapter, checked on the marxists.org transcription; the sentence continues "...capable of
  manipulating the Earth's atmosphere to suit its overall needs" - cut at "entity", first word capitalised.

## Sources of the facts (read 2026-11-14)

Manichaeism
* al-Biruni / Sachau 1879 pp. 190-191 (archive.org scan): Shabuhragan for Shapur, the Elect (Siddiks): poverty, food
  for one day and dress for one year, fasting, celibacy, alms, "continually to wander about in the world, preaching";
  the Hearers: tithe, fast one seventh of life, monogamy, befriend the Elect; light and darkness without beginning or
  end.
* English Wikipedia "Manichaeism": Mani born 216 near Ctesiphon, died about 276-277 in prison under Bahram I; Elect
  male and female, hearers; daily meal of the elect central, confession and hymns; Rome about 280, monasteries in Rome
  by 312; Augustine a Hearer nine or ten years; Uyghur state religion 763-840; banned in Ming China 1370, absorbed
  into Buddhism and Taoism; claimed succession to Buddha, Zoroaster, Jesus.
* English Wikipedia "Shabuhragan" (Middle Persian, dedicated to Shapur I).
* English Wikipedia "Cao'an": location (Huabiao Hill, Jinjiang, about 50 km south of Quanzhou), straw hut under
  Gaozong of Song, rebuilt 1339, statue carved from living rock donated 1339, features, 1445 stone (Purity, Light,
  Power, Wisdom), forgotten in the late Ming, UNESCO 2021 (Quanzhou).
* English Wikipedia "Arzhang" and "Manichaean art": Book of Pictures, illustrations part of the text, copy in Ghazni
  1092, Parthian name, "Mani the Painter", Khondamir on Behzad's "Mani-like brushwork", Qocho leaves of the 8th-9th c.
  painted on both sides (German Turfan expeditions, Berlin), Yuan silk paintings (Diagram of the Universe).
* Encyclopaedia Iranica "Bema festival" (via search summary): named after the raised throne, commemorated Mani's
  death and glorified him; Bema psalms in the Coptic Psalm-Book; whether Mani instituted it is uncertain. The empty
  throne with Mani believed present is from a secondary summary - kept, as it is the standard description; the
  "painted leaf from Qocho" showing the feast is the Berlin miniature known as the Bema scene (MIK III 4979; named on
  Wikipedia's Manichaean art page as "Manichaean Bema Scene").
* Encyclopaedia Iranica "Manichean script" (search summary): used for Middle Persian, Parthian, Sogdian, Early New
  Persian, Bactrian, Uighur.
* Moriyasu Takao, "The Flourishing of Manichaeism under the West Uighur Kingdom: New Edition of the Uighur Charter on
  the Administration of the Manichaean Monastery in Qocho" (title from his publication list) - only the existence and
  subject of the charter are used. The term "manistan" could NOT be verified and was dropped.

Spiritism
* English Wikipedia "Kardecist spiritism": definition by Kardec, The Spirits' Book 18 April 1857, Revue Spirite
  January 1858 (now published by the ISC), five books 1857-1868, table-turning, FEB founded 2 January 1884 in Rio,
  about ten thousand institutions, census 2.3 million (2000) and 3.8 million (2010), centres' charities, Andre Luiz
  Spiritist Hospital, Bezerra de Menezes and *A Loucura sob Novo Prisma*, ISC constituted 28 November 1992 in Madrid,
  World Spiritist Congress every three years. (IBGE census 2022, published June 2025: 1.8 percent Spiritists - not
  used in the text.)
* French Wikipedia "Allan Kardec": born Lyon 3 October 1804, died Paris 31 March 1869, real name, Pestalozzi's
  institute at Yverdon, the two tomb inscriptions.
* Revue spirite, May 1858 (as quoted by kardecpedia / ipeak): Parisian Society for Spiritist Studies founded April
  1858, authorised by the police prefect; its rules printed in The Mediums' Book (kardecpedia chapter title). One
  Brazilian source gives 10 April instead of 1 April - the text says only "April 1858".
* kardecpedia, The Gospel According to Spiritism, chapter 15 "Without charity there is no salvation": charity the only
  condition of salvation. Gratuitous mediumship ("give freely what you received freely"): a secondary Spiritist source
  states the principle; chapter not verified, so no chapter is cited in the text.
* English Wikipedia "Chico Xavier": 1910-2002, more than 400 books, royalties to publishers and charities, civil
  servant's salary, Nosso Lar 1944, FEB best seller after Kardec, nearly two million copies.
* Lucchetti, Aguiar, Braghetta, Moreira-Almeida et al., "Spiritist psychiatric treatment in Brazil", *Culture,
  Medicine and Psychiatry* (2012), PubMed 22052248 (abstract via search): dozens of Spiritist psychiatric hospitals in
  the 20th century, six studied, conventional treatment plus voluntary spiritual practices (fluidotherapy = the pass,
  lectures, intercessory prayer), staff, call for research.
* sortiraparis / pariszigzag (Paris guides): Kardec's dolmen in division 44, bronze bust, wife buried there, most
  flowered tomb, wishing custom, sign discouraging it.

Gaianism
* Lovelock, *Gaia* (1979), marxists.org transcription: definition, Golding's naming.
* English Wikipedia "Gaia hypothesis": JPL work from 1965, Margulis from 1971, 1972 and 1974 papers, Golding a
  neighbour at Bowerchalke, Doolittle 1981 and Dawkins 1982 criticism, "Nowhere in our writings do we express the
  idea that planetary self-regulation is purposeful", Margulis against personifying Gaia; neo-Pagan reading.
* English Wikipedia "Gaianism": honour the Earth, reduce the footprint, respect all life, often held beside another
  religion.
* Bron Taylor, *Dark Green Religion* (University of California Press 2010) - typology Gaian Naturalism / Gaian
  Spirituality and the chapter on Gaian animism in radical environmentalism (reviews read, not the book).
* Council of All Beings: Macy's own account (EarthLight 2002) and workshop pages via search: early 1985, Australia,
  rainforest activists, participants speak for another form of life; book 1988. No living person named.
* English Wikipedia "Schumacher College": opened 1991 at Dartington, Lovelock on the first course, MSc in Holistic
  Science with Plymouth from 1998.
* English Wikipedia "Natural burial": Carlisle 1993, Ramsey Creek 1998, no embalming, no vault, biodegradable coffin
  or shroud.
* English Wikipedia "Global Ecovillage Network": Gaia Trust 1991 (founders not named - may be living), Denmark
  meeting 1991, Findhorn conference 1995, ECOSOC status 2001.
* Earthrise (Apollo 8, 24 December 1968) and the Blue Marble (Apollo 17, 7 December 1972); Lovelock's dates
  1919-2022 and Margulis's role: general reference knowledge consistent with the Wikipedia articles above.

## Review r8-rev-society (2026-11-15) - applied

1. Costs: the plan now holds the FB techs (cost_col 39 / 70 / 95 in `TECH_PLAN_R8.tsv`; the review said 98 for
   Gaianism, the plan file says 95 - the generator reads the plan). Re-generated: Manichaean buildings 270 (Arzhang
   540), Spiritist 870 (Publishing House 1740; Hospital stays 770 at Medicine), Gaian 2625. The cost column of the table
   above is superseded; `gen_fb.py` prints the current numbers.
2. Spiritism `MovieSound` AS2D_BUILD_NORDDIC_MOVIE (a typo copied from the core Baha'i entry, no such script) ->
   AS2D_BUILD_NORDIC_MOVIE (exists in `Assets\XML\Audio\Audio2DScripts.xml`).
3. Cao'an pedia: "long held to be the only Manichaean temple to survive" (Wikipedia now also names the Xuanzhen
   Temple).
4. Bema Hall pedia: "the throne is thought to have stood empty".
5. (optional, done) Mani quote attributed "Mani, Shabuhragan (quoted by al-Biruni)".
After the fixes: verify_fb 0 errors, 0 warnings; hz_validate unchanged (63 tool-unknown errors, listed above).
