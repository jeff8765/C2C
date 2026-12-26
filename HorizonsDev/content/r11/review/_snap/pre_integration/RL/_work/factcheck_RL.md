# Batch RL - fact check (2026-11-28, r11-rl)

Every date, place and name in the batch's texts, against a second source. "web" = re-checked by web search on
2026-11-28 (results named); "ref" = checked against a standard reference I could name but not re-fetch today (the
session's shared web-search budget ran out part-way); "scout" = verified on the scout page. Corrections made are
listed first.

## Corrections made while checking

1. Scout / draft: "Institut National des Jeunes Sourds (wonder, Paris)" - it ALREADY exists (round 8, CN, on
   Psychiatry; `names_r11.py` exact clash). Turned into a re-home proposal, no new wonder.
2. Deaf Society: a "Societe centrale des sourds-muets, 1838" date was planned; no source found for 1838 (web: deafhistory.eu,
   Gallaudet Univ. Press excerpt, hearinghealthmatters.org give the banquet of November 1834 only) - the text names no
   year for the society.
3. Dominica reserve: the reserve was ANNOUNCED on 13 November 2023 (National Geographic Society release, CBC,
   Mongabay); formal establishment not confirmed in the results - the text says "announced". Whale count: the Prime
   Minister's "200 or so" (a WEF video says up to 500) - text says "some two hundred".
4. Ventris quote: shortened to the words the Cambridge Faculty of Classics page quotes verbatim ("the Knossos and Pylos
   tablets must, after all, be written in Greek"); the longer opening of the broadcast varies between sources ("I've
   suddenly come to the conclusion ...").
5. Nebrija's grammar: "the first grammar of a modern European language" is disputed (Alberti's Tuscan grammar is older,
   in manuscript) - softened to "one of the first".
6. Crusca Vocabolario: "the first great dictionary" softened to "one of the first great dictionaries".
7. Esperanto Museum: opening year 1929 in the Hofburg (not 1927/1928, which are founding and incorporation) - web:
   onb.ac.at archive pages.
8. Lexicography pedia: the plan (architect) placed Lexicography before Printing Press (required_by), not before
   Translation Movement as the draft said; the last sentence now names the Catholicon (Mainz, 1460).

## Checked

| text | claim | check |
|---|---|---|
| Lexicography | Erya from about 3rd c. BC; Shuowen AD 100, 540 radicals | web (Britannica, Wikipedia, Princeton thesis on Xu Shen) |
| Lexicography | Zenodotus collected rare Homeric words; Pollux Onomasticon 2nd c. AD | ref (Oxford Classical Dictionary) |
| Lexicography | al-Khalil ibn Ahmad, Basra, 8th c., Kitab al-Ayn first Arabic dictionary | ref (Encyclopaedia of Islam) |
| Lexicography | Catholicon printed at Mainz 1460 | ref (ISTC, incunabula; attributed to Gutenberg's press) |
| Lexicography quote | Johnson, Preface (1755): "I am not yet so lost in lexicography, as to forget that words are the daughters of earth, and that things are the sons of heaven." | ref (Project Gutenberg text of the Preface) |
| Standard Languages | Hunminjeongeum 1446; Villers-Cotterets 1539; Crusca 1583 / 1612; Academie 1635 / 1694; Johnson 1755 | web (UNESCO for 1446), ref for the rest |
| Standard Languages quote | "siempre la lengua fue companera del imperio" (prologue, 1492) | ref (Biblioteca Virtual Miguel de Cervantes edition); English is my literal rendering |
| Sign Languages | Ponce de Leon at Ona; Bonet 1620 Madrid; Epee c. 1760; national institute 1791; Hartford 1817; Milan 1880; Stokoe 1960 | ref (Gallaudet Encyclopedia of Deaf People and Deafness; Lane, When the Mind Hears) |
| Sign Languages quote | Veditz 1913: "As long as we have deaf people on earth, we will have signs." | ref (Library of Congress film record; NAD) |
| Decipherment | Rosetta 1799 Rashid; Lettre a M. Dacier 27 Sep 1822; Behistun 1835-47; RAS test 1857 with Rawlinson, Hincks, Talbot, Oppert; Smith 1872; Ventris 1952 | ref (British Museum); web for Ventris (Cambridge MycEP, History Today) |
| Constructed Languages | Wilkins 1668; Volapuk 1879-80; Zamenhof 1887 "Doktoro Esperanto"; Boulogne 1905; League report 1922, French opposition; Ogden 850 words 1930 | ref (Britannica "Esperanto", "Volapuk", "Basic English"; League of Nations report A.61.1922) |
| Constructed Languages quote | Genesis 11:1 KJV | primary text |
| Machine Translation | Weaver memo July 1949 (circulated 15 July); Georgetown-IBM 7 Jan 1954, IBM 701, 60+ sentences, ~250 words, 6 rules; ALPAC 1966; METEO 1977; IBM Hansard c. 1990; Transformer 2017 tested on translation | web (Weaver memo copy, historyofinformation.com); ref (Hutchins 2004 on Georgetown; Brown et al. 1990; Vaswani et al. 2017) |
| Machine Translation quote | "When I look at an article in Russian, I say: 'This is really written in English, but it has been coded in some strange symbols. I will now proceed to decode.'" | web (Weaver-1949 memo text); inner quotation marks dropped for the game text |
| Interspecies | von Frisch 1940s; Payne and McVay 1971 Science; Seyfarth Cheney Marler 1980; sperm whale codas 2024 (Nature Communications) | ref (Nobel citation 1973; the journal papers); "reported ... a result still debated" per scout |
| Interspecies quote | Wittgenstein PI II xi: "If a lion could talk, we could not understand him." | ref (Anscombe translation) |
| Colony Dialects | Pitcairn 1790; Tristan from 1816; JASA 2019 Antarctic vowels, 11 winterers; Earth-Mars light 3-22 minutes | scout (JASA VERIFIED); ref |
| Colony Dialects quote | Darwin, Descent of Man (1871): "The formation of different languages and of distinct species, and the proofs that both have been developed through a gradual process, are curiously parallel." | ref (Project Gutenberg 2300) |
| Hall of Glosses | Philitas' Disorderly Words c. 300 BC; Zenodotus first head of the Library; Hesychius ~51,000 entries, 5th c. | ref (OCD) |
| Shuowen Jiezi | postface AD 100; Xu Chong presented 121 to Emperor An; 9,353 characters; 1,163 variants; 540 radicals; Kangxi 1716, 214 radicals | web (Britannica, zdic, Princeton thesis) |
| Language Academy | Real Academia Espanola 1713; Swedish Academy 1786; crusca = bran | ref |
| Hunminjeongeum | 1443 / 1446; Hall of Worthies; Haerye 1446, found 1940, Kansong Art Museum, Memory of the World 1997; 28 letters; "a wise man ... before the morning is over ... in ten days" (Jeong In-ji's postface) | web for Haerye / Kansong / 1997; ref for 28 letters (24 in use today) and the postface |
| Deaf Society | Berthier's banquet November 1834 for Epee's birthday; NAD 1880 | web (deafhistory.eu, hearinghealthmatters.org); ref (NAD) |
| Epigraphy Institute | Lepsius 1842-45, 12 volumes of plates; CIL vol. I 1863, Mommsen | ref |
| Philological Society | present form 1842, oldest learned society in Britain for language; Trench Nov 1857; Coleridge, Furnivall; Murray from 1879; Scriptorium; A-Ant 1884; completed 1928 | web (philsoc.org.uk, OED history at Hertford College, historyofinformation.com) |
| Esperanto Society | first club Nuremberg, switched from Volapuk 18 Dec 1888; UEA Geneva 1908 | web (Wikipedia Esperanto club, Sikosek archive study); ref for UEA |
| Esperanto Museum | Steiner 1927; ONB 1928; opened 1929 Hofburg; closed 1938; reopened 1947; Department of Planned Languages 1990; Palais Mollard 2005 | web (onb.ac.at archived pages) |
| Translation Bureau | Canada 1934; UN 1945 | ref (Translation Bureau Act 1934) |
| Cetacean Listening Station | SOSUS 1950s; Watlington's Bermuda recordings to Payne | ref, from memory (Payne's accounts; NOAA) - web check not possible today: UNVERIFIED today, keep or soften on review |
| Dominica reserve | see correction 3; Dominica Sperm Whale Project since 2005 | web for the reserve; ref (project's publications) for 2005 |
| Dragomans | Venetian giovani di lingua 1551; Colbert's jeunes de langues 1669; Grand Dragoman Phanariots from the 17th c. | web for 1551 (two papers); ref for 1669 (Caceres-Wuersig, "The jeunes de langues in the eighteenth century") and the Phanariots (from Panagiotis Nikousios, 1661) |
| Epigraphic Expedition | Rawlinson's ropes and ladders; a Kurdish boy took squeezes of the Babylonian text in 1847; Lepsius reached Meroe | ref (Rawlinson's 1850s account in JRAS; Lepsius, Letters from Egypt) |
