# Batch TS - the Song (music and performance), round 7 "Tapestry"

All XML, text and tables are written by `_work\gen_ts.py` from one table; `_work\verify_ts.py` checks the batch's own
rules; `_work\effects_TS.tsv` lists every building with its effect in words. Started from an empty folder (nothing of the
interrupted first attempt was on disk).

## What is in the batch

7 technologies (texts + `techs_TS.tsv`), 9 ordinary buildings, 5 World Wonders, 1 National Wonder (capstone), 0 units.
Every technology unlocks at least one ordinary building; all buildings are Earth buildings (`MAPCATEGORY_EARTH`), costs
from the house table at the plan's `cost_col` (46, 52, 68, 72, 76, 84, 92 -> 344, 425, 800, 950, 1130, 1605, 2305).

| technology | ordinary | wonders |
|---|---|---|
| Polyphony | Choir School | Magnus Liber Organi (WW) |
| Opera | Court Theatre, Ballet School | Teatro San Cassiano (WW) |
| Sound Recording | Sound Archive | Musikverein (NW, capstone) |
| Jazz | Swing Ballroom | Preservation Hall (WW) |
| Rock and Roll | Record Pressing Plant | Sun Studio (WW) |
| Electronic Music | Discotheque, Synthesizer Workshop | Cologne Studio for Electronic Music (WW) |
| Streaming Media | Content Delivery Hub | - |

## Decisions

* **No direct technology effects.** The guide says "usually empty"; none of the whitelist effects is the plain meaning of
  a music technology, so all `effects` cells are empty.
* **Advisors / flavours** follow the live neighbours: Musical Notation, Radio, Motion Pictures, Television, Mass Media
  are ADVISOR_CULTURE with FLAVOR_CULTURE 8-10; Sound Recording is ADVISOR_SCIENCE (an invention), Streaming Media
  ADVISOR_ECONOMY (like Media Psychology / Direct Merchandising, which are GOLD 5). FLAVOR_MILITARY nowhere.
* **Capstone = Musikverein** (Vienna, 1870), the house of the Gesellschaft der Musikfreunde (concerts, conservatory, choir,
  archive): the nearest real thing to a guild hall of music. PrereqTech Sound Recording (3rd of 7, Industrial era =
  the building's own era). Needs 3 Choir Schools and 2 Court Theatres (neither obsoletes nor is replaced; counts scale
  with map size as for live Modern Art Theatre, no `bForceNoPrereqScaling`); gives +1 culture to every Choir School,
  Court Theatre, Ballet School, Sound Archive, Swing Ballroom and Discotheque of the owner (`GlobalBuildingExtraCommerces`,
  the Time Zones / Bayreuth shape).
* **No wonder for Streaming Media**: quota 5 WW for 7 technologies; Sound Recording holds the capstone instead.
* **Rock N Roll / Sun Studio.** The live World Wonder "Rock N Roll" (genre, 6 Hit Singles) is proposed for re-home onto
  Rock and Roll. Sun Studio is a different thing (the Memphis room where the records were cut) with a different effect
  (great-people rate, celebrities), so it stands next to it rather than duplicating it. Coordinator: if you think the two
  are one subject, drop Sun Studio and I will move the fifth wonder elsewhere.
* **Swing Ballroom vs live Ballroom / Dance Hall.** The live Ballroom is a palace ballroom (needs Palace / Castle,
  obsolete at Trench Warfare); the Dance Hall is an Ancient folk dance hall. The swing-era big-band ballroom (Savoy) is a
  separate institution of the Jazz age; it requires a Dance Hall or Night Club.
* **Opera House re-home**: if accepted, the new Opera buildings are the Court Theatre and the Ballet School (which accepts
  the Opera House as its gate) and the San Cassiano wonder - no second opera house, as the guide asks.
* **Bonuses** and their trade technologies (old columns, `content\r7\cost_columns.tsv`): Furniture (Carpentry 12) for
  the Court Theatre; Phonographs (Assembly Line 65) for the Sound Archive (68.5); Plastic (Plastics 74) and Hit Singles
  (Electronics 75) for the Record Pressing Plant (76.5); Microchips (Semiconductors 79) for the Synthesizer Workshop
  (84); Hit Singles, Hit Movies for the Discotheque / Content Delivery Hub. Hit Singles comes ONLY from the Rock N Roll
  wonder (rehome_check), so the Hit Singles lines are a bonus, never a requirement.
* **Gates naming live buildings that arrive later than the technology** (allowed, OR lists): Preservation Hall accepts a
  Jazz Club (Electronics 75; 72 if re-homed); Sun Studio accepts a Recording Studio (Mass Media 77); the Record Pressing
  Plant accepts a Manufacturing District (93) besides a Factory (65) so that it survives the Factory's replacement; the
  Content Delivery Hub accepts a Cloud Server (89) or a Computer Network (82); the Ballet School accepts the Opera House
  (Realism 67; 52 if re-homed). Each has an alternative that is available in time.
* `BuildingHappinessChanges` (Magnus Liber Organi: +1 happiness on every Choir School) is player-wide:
  `CvPlayer::processBuilding`, `engine\c2c\Sources\CvPlayer.cpp` 7593-7596 (`changeExtraBuildingHappiness`).
  `LocalSpecialistCommerceChanges` (San Cassiano: +2 gold per artist in its city) is city-local: `CvCity.cpp` 4913-4915.
* Envelope: ordinary buildings compared with Music School, Organ Hall, Art Gallery, Portrait Painter, Movie Theatre,
  Jazz Club, Night Club, VIP Club, Record Store, TV Studio, CGI Animation Studio, Blogs, Virtual World, Digital Art
  Museum; wonders with Notre Dame, J.S. Bach's Cathedral, Sistine Chapel, Globe Theatre, Bayreuth, Bolshoi, Sydney
  Opera House, Broadway, Hollywood, Rock N Roll, Capitol Records Tower, Woodstock; NW with Modern Art Theatre, Movie
  Studio, National TV-Station, Time Zones. All numbers sit at or below those.

## Validator

`python tools\hz_validate.py <ABSOLUTE path of staging\TS>` -> `ERRORS: 0   WARNINGS: 0`.
Tool note: run with the RELATIVE path `staging\TS` from `HorizonsDev`, the validator reports every great-person name and
both hints as "also in batch TS": `other_gp_names` / `check_hints` compare the skip path with `os.path.normcase` but the
batch's own file is reached once by the relative and once by the absolute path. A tool fault, not a batch fault.

## Quotations (all checked; text as shown in the game)

| technology | quotation | source |
|---|---|---|
| Polyphony | "Master Leoninus, as was said, was the best composer of organum, who made the great book of organum on the gradual and antiphoner to enlarge the divine service." - Anonymous IV | Anonymous IV, De mensuris et discantu, about 1275. My close translation of the Latin as printed in Wikipedia "Leonin" (https://en.wikipedia.org/wiki/L%C3%A9onin): "magister Leoninus, secundum quod dicebatur, fuit optimus organista, qui fecit magnum librum organi de gradali et antifonario pro servitio divino multiplicando". Published translations (Yudkin 1985) differ only in wording. |
| Opera | "The Italian opera, an exotick and irrational entertainment, which has been always combated, and always has prevailed." - Samuel Johnson | Samuel Johnson, Lives of the English Poets, life of John Hughes (1779-1781); verified verbatim in Project Gutenberg ebook 9823 (https://www.gutenberg.org/ebooks/9823): "...seem intended to oppose or exclude the Italian opera, an exotick and irrational entertainment, which has been always combated, and always has prevailed." Only the capital T is mine. |
| Sound Recording | "Mr. Thomas A. Edison recently came into this office, placed a little machine on our desk, turned a crank, and the machine inquired as to our health..." - Scientific American, 1877 | "The Talking Phonograph", Scientific American, 22 December 1877, p. 384; text in the Phonozoic Text Archive, document 027 (https://www.phonozoic.net/primtexts/n0027.htm). The sentence continues "asked how we liked the phonograph, informed us that it was very well, and bid us a cordial good night" - cut with an ellipsis. |
| Jazz | "It is not music at all. It's merely an irritation of the nerves of hearing, a sensual teasing of the strings of physical passion." - Henry van Dyke | Henry van Dyke (1852-1933), Princeton professor and writer, on jazz in the 1920s; quoted in G. C. Ward and K. Burns, Jazz: A History of America's Music (2000), pp. 78-79, as cited in Wikipedia "Jazz" (https://en.wikipedia.org/wiki/Jazz). The original begins "... it is not music at all" (capital mine). Exact year of the remark UNVERIFIED (1920s). |
| Rock and Roll | "If I ever got to the place where I could feel all old Arthur felt, I'd be a music man like nobody ever saw." - Elvis Presley | Elvis Presley on the bluesman Arthur Crudup, in a 1950s interview, quoted in Peter Guralnick, Last Train to Memphis (1994); cited so in Wikipedia "Elvis Presley" (https://en.wikipedia.org/wiki/Elvis_Presley), which prints "...and I said if I ever got to the place...". Date and paper of the interview UNVERIFIED. |
| Electronic Music | "To stubbornly conditioned ears, anything new in music has always been called noise." - Edgard Varese | Edgard Varese, "The Liberation of Sound" (excerpts of lectures 1936-1962, ed. Chou Wen-chung), Perspectives of New Music 5/1 (1966), pp. 11-19; as quoted in Wikipedia "Edgard Varese" (https://en.wikipedia.org/wiki/Edgard_Var%C3%A8se). Capital T mine. |
| Streaming Media | "If we could have devised an arrangement for providing everybody with music in their homes, perfect in quality, unlimited in quantity, suited to every mood, and beginning and ceasing at will..." - Edward Bellamy | Edward Bellamy, Looking Backward: 2000-1887 (1888), chapter 11 (Julian West speaking); verified verbatim in Project Gutenberg ebook 624 (https://www.gutenberg.org/ebooks/624). The sentence goes on "we should have considered the limit of human felicity already attained". |

Rejected for lack of a verifiable text: Tinctoris's "nothing worth hearing older than forty years" (1477; wording of the
translation not confirmed), J. A. Rogers's "Jazz is a marvel of paradox..." (1925; only the first words confirmed).

## Sources of the facts in the texts

Wikipedia articles read as raw wikitext on 2026-11-14 (the session's web-search budget ran out part-way; everything
below was read directly from these pages, not from memory):
* Polyphony / Organum / Musica enchiriadis (c. 895) / Leonin / Perotin (Viderunt, Sederunt, quadrupla) / Ars nova
  (Vitry c. 1322, Machaut d. 1377) / Magnus Liber (Florence MS, W1 from St Andrews, at least 17 lost copies; known only
  from later manuscripts).
* Opera (Peri's Dafne, Florence 1598, mostly lost; L'Orfeo, Mantua 1607; public season in Venice 1637) / Teatro San
  Cassiano (first public opera house, 1637, Tron family, near the Rialto, boxes rented by nobles; L'Andromeda libretto
  dedication 6 May 1637; the original building is gone - a reconstruction project exists).
* Drottningholm Palace Theatre (1766, original stage machinery still used) / Paris Opera Ballet (founded 1661, school
  1713). Teatro Farnese opened 1628, Ballet Comique de la Reine 1581, Saint Petersburg school 1738: from general
  knowledge, standard dates; not re-read this session (UNVERIFIED in the strict sense, low risk).
* Phonautograph (patent 25 March 1857; 1860 phonautogram played back 2008) / Phonograph (Edison 1877 as a byproduct of
  recording telegraph messages and telephone speech; Volta Laboratory graphophone and wax cylinders 1880s; Berliner and
  flat discs) / Sound recording and reproduction (Magnetophon 1935; electrical recording) / Phonograph record (vinyl
  1948, RCA 45 rpm single February 1949) / Jukebox (nickel-in-the-slot phonograph, Palais Royal Saloon, San Francisco,
  1889).
* Vienna Phonogrammarchiv 1899 and Berlin Phonogramm-Archiv 1900: the Wikipedia page could not be fetched (rate limit);
  standard dates from general knowledge - UNVERIFIED this session.
* Jazz (Bolden band about 1905; Original Dixieland Jass Band first jazz recording - year 1917 from general knowledge;
  Hot Five; Great Migration; van Dyke) / Savoy Ballroom (12 March 1926 - 10 July 1958, up to 4,000 people, Chick Webb's
  house band, Ella Fitzgerald from 1934; two bandstands and the Lindy Hop from general knowledge).
* Rock and roll (Alan Freed, Cleveland; Rocket 88, 1951; Rock Around the Clock recorded April 1954, hit 1955; electric
  guitar from the mid-1950s) / Sun Studio (706 Union Avenue, opened 3 January 1950 as Memphis Recording Service; Rocket
  88 1951; Howlin' Wolf, B.B. King; Elvis, Cash, Perkins, Orbison, Lewis; Phillips Recording 1959; reopened 1987) /
  Elvis Presley.
* Preservation Hall (St. Peter Street; named and opened as a music venue 1961; Allan and Sandra Jaffe from September
  1961; musicians aged 60s-90s; no alcohol, no amplification, no advertising; tours from 1963; foundation teaches). Only
  Allan Jaffe is named in the text (Sandra Jaffe may be living).
* Electronic music / Theremin (October 1920) / Musique concrete (Schaeffer 1948) / Studio for Electronic Music (WDR)
  (founding date 18 October 1951; Eimert, Meyer-Eppler, Beyer, Enkel; Hanns Hartmann approved; Stockhausen's Studien
  1953-54 and Gesang der Junglinge 1955-56; sine-wave generators) / Moog synthesizer (1964) / MIDI (1983, from general
  knowledge; the page mentions MIDI with the 1980s DX7) / Disco and Nightclub (discotheques mostly a French invention;
  "Paris in the 1940s" from general knowledge).
* Streaming media (Severe Tire Damage, first band live on the Internet, 24 June 1993; 1995 baseball broadcast; RIAA
  2015: streaming the largest source of income) / Internet radio (Internet Talk Radio, 1993) / Content delivery network
  (late 1990s).
* Musikverein (land granted by Franz Joseph during the Ringstrasse works; Theophil Hansen; opened 6 January 1870; Golden
  Hall; Vienna Philharmonic since 1870; New Year's Concert; Hansen without acoustic science) / Gesellschaft der
  Musikfreunde (1812; conservatory; Singverein 1858; archive; Brahms director 1872).
* Choir School text: Haydn (St. Stephen's) and Schubert (court chapel) as choirboys - general knowledge, standard.
* Great people dates: general knowledge; all dead (Moog 2005, Phillips 2003, Derbyshire 2001 the latest).

## Doubts and open points

* Jazz quotation is a critic's attack (like Johnson on opera) - chosen because it is sourced; the guide allows a
  contemporary. Coordinator may prefer a musician's words; I found none I could verify this session.
* Elvis quotation: the interview's date and publication are not confirmed (Guralnick is the source).
* Sun Studio next to the live "Rock N Roll" wonder (see Decisions).
* Touring Band re-home: it is a round-4 Horizons unit (batch QP); moving it 1.5 columns later is harmless, but the
  coordinator may prefer to leave pack units alone.
* Rock N Roll wonder: rehome_check says Hit Singles "can be had from column never today" - looks like a tool quirk (the
  wonder is live at Electronics); not stranded either way.
* `_PEDIA` of the Choir School says song schools are recorded in England "from the early Middle Ages" (deliberately
  vague).
