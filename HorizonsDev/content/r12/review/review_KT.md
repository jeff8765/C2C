# Review of batch KT (round 12 "Worldwright": 22 technologies - texts, quotations, the weave) - r12-rev-h, 2026-12-01

| check | before | after |
|---|---|---|
| `python staging\KT\_work\gen_kt.py` | OK (88 keys, 0 clashes) | OK |
| `python tools\validate_r12.py staging\KT` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0 |
| `content\r12\weave\techweave.py check -q` | violations 0 | violations 0 (re-run after my edits) |
| `content\r12\weave\techweave.py verify` | 55 checks, 0 FAILED | 55 checks, 0 FAILED (re-run after my edits) |

## Quotations: 17 of 22 checked word for word against texts I fetched - all exact (no BLOCKER)

Checked with a normalising matcher (case, spacing, long s): Herodotus II.99 (Macaulay, Gutenberg 2707), Sima Qian (Dawson,
as Wikipedia "Zhengguo Canal" prints it), Dante Inferno XV.4-6 (Longfellow, Gutenberg 1004), Leonardo Richter no. 1001 and
no. 2 (Gutenberg 5000), Twain ch. 28 (Gutenberg 245), Carlyle "Signs of the Times" (victorianweb, "smooth highways"),
Goethe to Eckermann 21 February 1827 and 1824 on Charlemagne's canal (Oxenford, archive.org conversationsofg01goetuoft),
Churchill The River War ch. 1 (Gutenberg 4943), Powell 1893 (as Wikipedia "John Wesley Powell" prints it: secondary, the
author says so), Bacon NO I.129 (Devey, Gutenberg 45988), Huygens (Gutenberg 71191), Arrhenius Worlds in the Making
(archive.org), Tyndall Heat ... Mode of Motion (archive.org, "Aqueous vapour is a blanket, more necessary ..."), Darwin
worms (Gutenberg 2355), Galileo Sidereus Nuncius (Carlos, Gutenberg 46036). Elisions ("...") cut only whole clauses.
Not re-fetched by me (wording as commonly printed, sources in `techs_KT.tsv`): Marvell, Roosevelt's TVA message, Herschel
1784, Outer Space Treaty Art. IX, Frost "Fire and Ice" (1920, public domain in the US since 2016).

## FIX (6, applied through `_work\gen_kt.py`)

- **F1. Albedo Modification strategy named the wrong project.** "brings the world project The Coming Martian Spring" - but
  decisions 15 and 17 put The Coming Martian Spring on Solar Geoengineering (`staging\KS`: `PROJECT_HZ_COMING_MARTIAN_SPRING`
  TechPrereq `TECH_HZ_SOLAR_GEOENGINEERING`) and gave Albedo Modification `PROJECT_HZ_DARK_POLAR_CAPS`. Now "brings the world
  project Darkening the Polar Caps".
- **F2. Super-Greenhouse Gases strategy** omitted the re-homed live wonder (`content\r12\rehome_r12.tsv`:
  `BUILDING_HZ_SUPER_GREENHOUSE_WORKS` -> this tech). Now "bring The Super-Greenhouse Works and speed the first terraforming
  stage of Mars".
- **F3. Solid-State Greenhouse: "Robin Wordsworth, Laura Kerber and Charles Cockell, of Harvard and NASA's Jet Propulsion
  Laboratory"** - Cockell is at Edinburgh, and affiliations of living authors go beyond decision 15 (author and year as a
  citation only). Affiliations removed.
- **F4. Artificial Lunar Atmosphere: "The lunar vacuum, he wrote, is a fragile state that should be treated with care ..."**
  - a paraphrased quotation of a living author (Vondrak 1974), against decision 15. Sentence removed (the citation and the
  paper's conclusion stay); 148 words.
- **F5. Atmospheric Freeze-Out: "an atmosphere of carbon dioxide and sulphur dioxide almost a hundred times as dense as
  Earth's"** - Wikipedia "Atmosphere of Venus": mass about 93 times, surface pressure about 92 times, surface density 65
  kg/m3 (about 50 times); sulphur dioxide is a trace gas. Now "an atmosphere of carbon dioxide with about ninety times the
  mass of Earth's air". And "the simplest of all the plans for Venus, and one of the slowest" contradicted Birch's own title
  (Terraforming Venus Quickly, JBIS 1991): now "one of the simplest plans for Venus".
- **F6. Tech pedias retold the KE stories that open at the same technology:** Diversion Weirs told the Zheng Guo spy episode
  (KE n6) - now one clause on Qin's canal and its effect; Steam Dredging told the Haarlemmermeer (KE n18) and the Back Bay
  (KE n20, both at Steam Dredging, the latter down to "every forty-five minutes, day and night") - replaced by the Roman
  dredging boats of Marseille, Leonardo's drag dredger, steam bucket dredgers and the Suez Canal (Wikipedia "Dredging"),
  Oliver Evans kept; Flash Locks told the Stecknitz Canal (KE n11) - replaced by the step to the pound lock (Wikipedia "Lock
  (water navigation)": the pound lock as "the natural extension of the flash lock, or staunch"). Word counts 162 / 173 / 146.

## Other text checks (NOTE)

- **N1. No text claims a technology "grew out of" its layout arrow.** The new Flash Locks ending ("The next step was ... the
  pound lock") is history: Canal Locks is a true successor, joined by the amendment AND icon.
- **N2. Sol technologies cite real proposals with author and year:** Sagan 1961, Mariner 2 / 9; Burns and Harwit 1973 and
  Sagan 1973 (Icarus); Lovelock and Allaby 1984, McKay, Toon and Kasting 1991; Wordsworth, Kerber and Cockell 2019; Haynes
  (ecopoiesis), Graham 2004; Vondrak 1974; Birch 1991; the Outer Space Treaty 1967 and COSPAR. After F3 / F4 the living
  authors appear as citations only. No FTL, no fiction.
- **N3. Facts spot-checked:** Terzaghi's Erdbaumechanik 1924 (Wikipedia, matches), the Beemster as "the first polder in the
  Netherlands reclaimed from a lake" (Wikipedia "Beemster", matches), Stecknitz 1391-1398 (matches), Suez saving about 8,900
  km Arabian Sea - London, Kiel 1887-1895, Delta Barrage, Aswan Low Dam 1899-1902, Sukkur 1932, Viking dry-heat 111 C / 40 h.
- **N4. Names against live technologies:** near words only - Flash Locks vs the live Locks and Canal Locks, Planetary
  Quarantine vs the live Quarantine (batch CU) and the civic Planetary Protection, Windmill Drainage vs Mine Drainage. Each is
  a distinct real term; no change.
- **N5. Tool wording (for r12-tools, not KT):** `techweave.py verify` prints "live game file (read only): CIV4TechInfos.xml:
  patched but stale ... BUT 16 of the technologies the patched core file requires are defined by NO module tech file ... the
  game would CRASH at start". That is about the round-12 patch that is NOT applied: the live
  `Assets\XML\Technologies\CIV4TechInfos.xml` holds none of the round-12 Types (grep: 0 hits for TECH_HZ_EARTHEN_DAMS,
  DIVERSION_WEIRS, SOIL_MECHANICS) and is round 11's patched file. The line reads like an alarm; reword it ("if round 12 were
  applied without its module ...").
- **N6. Same-technology previews of KB wonders** (Windmill Drainage ~ Beemster, River Regulation ~ Upper Rhine, River Basin
  Planning ~ Grand Coulee + TVA, Building with Nature ~ Sand Motor, Desert Reclamation ~ All-American): see review_KB D2.

## The 25 installed technologies that now require a new one (read once; WEAVE_R12.md 2)

| installed tech | new requirement | verdict |
|---|---|---|
| Canal Systems | Earthen Dams | fine |
| Machinery | Diversion Weirs | odd but layout |
| Commercial Whaling | Dikes and Sluices | odd but layout |
| Corporation | Windmill Drainage | fine (the Beemster was a joint-stock venture) |
| Hydroelectricity | River Regulation | fine |
| Refining | Steam Dredging | odd but layout |
| Artillery | Ship Canals | odd but layout (decision 15 accepts it) |
| Foreign Policy | Ship Canals | fine |
| Advanced Aviation | Soil Mechanics | odd but layout (airfields on fill: defensible) |
| Conglomerates | River Basin Planning | odd but layout |
| Recycling | Desert Reclamation | odd but layout |
| Exoplanet Discovery | Planetary Quarantine | odd but layout |
| Industrial Ecology | Building with Nature | fine |
| Thermal Negation | Super-Greenhouse Gases | odd but layout |
| Extraterrestrial Agriculture | Soil Genesis | fine |
| Lunar Terraforming | Artificial Lunar Atmosphere | fine |
| Gravity Control | Atmospheric Freeze-Out | odd but layout |
| Frontier Settlement (pack) | Dikes and Sluices | fine |
| Canal Locks (pack) | Flash Locks | fine |
| Enclosed Docks (pack) | River Hydraulics | fine |
| Nitrogen Fixation (pack) | Perennial Irrigation | odd but layout |
| Green Revolution (pack) | River Basin Planning | fine |
| Earthquake Engineering (pack) | Soil Mechanics | fine |
| Space Law (pack) | Planetary Quarantine | fine |
| Solar Geoengineering (pack) | Albedo Modification | fine |

None is "wrong": no action.

## Changed files

`staging\KT\_work\gen_kt.py` (TECHS: pedias of Diversion Weirs, Flash Locks, Steam Dredging, Solid-State Greenhouse,
Artificial Lunar Atmosphere, Atmospheric Freeze-Out; strategies of Albedo Modification and Super-Greenhouse Gases) ->
regenerated `XML\GameText\Modules\Horizons\Horizons_KT_CIV4GameText.xml`, `_work\techs_KT.tsv`, `_work\art_KT.tsv` (+ root
copies). The weave's own files were not edited; check and verify re-run clean.
