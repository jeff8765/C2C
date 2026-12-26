# Review of batch KE (round 12 "Worldwright": 30 true stories as events) - r12-rev-h, 2026-12-01

Reviewer independent of the author; every figure below re-read from a page I fetched myself (Wikipedia extracts through the
API; King's Hammurabi translation at avalon.law.yale.edu as saved by KB).

| check | before | after |
|---|---|---|
| `python staging\KE\_work\gen_ke.py` (self-check) | OK (30 / 60 / 120; per era 4/4/4/5/5/6/2) | OK (unchanged shape) |
| `python tools\validate_r12.py staging\KE` | ERRORS 30 (hook `hzWorldwrightStoryTurn` not yet known to the tool) | ERRORS 0, WARNINGS 0 (the tools now read KP's core patch: "R12-PY 30 Python hooks ... known") |

## BLOCKER: none

## FIX (2, applied through `_work\gen_ke.py`)

- **F1. Kariba (n27, `EVENT_TRIGGER_HZ_KE_E06_OPERATION_NOAH_1`): "a scholar who has followed them since the 1950s calls
  most of them refugees of development still".** The unnamed scholar is Thayer Scudder (Wikipedia "Kariba Dam" quotes him);
  Wikipedia "Thayer Scudder" now gives his death on 22 October 2026, so the present tense is wrong. Now: "an anthropologist
  who followed them from the late 1950s wrote that most were still refugees of development" (still one attributed view
  after "Views differ ...", no quotation marks). The source note in the generator says the same.
- **F2. Pan Jixun (n14, `..._E04_CONFINE_THE_CURRENT_1`): "the lake there spread until it drowned the town of Sizhou".**
  Wikipedia "Pan Jixun": in his time "the prefectural seat of Sizhou was flooded"; its entire submersion came "under the
  Qing". Now "flooded".

## Every death toll and displacement figure (all verified)

| story | text | source (my fetch) | verdict |
|---|---|---|---|
| n8 Marib | up to fifty thousand people left; repairs 450, 543; last 557; 570 or 575 | "Marib Dam": "migration of up to 50,000 people"; repairs 450 and 543; "last recorded repairs ... 557"; "In 570 or 575" | OK |
| n12 St. Elizabeth's flood | between two and ten thousand died | "St. Elizabeth's flood (1421)": "between 2,000 and 10,000 casualties" | OK |
| n21 South Fork | 2,208 died; 57 minutes | "Johnstown Flood": "the flood killed 2,208 people" (2,209 the original count, one man later found alive) | OK |
| n24 Levees only | 145 places, 70,000 km2, more than 600,000 driven from homes, about 500 died; camps mostly Black; Greenville | "Great Mississippi Flood of 1927": at least 145 places, 27,000 sq mi (70,000 km2), "more than 700,000 people homeless" / "over 630,000 directly affected", "About 500 people died", 69 percent of the 325,146 in camps African American, 13,000 near Greenville stranded | OK |
| n25 St. Francis | at least 431 | "St. Francis Dam": "at least 431"; 11:57:30 p.m. | OK |
| n26 1953 | 1,836 drowned; 3 million behind the dike; De Twee Gebroeders; mayor of Nieuwerkerk | "North Sea flood of 1953": 1,836 deaths; Schielands Hoge Zeedijk protected three million people; the mayor of Nieuwerkerk commandeered de Twee Gebroeders | OK |
| n27 Kariba | about 57,000 Tonga moved; more than 6,000 animals 1958-1964; Fothergill | "Kariba Dam": "about 57,000 Tonga people"; "Operation Noah (Kariba)": 1958 to 1964, over 6,000 animals, Rupert Fothergill | OK |
| n28 Vajont | about two thousand died; 262 m; 1959; slide of 800,000 m3 in November 1960; 9 October 1963 | "Vajont Dam": "an estimated 1,900 to 2,500 deaths"; 262 m; completed October 1959; 4 November 1960, about 800,000 m3 | OK |
| n30 Room for the River | more than 200,000 evacuated in 1993/1995; 2006-2015; forty projects; 2.2 billion euros | "Room for the River (Netherlands)": "over 200,000 people" evacuated; 2006 to 2015; "forty projects ... budget of 2.2 billion" | OK |
| n29 Aral Sea | fourth largest lake; a tenth by 2007; Kokaral dike 2005 | "Aral Sea": all three | OK |
| n7 Fucine | some thirty thousand men (workers, not a toll) | the author's Suetonius source; not re-fetched | not re-verified |

## Other stories sampled (14 of 30 in total with the table)

n2 Hammurabi (Laws 53 and 54 as King prints them - avalon text read), n6 Zhengguo (Sima Qian via Wikipedia "Zhengguo
Canal": Han's ploy, found out half way, "it will surely be a benefit to Qin"), n9 Charlemagne (Wikipedia "Fossa Carolina":
793, about 2 km between the Swabian Rezat and the Altmuehl), n11 Stecknitz (Wikipedia: 1391-1398, 22 July 1398, first
European summit-level canal), n14 Pan Jixun (reinstated 1578; "clearing silt with current confined by building dykes";
Sizhou flooded - F2), n15 Fen Tigers (Wikipedia "Old Bedford River": 95,000 acres; objectors destroyed dykes as they were
built; unrest continued into Vermuyden's campaign). Not re-verified by me: n23's 16.4 million acre-feet / 1905-1922 / tree
rings 13-14 million (Wikipedia's compact page does not carry them; the author cites the Wyoming copy of the compact and
another page) - plausible and widely published, left as the author's.

## Traps list (PRIMER 4.12 and memory `c2c-event-authoring-gotchas`) - all clear

- Scope: every EventInfo `bPickCity 1`, effects on the picked city only (`iGold` + `iRandomGold` + `bGameSpeedScale`,
  `iCulture`, `FreeSpecialistCounts` 1 - the same tag round 11's EA / EB / EC / ZD use, 10-18 times each).
- Nothing that stomps or replays: 0 hits for `iFood`, `Properties`, `iTechPercent`, `BuildingExtra*`, `iMaxPillage`,
  `AdditionalEvents`, `<Tech>`, population change, negative gold.
- Triggers: not recurring (permanent effects allowed), `iWeight -1`, `iPercentGamesActive 100`, one AND technology at
  column 27 or later, `ObsoleteTechs` = the gateway two eras on (Medieval ... Transhuman lifestyles), `PythonCanDo
  hzWorldwrightStoryTurn` (decision 13), `EventArt` paths `Art/Event_Images/Horizons/hz_ke_<name>.dds` matching
  `art_KE.tsv`, `%s1_civ_adjective` only in the world-news lines (popups use `%s2_city` only).
- Answerable: each story has one choice without culture and without cost, so a city near the culture ceiling still has a
  choice and the popup cannot re-fire.
- Never true? none found. As in round 11, a story is skipped for good if the player reaches its obsolete gateway before its
  technology (possible where the two are not on one path) - accepted pattern.

## NOTE (5)

- **N1. The "coast" gate of n12, n20, n26 does not do what the notes say.** The triggers carry `iNumPlotsRequired 1` +
  `TerrainsRequired TERRAIN_COAST` and no `bOwnPlot`. `CvPlot::canTrigger` (c2cbuild14 `CvPlot.cpp`, the owner test runs
  only with `isOwnPlot`) accepts any temperate coast plot on the whole map, and `CvPlayer::initTriggeredData` (`CvPlayer.cpp`
  about 21059-21236) picks the city first (`bPickCity` -> `pickTriggerCity`) and the plot independently. So the story can
  open in an inland city, and the gate is always met. Same pattern as round 11's installed EB stories, so not a KE fault.
  Cheap improvement for a later pass (round-wide, e.g. in the tools): `bOwnPlot 1` and all three coast terrains
  (`TERRAIN_COAST`, `_TROPICAL`, `_POLAR`); tying the plot to the picked city is not possible in XML.
- **N2. Same-technology overlaps with KT** (a tech pedia read at the moment the story opens): Steam Dredging told both n18
  (Haarlemmermeer) and n20 (Back Bay, down to "every forty-five minutes, day and night"); Flash Locks told n11 (Stecknitz);
  Diversion Weirs told n6 (the spy). Fixed on the KT side (review_KT F6). Left as brief mentions: KT Earthen Dams names
  Sadd el-Kafara and Marib in a sentence each; KT Building with Nature retells n30's floods (n30 fires at Rewilding, another
  moment); KT Soil Mechanics' Goethe quotation is n9's anecdote of sliding banks.
- **N3. Within KB** (decision 13): the three overlaps are fixed on the KB side (review_KB B1); KB Canal Inspectorate no longer
  quotes Law 53 (review_KB F1).
- **N4. Live mentions, not retellings:** the live Polder improvement pedia has one sentence on the Haarlemmermeer (n18); the
  live Palermo Stone wonder lists "the height of the Nile flood" among the annals' entries (n3). Acceptable.
- **N5. Tone of the nine disaster stories** (Marib, 1421, Johnstown, 1927, St. Francis, 1953, Kariba, Vajont, Aral): the
  cause is named, the toll given once from the record, no moralising beyond the attributed view in n27, and no choice is a
  joke. The terse "Grow the cotton." (n29) and "Raise the levees once more, and save the rest." (n24) are blunt but are the
  real historical options - kept.

## Changed file

`staging\KE\_work\gen_ke.py` (n27 text + its source note, n14 text) -> regenerated `Horizons_KE_CIV4GameText.xml` and the
batch's tables. Event and trigger XML unchanged.
