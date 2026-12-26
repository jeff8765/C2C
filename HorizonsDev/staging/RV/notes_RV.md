# Batch RV - the Screen (round 11 "Grandeur"): recorded and broadcast images

Author `r11-rv`, 2026-11-28. Generator `_work\gen_rv.py` (ONE table; never hand-edit the XML), checker `_work\verify_rv.py`,
fact check `_work\factcheck_RV.md`. Capstone / tradition name SCREEN. Scout page `content\r11\scout\screen.md`.

**Review 2026-11-28 (r11-rev-t5): read `_work/review_RV.md` first - it supersedes the plan state, values, space-building homes and the Hoyle quotation below.**

## 1. The list (written first; every name passed through `names_r11.py --mine RV`, all free on 2026-11-28)

Technologies (draft `must`, 7): Camera Obscura (plan: Medieval, x 58, cost_col 49), Magic Lantern (plan: Renaissance,
x 69, cost_col 56), Documentary Film (draft Industrial), Videotape (draft Atomic), Overview Imagery (draft Atomic),
Digital Imaging (draft Information), Volumetric Capture (draft Information). Spare Stereoscopy (Industrial): texts and
one building are prepared in the generator and written ONLY if the plan places the technology for RV. Spare Synthetic
Media: not prepared (the thread ends at the Information / Nanotech threshold, as the scout and the task say).

| Type | name | kind | technology | gates | effect (one line) |
|---|---|---|---|---|---|
| BUILDING_HZ_VIEW_PAINTERS_STUDIO | View Painters' Studio | REG | Camera Obscura | - | +1 gold, +2 culture, tourism |
| BUILDING_HZ_OUTLOOK_TOWER | Outlook Tower | WW | Camera Obscura | pop 6, View Painters' Studio | happiness, culture (doubles), studios +1 culture, Great Artists |
| BUILDING_HZ_LANTERN_THEATRE | Lantern Theatre | REG | Magic Lantern | Glassware | +1 happy, gold, culture, education |
| BUILDING_HZ_ROYAL_POLYTECHNIC_INSTITUTION | Royal Polytechnic Institution | WW | Magic Lantern | pop 6, Lantern Theatre | happiness, research, culture, lantern theatres +1 culture, Great Scientists |
| BUILDING_HZ_NEWSREEL_THEATRE | Newsreel Theatre | REG | Documentary Film | Movie Theatre | +1 happy, gold, culture, espionage |
| BUILDING_HZ_CAPSTONE_SCREEN | GPO Film Unit | NW (capstone) | Documentary Film | 2 Lantern Theatres, 2 Newsreel Theatres | strengthens studios, lantern and newsreel theatres; Tradition of the Screen |
| BUILDING_HZ_VIDEO_RENTAL_STORE | Video Rental Store | REG | Videotape | - | gold, +1 happy each with Hit Movies / Televisions |
| BUILDING_HZ_EARTH_OBSERVATION_CENTRE | Earth Observation Centre | REG | Overview Imagery | University, power | research, espionage, education |
| BUILDING_HZ_EROS_DATA_CENTER | EROS Data Center | WW | Overview Imagery | pop, Earth Observation Centre, power | research (+percent), espionage, observation centres stronger, Great Scientists |
| BUILDING_HZ_EARTH_VIEWING_CUPOLA | Earth-Viewing Cupola | REG space | Overview Imagery | - | space: research, culture, espionage, +1 happy |
| BUILDING_HZ_DIGITAL_CINEMA | Digital Cinema | REG | Digital Imaging | Movie Theatre, power | +1 happy, gold, culture; +1 happy with Hit Movies |
| BUILDING_HZ_VIRTUAL_PRODUCTION_STAGE | Virtual Production Stage | REG | Volumetric Capture | Movie Studio or TV Studio, power | gold, culture, artist slot |
| BUILDING_HZ_LIGHT_STAGE | Light Stage | WW | Volumetric Capture | pop, Virtual Production Stage, power | culture (+percent), artists, production stages stronger, Great Artists |
| BUILDING_HZ_VOLUMETRIC_PLAYHOUSE | Volumetric Playhouse | REG space | Volumetric Capture | - | space: culture, gold, +1 happy, artist slot |
| BUILDING_HZ_STEREOVIEW_STUDIO | Stereoview Studio | REG (spare) | Stereoscopy | - | only if the plan places Stereoscopy |

Counts: 7 technologies; 9 ordinary buildings (2 orbital), 4 World Wonders (one per technology, four technologies), 1
capstone; 0 units; 0 re-homes. By era (provisional where the plan lacks the technology): Medieval 1 REG + 1 WW,
Renaissance 1 REG + 1 WW, Industrial 1 REG + capstone, Atomic 3 REG (1 orbital) + 1 WW, Information 3 REG (1 orbital) + 1 WW.
Changes after the list: the capstone's bonus to View Painters' Studios was dropped (value trim, section 2); the Newsreel
Theatre's gate is the core Movie Theatre; the Stereoview Studio needs a Photography Studio.

## 2. Decisions

- **Prices** from `TECH_PLAN_R11.tsv` at every run. Placed today (2026-11-28): Camera Obscura (Medieval, cost_col 49),
  Magic Lantern (Renaissance, cost_col 56). PROVISIONAL (draft era middle): Documentary Film 66, Videotape 78,
  Overview Imagery 78, Digital Imaging 91, Volumetric Capture 91. Re-run `gen_rv.py` + `verify_rv.py` once the plan
  holds them; World Wonder and capstone values scale with the price, the margins below are comfortable.
- **Values** (`verify_rv.py`, wonder_rebalance model, provisional prices): Outlook Tower 9.2 per 1,000 (Medieval median
  6.7), Royal Polytechnic Institution 8.1 (Renaissance 4.1), EROS Data Center 8.6 (Atomic 5.2), Light Stage 5.9
  (Information 3.5). Capstone GPO Film Unit 18.4 against the 1.5 x target 12.5 (the first draft had 34.6 - trimmed so
  that it does not repeat RP's over-strong capstone; it now strengthens only its two prerequisite buildings).
- **Capstone** on Documentary Film (third of seven technologies, Industrial): a national film unit is an institution one
  civilization has once. Prerequisites 2 Lantern Theatres + 2 Newsreel Theatres - own ordinary buildings that never
  obsolete. Tradition `PROMOTION_HZ_TRADITION_SCREEN` (staged by NA: +1 sight for aircraft and balloons, aerial
  photography) is on.
- **No obsolescence** anywhere in the batch (the capstone's prerequisites must stay active; no XR target needed). The
  Video Rental Store would honestly retire with streaming - left to the coordinator (it would need an XR target and an
  XR fold).
- **Space buildings** on the two latest technologies as the task says: Earth-Viewing Cupola (Overview Imagery) and
  Volumetric Playhouse (Volumetric Capture). Both technologies lie before Nanotech, so the buildings are judged with the
  Nanotech caps (as `validate_r11` R11-SPACE does) and priced at their own Atomic / Information cost column - cheap when
  the first habitats appear, so their effects stay under half the Nanotech cap.
  - Earth-Viewing Cupola (cap: R9 Nanotech ordinary): commerce 18 of 40 (research 8, culture 4, espionage 6),
    happiness 1 of 4, 1 of 2 slots, no percent, no food, no per-citizen line. Distinct from round 9's Blue Marble
    Gallery (BC, culture 50 + artists: the view as art) - the cupola is the observing window.
  - Volumetric Playhouse (cap: R9 Nanotech ordinary): commerce 18 of 40 (gold 4, culture 14), happiness 1 of 4, 1 of 2
    slots, tourism 10, no percent. Distinct from BC's Hologram Atelier (Holographics) and FutureBuildings' Light-Lag
    Broadcast Relay (Media Hivemind): this one ships recorded performances between habitats.
- **Distinct from neighbours**: no theatre / circus / cinema as spectacle (the Stage, CS: Giant-Screen Cinema, Paris
  Film Archive, Immersive Cinema), no painting / print (the Brush), no lens making (the Lens, CL: Camera Works), no
  press or networks (the Word), no recorded sound (the Song). The core Photography Studio, Movie Theatre, Movie Studio,
  TV Studio are used as GATES only.
- **No brands or living companies as item names**: GPO Film Unit (1933-1940, became the Crown Film Unit, dissolved
  1952), Royal Polytechnic Institution (historical name; the body became a polytechnic college, today a university),
  EROS Data Center (the historical name of the USGS centre, today "Center for Earth Resources Observation and
  Science"), Outlook Tower (Geddes' name). Ampex, CBS, Kodak, Bell Labs, the NFB, ILM are not item names; Bell
  Laboratories and Canada's national film board appear only as history in pedia texts.
- **Re-homes: none.** Nothing live is about the camera obscura, lantern, documentary, videotape, Earth observation,
  digital imaging or volumetric capture (registry search: Camera Works is the Lens's, Blue Marble Gallery and The
  Overview Institute are space-age content of their own technologies, Earthrise Gardens is Cosmic Perspective's).
- **Technology effects: none** (the whitelist's early-era effects do not apply from the Medieval era on).
- **Strategy texts** name only the technology's own buildings, never "leads to" (THREAD_NOTES_R11 3).

## 3. Units: none

The task allows 0 to 2 and a newsreel / survey unit only if it passes the 8-column rule. A Newsreel Cameraman would be a
recon unit with nothing the live explorer line (and RZ's Eclipse Expedition, which upgrades into the Long-Range Patrol)
does not already do; a Lanternist would be a round-4 troupe with an outcome mission (the AI never uses those); an
Orbital Photographer has no honest combat or recon role in space. None is honest enough to add.

## 4. Sources

Checked 2026-11-28 through one page-fetch helper (Wikipedia / Wikiquote) and direct fetches (pepysdiary.com, the
Wikipedia API); details and corrections in `_work\factcheck_RV.md`. "memory" = the author's knowledge, not re-checked.

| item | sources |
|---|---|
| TECH_HZ_CAMERA_OBSCURA | en.wikipedia "Camera obscura" (Mozi 4th c. BC, Ibn al-Haytham, Cardano 1550, della Porta 1558, Barbaro 1560s, Kepler 1604, Niepce); quote: Constantijn Huygens 1622, translation as printed in that article |
| TECH_HZ_MAGIC_LANTERN | en.wikipedia "Magic lantern" (Huygens c. 1659; Reeve and Pepys 1666), "Phantasmagoria" (Robertson, Fantasmagorie 1797-98, wheeled lanterns); quote: Pepys, Diary 19 Aug 1666, pepysdiary.com (fetched) |
| TECH_HZ_DOCUMENTARY_FILM | en.wikipedia "John Grierson", "Moana (1926 film)" (review New York Sun 8 Feb 1926), "Nanook of the North" (1922, Ungava), "Man with a Movie Camera" (1929), "GPO Film Unit"; NFB 1939 first commissioner |
| TECH_HZ_VIDEOTAPE | en.wikipedia "Quadruplex videotape" (14 Apr 1956, NARTB Chicago, four heads, 2-inch; CBS 30 Nov 1956), "Instant replay" (7 Dec 1963); portable video late 1960s, home cassette 1970s, camcorder 1980s: memory; quote: Wikiquote "Nam June Paik" (manifesto Oct 1965, Reichardt 1971 p. 95) |
| TECH_HZ_OVERVIEW_IMAGERY | en.wikipedia "Timeline of first images of Earth from space" (24 Oct 1946), "Earthrise", "The Blue Marble", "Landsat 1" (23 Jul 1972), "Pale Blue Dot" (14 Feb 1990), "Overview effect" (Frank White, book 1987); TIROS 1960; Landsat free archive 2008: memory (Woodcock et al., Science 2008) - VERIFY; quote: Wikiquote "Fred Hoyle" (1948, via Jazairy 2011) - original source VERIFY |
| TECH_HZ_DIGITAL_IMAGING | en.wikipedia "Russell A. Kirsch" (1957, 176 x 176), "Charge-coupled device" (1969), "Steven Sasson" (1975, 3.6 kg, 23 s), "Digital cinema" (DLP 1999, DCI 2005, early-2010s switch); JPEG 1992, camera phone 2000: memory; epigraph: title of ITU-T T.81 (1992) |
| TECH_HZ_VOLUMETRIC_CAPTURE | en.wikipedia "Light stage" (1999 / SIGGRAPH 2000), "StageCraft" (2019); quote: Wikipedia "Ivan Sutherland" (The Ultimate Display, IFIP 1965) |
| TECH_HZ_STEREOSCOPY (spare) | en.wikipedia "Stereoscope" (Wheatstone 1838, Brewster 1849 / 1851, Holmes 1861, Sutherland 1968); 3D film 1952-54: memory; quote Holmes 1859 "Form is henceforth divorced from matter": memory - VERIFY before the spare is used |
| BUILDING_HZ_VIEW_PAINTERS_STUDIO | en.wikipedia "Camera obscura" (Barbaro), "Canaletto" (owned a camera obscura) |
| BUILDING_HZ_OUTLOOK_TOWER | en.wikipedia "Outlook Tower" via the API (Short 1835 Calton Hill, 1852 townhouse, 1853-1892 Short's Observatory, Museum of Science and Art; Geddes 1892, floors world to Edinburgh, camera at the top) |
| BUILDING_HZ_LANTERN_THEATRE | en.wikipedia "Magic lantern" (limelight, dissolving views, mechanical slides, lecture tours) |
| BUILDING_HZ_ROYAL_POLYTECHNIC_INSTITUTION | en.wikipedia "Royal Polytechnic Institution" (6 Aug 1838, 309 Regent St, Royal 1839, diving bell, Lumiere 21 Feb 1896), "Pepper's ghost" (Dec 1862) |
| BUILDING_HZ_NEWSREEL_THEATRE | en.wikipedia "Newsreel" (Embassy 1929 first US newsreel theatre; Victoria Station News Cinema 1933-1981) |
| BUILDING_HZ_CAPSTONE_SCREEN | en.wikipedia "GPO Film Unit", "Night Mail" (1936; Watt, Wright, Auden, Britten), "Listen to Britain" (1942, Crown Film Unit); Len Lye A Colour Box (1935) |
| BUILDING_HZ_VIDEO_RENTAL_STORE | en.wikipedia "Video rental shop" (1987: US home video revenue passed the box office) |
| BUILDING_HZ_EARTH_OBSERVATION_CENTRE | general (receiving stations, analysis); International Charter Space and Major Disasters 2000: memory - VERIFY |
| BUILDING_HZ_EROS_DATA_CENTER | en.wikipedia "Center for Earth Resources Observation and Science" via the API (opened 7 Aug 1973, north-east of Sioux Falls, site receives satellites over the whole conterminous US); free archive 2008 and the download rise: memory - VERIFY |
| BUILDING_HZ_EARTH_VIEWING_CUPOLA | en.wikipedia "Cupola (ISS module)" (2010, seven windows); the space-city use is extrapolation |
| BUILDING_HZ_DIGITAL_CINEMA | en.wikipedia "Digital cinema" (DLP Cinema 18 Jun 1999, DCI v1.0 Jul 2005, most screens digital in the early 2010s) |
| BUILDING_HZ_VIRTUAL_PRODUCTION_STAGE | en.wikipedia "StageCraft" (LED volume, 2019) |
| BUILDING_HZ_LIGHT_STAGE | en.wikipedia "Light stage" via the API (1999 / SIGGRAPH 2000, movable light, USC ICT, Digital Emily 2008, Obama 2014 with the Smithsonian) |
| BUILDING_HZ_VOLUMETRIC_PLAYHOUSE | extrapolation (light-lag between habitats); no historical claim |
| BUILDING_HZ_STEREOVIEW_STUDIO (spare) | stereo card trade from the 1850s: memory - VERIFY before the spare is used |

## 5. For other batches (ideas, not written here)

- Map resources (WM): Parlour Stereoscope and Home Video as manufactured happiness goods (the scout's idea).
- Stories (EA EB EC): the Phantasmagoria (a city frightened or delighted by a ghost show), the first instant replay, the
  Earthrise photograph shown around the world, the premiere of Night Mail.
- Civics (ID): "Public Service Broadcasting" as a civic (documentary culture, less war weariness).
- Projects (JB): an "Earth Resources Satellite" project (team research / espionage).
- Wonders (PF): Theatre Optique (Paris, 1892) of Emile Reynaud, if the Stage has not taken it.

## 6. Open

- Five technologies PROVISIONAL (above). If the plan drops one, its buildings move to the nearest Screen technology
  (the generator stops with a message if the draft musts change).
- The spare Stereoscopy is prepared (texts + Stereoview Studio) and written only when the plan places it for RV; its
  quote and the stereo-card sentence are VERIFY. Synthetic Media is not prepared.
- VERIFY items for the reviewer: Hoyle's 1948 original source; the 2008 free Landsat archive and the download rise
  (EROS and Overview Imagery texts); the 2000 disaster charter (Earth Observation Centre).

## 7. Review sources (2026-11-28)

Helper report `content/r11/research/factfetch/fetch_028_a4c4a5e89b.md` (and `fetch_055`); pages fetched by the reviewer:
pepysdiary.com 19 August 1666, en.wikipedia raw: Earthrise (Apollo 8 transcript), Center for Earth Resources Observation
and Science (opened 7 August 1973 as the "Eros Data Center"), International Charter Space and Major Disasters (in
operation 1 November 2000), Landsat program (no free-archive date found), JPEG (T.81 title), Nicephore Niepce
(mid-1820s). Details in `_work/review_RV.md`.
