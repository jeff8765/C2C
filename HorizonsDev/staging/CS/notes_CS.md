# Batch CS - "the Stage" (theatre and spectacle), round 8 "Crescendo"

Author `r8-cs`, 2026-11-15. Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in
`_work\gen_cs.py`; the batch's own rules are checked by `_work\verify_cs.py`. Re-run after any change:

    python HZ\staging\CS\_work\gen_cs.py
    python HZ\staging\CS\_work\verify_cs.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CS"
    python HZ\content\r8\research\coordinator\names_r8.py --batch CS

Last state: `verify_cs: 15 buildings (NW 2, REG 9, WW 4), 6 technologies, Athlete slots BIG_TOP 2, MUSIC_HALL 1,
0 problems`; validate_r8 `ERRORS: 0   WARNINGS: 0`; names_r8 `batch CS: 0 clash(es)`; the twelve great-people
names are in no other staged `gp_names_*.tsv` and not in `names_existing_r8.tsv`.

## Technologies (plan rows of TECH_PLAN_R8.tsv; texts in the GameText file)

| tech | era | cost col | prereq (plan) | leads to (plan) | advisor | flavours | effect |
|---|---|---|---|---|---|---|---|
| Ritual Masks | Prehistoric | 14 | Animism | Ceremony | culture | culture 4, religion 4, growth 2 | `bGoodyTech:1` (masks are folk knowledge everywhere; the Prehistoric whitelist entry) |
| Puppetry | Classical | 40 | Musical Notation | Animation | culture | culture 5, gold 2, growth 1 | - |
| Mystery Plays | Medieval | 45 | Guilds | Free Artistry | culture | culture 5, religion 4, gold 2 | - |
| Stagecraft | Renaissance | 51 | Renaissance Lifestyle | Romanticism | culture | culture 6, production 2, science 2 | - |
| Variety Theatre | Industrial | 70 | Gas Lighting (was Radio until the 2026-11-15 repair) | Mass Media (and CB's Comics) | culture | culture 5, gold 4, growth 1 | - |
| Immersive Cinema | Atomic | 85 | Urban Culture | Virtual Reality | culture | culture 6, gold 3, science 2 | - |

One effect in six. Every pedia names the live technology it leads to (checked by verify_cs) and touches its
prerequisite (spirits in all things / music / craft guilds / court life / radio / the cities).

Plan change (coordinator, 2026-11-15): Variety Theatre will hang from Gas Lighting (as in the draft), not Radio; the
architect is repairing it in the plan. The pedia now opens with gas (Lyceum, Drury Lane and Covent Garden all lit by
gas by 1817 - Wikipedia "Gas lighting") and the gaslit saloons, and names radio only as history, not as the parent.
Puppetry follows Musical Notation rather than Drama; the pedia mentions the gamelan.

## Quotations (all four texts of each technology are in the GameText file)

| tech | quotation | source (checked) |
|---|---|---|
| Ritual Masks | "Man is least himself when he talks in his own person. Give him a mask, and he will tell you the truth." - Oscar Wilde | "The Critic as Artist", part II, in *Intentions* (1891); verified word for word in Project Gutenberg ebook 887 (gutenberg.org/cache/epub/887/pg887.txt) |
| Puppetry | "Fools, in faith. They give me a livelihood by coming to view my marionettes." - Xenophon, Symposium | Xenophon, *Symposium* ch. 4 (the Syracusan's answer, 4.50-4.56), trans. O. J. Todd, Loeb (1922); verified at cts.perseids.org/read/greekLit/tlg0032/tlg004/perseus-eng2/4.50-5.5. Kept by the coordinator's decision (2026-11-15: a quotation from the same source does not repeat ZD's story); the anecdote itself is out of the pedia. Spare if ever needed: Hamlet 3.2 "I could interpret between you and your love, if I could see the puppets dallying." (verified, shakespeare.mit.edu) |
| Mystery Plays | "Whom do ye seek in the sepulchre, O followers of Christ?" - Quem quaeritis | the Easter dialogue (10th century), English of John Gassner, *Medieval and Tudor Drama*, as quoted in Wikipedia "Quem quaeritis?" |
| Stagecraft | "Oh, to make boards to speak! There is a task: Painting and carpentry are the soul of masque." - Ben Jonson | "An Expostulation with Inigo Jones" (1631), lines 49-50, Cambridge Edition of the Works of Ben Jonson Online (hcmc.uvic.ca/eol/cambridge/benjonson/works/verse/ver_expostulation_msp.html); Jonson mocks Jones's scenery - the quarrel is the point |
| Variety Theatre | "The working-man who went to the music-hall and saw Marie Lloyd and joined in the chorus was himself performing part of the work of acting..." - T. S. Eliot | "London Letter", *The Dial* vol. 73 (December 1922), Wikisource Page:The Dial (Volume 73).djvu/780 (the sentence continues "; he was engaged in that collaboration..."); reprinted as "Marie Lloyd" |
| Immersive Cinema | "...apparatus to stimulate the senses of an individual to simulate an actual experience realistically." - Morton Heilig, Sensorama patent, 1962 | US Patent 3,050,870, "Sensorama simulator", M. L. Heilig, filed 10 Jan 1961, granted 28 Aug 1962, first sentence of the description (patents.google.com/patent/US3050870A) - a primary-document epigraph |

## Buildings

Costs: the house table at each technology's cost_col (x1 / x2 / x6). All Earth, `iHurryCostModifier` 100, none
obsoletes (the Stage's houses still play; the capstone needs a never-obsolete prerequisite anyway).

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Mask Dance Ground | ordinary | Ritual Masks | 80 | +1 happy, +1 culture, crime -3 | Masks (Mask Carver, Personal Adornments col 9) |
| Shadow Theatre | ordinary | Puppetry | 280 | +1 happy, +2 culture, education +3 | Leather (Tanning col 11) |
| Water Puppet Pavilion | ordinary | Puppetry | 280 | +1 happy, +1 culture, +1 happy with Rice, tourism +1 | fresh water |
| Pageant House | ordinary | Mystery Plays | 332 | +1 happy, +1 gold, +2 culture, tourism +2 | Guild Hall in the city (Guilds col 45) |
| Noh Stage | ordinary | Mystery Plays | 332 | +1 happy, +3 culture, 1 Artist slot | Mask Dance Ground in the city |
| Scene Painters' Loft | ordinary | Stagecraft | 410 | +3 culture, 1 Engineer slot | Theatre in the city, Dye |
| Music Hall | ordinary | Variety Theatre | 870 | +2 happy, +3 gold, +2 culture, **1 Athlete slot**, +2 XP for ENTERTAINER units trained here, crime +2 | Tavern, Pub or Saloon |
| Big Top | ordinary | Variety Theatre | 870 | +2 happy, +2 gold, +1 culture, **2 Athlete slots**, tourism +3 | Horses |
| Giant-Screen Cinema | ordinary | Immersive Cinema | 1685 | +2 happy (+1 with Hit Movies), +4 gold, +2 culture, tourism +3, education +3 | Movie Theatre in the city, power |
| York Mystery Plays | WW | Mystery Plays | 1992 | +4 culture (doubles), +1 happy in every city with a Guild Hall and in every city with a Pageant House, tourism +5 | pop 5, Pageant House |
| Teatro Olimpico | WW | Stagecraft | 2460 | +5 culture (doubles), every Theatre +1 culture, education +10, tourism +6, Great Artist 2 | pop 6, Scene Painters' Loft |
| Comedie-Francaise (`BUILDING_HZ_CAPSTONE_STAGE`) | NW capstone | Stagecraft | 820 | every Scene Painters' Loft +1 gold +1 culture, every Pageant House and Shadow Theatre +1 culture; +4 culture, 2 Artist slots, Great Artist 1, tourism +4; `FreePromoTypes PROMOTION_HZ_TRADITION_STAGE` | 2 Scene Painters' Lofts + 2 Pageant Houses + 2 Shadow Theatres in the empire (scaled by map size; none obsoletes) |
| Le Chat Noir | WW | Variety Theatre | 5220 | +3 gold, +6 culture (doubles), +25 percent Great People, +1 happy in every city with a Shadow Theatre, Great Artist 2, tourism +6 | pop 8, Music Hall |
| Labyrinth Pavilion | WW | Immersive Cinema | 10110 | +5 research, +8 culture (doubles), every Giant-Screen Cinema +2 gold +1 culture, tourism +10, Great Engineer 2 | pop 10, Giant-Screen Cinema |
| Cinematheque Francaise | NW | Immersive Cinema | 3370 | +2 research, +4 culture, every Movie Theatre +1 culture, education +10, Great Artist 1 | Movie Theatre in the city |

Envelope (live, read with my own scripts): Prehistoric ordinary buildings at cols 11-16 give +1 happy, +1 culture,
-2..-5 crime (Crafts Hut, Taxperson, Chief's Hut); Classical cols 38-42 +1 happy, +1..+3 culture (Theatre +2 happy,
+3 culture, 2 Artists); Court Theatre / Ballet School (TS, col 55) +1 happy, +2..+3 culture, Artist slots; Movie
Theatre (col 69) +2 happy, +3 gold +3 culture; Atomic cols 83-87 +1 happy, +1..+4 commerce (Battlebot Arena +4/+4).
Wonders: Theatre of Dionysus / Globe (culture 6 doubling, pop 3); Bolshoi, Bayreuth, Broadway (cols 67-68: culture
6-10, tourism 6-10, GP 2); Atomic WWs cols 82-87 (commerce 5-20). Where unsure I stayed at or below them.

Decisions:
* **Quota: 9 ordinary buildings, not 8** (round(1.3 x 6) = 8). The plan's Mystery Plays names two traditions that
  rose together - the guild cycles and Noh - and each got its working place (Pageant House, Noh Stage). The
  coordinator accepted 9 on 2026-11-15 ("Keep all 9 ordinary buildings"). WW 4 =
  round(0.6 x 6); NW 2 = the capstone plus one famous institution that is not a World Wonder (guide 4.1): the
  Cinematheque, the archive of performances - the Stage's way into the Chronicle ("every performance can be kept",
  scout page section 4).
* Capstone on Stagecraft (4th of 6), the oldest active theatre company (1680) as the "guild" of the Stage. Tradition
  block exactly as `staging\NT\capstone_tag_NT.md`, behind `USE_TRADITION = True`, emitted immediately before
  `<MapCategoryTypes>`, no condition. traditions_NT.tsv: STAGE qualifies ENTERTAINER units, +1 happiness where they
  stand.
* Athlete (section 3 item 3): Music Hall 1 (the strongman's and the acrobats' turn on a variety bill), Big Top 2
  (riders, acrobats, trapeze). Block exactly as `staging\YS\specialists_YS.tsv`.
* No Preparedness (not one of the five threads), no space buildings (the thread ends in the Atomic era), no units:
  the pack already has eight touring troupes (Thespian Wagon, Commedia Troupe, Vaudeville Troupe, Circus Caravan,
  Troubadours, Epic Singers, Hologram Revue, Zero-G Acrobats); a puppet troupe would need round 4's Perform-mission
  Python, and the Vaudeville Troupe is proposed as a re-home instead.
* Ownership (guide 4.6 and round 7's lists): no opera house, ballet or music club (the Song's); the Teatro San
  Cassiano, Court Theatre and Ballet School (TS) are left alone; theatres, circuses, cinemas, music halls as places of
  variety are CS's. G17 (puppets and the circus) is used: Shadow Theatre, Water Puppet Pavilion, Big Top.
* Engine facts used (read in `HZ\engine\c2c\Sources`): `BuildingHappinessChanges` is player-wide
  (`CvPlayer::processBuilding`, CvPlayer.cpp 7593-7596, `changeExtraBuildingHappiness`);
  `UnitCombatFreeExperiences` is the city's (CvCity.cpp 5106-5108, applied to units trained there at 3234-3241);
  `GlobalBuildingExtraCommerces` -> `getGlobalBuildingCommerceChanges` (CvCity.cpp 5125). FreePromoTypes: NT's note.
* Text: "Comedie-Francaise", "Cinematheque Francaise", "Le Chat Noir" plain ASCII (no entities; the generator's
  escape turns `&` into "and").

## Re-homes

`tools\rehome_check.py` cannot answer for round-8 technologies ("TECH_HZ_PUPPETRY is not a technology of the game or
of the round-7 plan", exit 3) - reported to `main` 2026-11-15. I did the same test by hand: old and new cost column
(old = the live tech's column in hz_refs / cost_columns, new = the plan's cost_col), and every live or staged XML
entry that names the item (my own comment-blanking scan of Assets\XML and Assets\Modules) and whether it would wait
longer. When the tool learns TECH_PLAN_R8.tsv, re-run `python HZ\tools\rehome_check.py --table HZ\staging\CS\rehome_CS.tsv`.

Proposed (rehome_CS.tsv):
* `UNIT_HZ_VAUDEVILLE_TROUPE` (UA, round 2) Gas Lighting (col 64) -> Variety Theatre (col 70). It is exactly the
  subject. Nothing upgrades into it, no building / unit / project names it, no Python file names it (grep of
  Assets\Python); it still upgrades to the Celebrity. Manual verdict SAFE-LATER. (A pack item: no other round-8
  batch has asked for it as far as I can see.)

Considered and NOT proposed (later moves that strand something):
* `BUILDING_PUPPET_THEATER` Folk Dance (21) -> Puppetry (40): round 4's `BUILDING_HZ_HEROS_AUTOMATON_THEATRE`
  (Ancient Machinery, col 34) needs Puppet Theater OR Theatre; after the move its earliest alternative is the Theatre
  (39) - it would wait five columns longer. RISKY. Hence my Puppetry buildings are the forms the Puppet Theater is
  not: the shadow screen and the water stage.
* `BUILDING_MASK_CARVER` Personal Adornments (9) -> Ritual Masks (14): the World Wonder
  `BUILDING_JADE_DEATH_MASK_CARVER` (col 9) names it in a PrereqOrBuildings list and would wait to col 14. RISKY.
  The Mask Dance Ground uses the Carver's Masks instead.
* Not the subject: Globe Theatre (Elizabethan open stage, not the stage of illusion), Costume Shop, Drama School,
  Cabaret Voltaire (Dada's), Comedy Club, Drive-In, Virtual Reality Theater, Circus Caravan (Romanticism, col 62 - a
  circus but not variety; left alone).

## Great people (gp_names_CS.tsv)

Kan'ami (1333-1384), Zeami (c. 1363-c. 1443), Sebastiano Serlio (1475-c. 1554), Inigo Jones (1573-1652), Nicola
Sabbatini (1574-1654), Giacomo Torelli (1608-1678), Philip James de Loutherbourg (1740-1812), Charles Morton
(1819-1904), Rodolphe Salis (1851-1897), Lotte Reiniger (1899-1981), Fred Waller (1886-1954), Henri Langlois
(1914-1977). Not used because they are already in the game: Moliere, Andrea Palladio, Philip Astley, Jules Leotard.

## Sources of the facts (fetched 2026-11-14/15; Wikipedia unless named)

* Ritual Masks: Israel Museum "Face to Face: The Oldest Masks in the World" (11 Mar - 13 Sep 2014), twelve masks,
  about 9,000 years, one from Nahal Hemar reconstructed from 12 fragments, cave above the Dead Sea, ancestor cult
  (Live Science / National Geographic / Times of Israel / embassies.gov.il reports of the exhibition); "Egungun";
  "Gule Wamkulu".
* Puppetry: Xenophon as above (the quotation only; the showman sentence was removed from the pedia on 2026-11-15
  because it is story batch ZD's Puppetry story); "Shadow play" (Northern Song 960-1127, Karagoz materials, tholpavakoothu 41 nights,
  sbek thom, Le Chat Noir, Reiniger); "Wayang kulit" (buffalo and goat hide, blencong, gamelan, all night, 840 Jaha /
  903 Mantyasih inscriptions, UNESCO 2003 / 2008); sutradhara = "holder of the strings" (Theatre of India; its link
  to puppets is only a theory, so the text gives the meaning only); "The Adventures of Prince Achmed" (1926, oldest
  surviving animated feature); "Lotte Reiniger".
* Water Puppet Pavilion: "Water puppetry"; the 1121 Sung Thien Dien Linh stele at Long Doi pagoda (Duy Tien, Ha Nam),
  King Ly Nhan Tong, a water-puppet show for the king's birthday (vietnamtourism.vn national-treasure note; Vietnam
  National Museum of History; nhahatmuaroivietnam.vn).
* Mystery Plays / York / Pageant House: "Quem quaeritis?"; "Regularis Concordia (Winchester)" (c. 973, the monk in
  an alb, "as if in quest of something"); "York Mystery Plays" (1376, 48 pageants, guilds, Corpus Christi 23 May -
  24 June, 12 stations, manuscript 1463-1477 British Library, 1548 / 1569, revival 1951 St Mary's Abbey, E. Martin
  Browne); "Mystery play" (Chester, Towneley/Wakefield); pageant houses: York Memorandum Book A/Y 1377 (house for
  three pageants), Toft Green / Pageant Green 1387 (METS edition of the York plays, via search summary; the page
  itself refused the fetch), Roger Burton's Ordo Paginarum 1415 (core.ac.uk), leasing of pageant houses to guilds
  (Cambridge note on Leach); "Kan'ami" (1333-1384, Yoshimitsu 1374); "Zeami Motokiyo"; "The Theatre" (1576, Burbage,
  timbers to the Globe 1599).
* Noh Stage: "Noh" (hinoki, roof on four pillars from Shinto pavilions, pillar names, pine on the kagami-ita,
  hashigakari, dengaku, Edo patronage, UNESCO 2008 "Nogaku theatre").
* Stagecraft / Scene Painters' Loft: "Sebastiano Serlio" (Book II, Paris 1545, comic / tragic / satiric scenes);
  "Teatro Farnese" (Aleotti, 1618, "first permanent proscenium" in some sources - written "an early permanent
  proscenium"); "Nicola Sabbatini" (1574-1654, Pratica 1638); "Giacomo Torelli" (1608-1678, Novissimo 1641, crews of
  up to sixteen, "grande stregone", machines destroyed, drawings in the Encyclopedie 1772); "Inigo Jones";
  "Philip James de Loutherbourg" (Drury Lane 1771-1785, slides and transparencies, Eidophusikon 1781).
* Teatro Olimpico: "Teatro Olimpico" (1580-1585, Palladio d. August 1580, Silla, Scamozzi, seven streets, 3 March
  1585 Oedipus Rex with music by Andrea Gabrieli, oldest surviving stage set, Accademia Olimpica 1555, UNESCO 1994).
* Comedie-Francaise: "Comedie-Francaise" (1680 decree of Louis XIV, Guenegaud + Hotel de Bourgogne, Guenegaud = Marais
  + Moliere's troupe 1673, Maison de Moliere, oldest active company, societaires / pensionnaires, Salle Richelieu
  31 May 1799). The exact day of 1680 differs between sources, so the text gives the year only.
* Variety Theatre / Music Hall: "Music hall" (Canterbury 1852, 32 halls 1865, 78 + 300 in 1878, acts, Sandow, 1914
  drink rule, interwar decline); "Charles Morton (impresario)" (1819-1904, Canterbury Arms 1849, 700 seats 1852, New
  Canterbury 1856, "Father of the Halls"); "Vaudeville" (Pastor, Keith and Albee, the bill, Palace 1913, 1926 talkies,
  radio, Benny, Burns and Allen); "Vitascope" (23 April 1896, Koster and Bial's).
* Big Top: "Philip Astley" (Easter Monday 4 April 1768, Patty, light dragoons, ring 42 ft, added acts); "Circus"
  (Royal Circus 4 Nov 1782, Dibdin coined "circus", Brown 1825 canvas tent - the article also gives 1826 once; big
  tops mid-century; Coup's circus trains); "Jules Leotard" (12 Nov 1859, Cirque Napoleon).
* Le Chat Noir: "Le Chat Noir" (18 Nov 1881, Salis, June 1885 move to Alfred Stevens's former house, rue Victor-Masse,
  weekly 1882-1895, Riviere's shadow theatre from late 1885, zinc from 1887, up to 20 assistants, L'Epopee 1888,
  Steinlen tour poster 1896, closed 1897); "Rodolphe Salis" (1851-1897, shared the master of ceremonies role with
  Aristide Bruant; the two articles give 19 and 20 March 1897 for his death - text gives the year only).
* Immersive Cinema / Giant-Screen Cinema / Labyrinth: "Cinerama" (Waller, 30 Sep 1952, Broadway Theatre, 146
  degrees); "CinemaScope" (Twentieth Century-Fox, anamorphic, TV competition; The Robe 1953); "IMAX" (Multiscreen
  Corporation Sept 1967, Kroitor / Ferguson / Kerr / Shaw, Tiger Child at Expo 70, Cinesphere May 1971, San Diego dome
  1973 with Voyage to the Outer Planets, 15/70, 18 x 24 m); "In the Labyrinth (film)" (NFB, Kroitor / Low /
  O'Connor, five storeys, three halls, eight balconies over four storeys, 288 speakers, cruciform five screens,
  5,545 shows, 1,324,560 visitors, forerunner of IMAX, 2007 exhibition); "Sensorama" (1955 paper, features, patent).
* Cinematheque Francaise: "Cinematheque Francaise" (1936, Langlois and Franju, Eisner, archive, New Wave, Feb / April
  1968, Gehry building 2005); "Henri Langlois" (1914-1977; co-founders Franju and Mitry).

## What I am unsure of

* The York pageant-house details (1377 house, 1387 Toft Green) come from a scholarly edition's text as summarised by
  a search; the edition's page refused a direct fetch (HTTP 403).
* "Water Puppet Pavilion": the 1121 stele is reported by Vietnamese national sources; English Wikipedia only says
  "as far back as the 11th century".
* The web-search budget of the session ran out during the work (WebFetch kept working); every fact in the texts was
  checked before that or by direct fetch, nothing was left unverified in the texts.
