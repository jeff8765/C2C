ACCEPTED (after fixes, 2026-11-15 00:55)

Re-check 00:55: costs follow the plan as it now stands (cost_col 39 / 70 / 95 - the plan changed Gaianism from 98 to
95 after my review; the generator reads the plan, which is right): 270 / 870 / 2625, NWs 540 / 1740, Hospital 770.
`AS2D_BUILD_NORDIC_MOVIE` (exists); Cao'an "Long held to be the only Manichaean temple to survive"; Bema "is thought
to have stood empty"; Mani quote "(quoted by al-Biruni)". `verify_fb.py` 0 / 0; `hz_validate.py` the same 63
tool-unknown errors; `names_r8.py` 0 clashes.

First verdict: ACCEPTED WITH FIXES (2026-11-15 00:25; engine clean; costs to regenerate, two text corrections, one sound ID)

# Review of batch FB - Manichaeism, Spiritism, Gaianism (reviewer `r8-rev-society`)

Read: `staging\FB\` (religion, building, unit, art-define and Prophet-merge XML, game text, `gen_fb.py`, `verify_fb.py`,
`notes_FB.md`, `techs_FB.tsv`, `hints_FB.json`), facts `ENGINE_FACTS_R8_FAITH.md`, DLL source, the live Shinto /
Cao Dai / Baha'i sets.

Runs (00:05): `verify_fb.py` -> `14 errors` - all "iCost X, expected Y": the plan now holds the founding techs
(Manichaeism cost_col 39, Spiritism 70, Gaianism 98; written 23:43), the batch was generated with the estimates 37 /
65 / 88 (finding 1). `hz_validate.py` -> `ERRORS: 63` = 60 x `RELIGION_HZ_*` unknown (no ReligionInfo kind in the
tool) + 3 x "no iCost" on the Prophet-built shrines, as live - explained. `validate_r8.py` crashed with a RecursionError in the tool
itself. `names_r8.py --batch FB` -> 0 clashes. Text: parses, ASCII only, no `%`, no stray `&`.

## Findings

1. FIX (costs) - re-run `gen_fb.py` and `verify_fb.py` against the plan's cost columns (temples etc. 252 -> 270,
   710 -> 870, 1925 -> 2985; the National Wonders and the Hospital follow).
2. NOTE - engine: correct, as FA (root and path = loader 801, TGA 32-34 contiguous after FA's 29-31, tag set = live,
   tiers TEMPLE / MONASTERY / CATHEDRAL + shrine + two own buildings, Shinto-style `PrereqOrBuildings` city council /
   metropolitan administration on the cathedrals, missionaries correct, Prophet merge = 3 religions + 3 shrines +
   `FormationType`). `PrereqBonuses` on the scriptorium / study society is an OR list (CvCity.cpp 2835-2845) as the
   notes say.
3. FIX (sound ID) - `RELIGION_HZ_SPIRITISM` `MovieSound AS2D_BUILD_NORDDIC_MOVIE` does not exist in
   `Audio2DScripts.xml` (only `AS2D_BUILD_NORDIC_MOVIE` does). It is copied from a misspelling in the live core file
   (CIV4ReligionInfo.xml 893, 1343), so it fails silently there too - but write the real ID (`AS2D_BUILD_NORDIC_MOVIE`)
   or the Baha'i entry's empty `<MovieSound/>`.
4. FIX (fact) - `TXT_KEY_BUILDING_HZ_CAOAN_TEMPLE_PEDIA`: "today it is the last Manichaean temple in the world" is
   out of date: Wikipedia "Cao'an" now says the old "only surviving" claim no longer holds, as the Xuanzhen Temple
   (Cangnan) also survived. Write "long held to be the only Manichaean temple to survive". Location (Huabiao Hill,
   about 50 km south of Quanzhou), 1339 rebuilding and statue, the 1445 stone and the 2021 World Heritage listing are
   right.
5. FIX (hedge) - `TXT_KEY_BUILDING_HZ_BEMA_HALL_PEDIA`: "the throne stood empty, for Mani was believed to be present in
   spirit" is, by the notes' own account, from a secondary summary (some scholars think a portrait of Mani stood on
   it). Write "the throne is thought to have stood empty ...". The rest (commemoration of Mani's death, Coptic Bema
   psalms, the Berlin Bema-scene leaf) is right.
6. NOTE - Spiritism, a living faith, checked fact by fact and told from its own sources, with no judgement on
   mediumship. Correct: Rivail 1804-1869, Pestalozzi, The Spirits' Book 18 April 1857, the five books to 1868,
   Kardec's definition, "without charity no salvation", Parisian Society April 1858 with the prefect's authorisation,
   Revue spirite from January 1858, FEB founded in Rio on 2 January 1884, ISC Madrid 28 November 1992, the 2010 census
   (3.8 million), Chico Xavier 1910-2002 and Nosso Lar 1944, Bezerra de Menezes, the 2012 study of six Spiritist
   psychiatric hospitals (Lucchetti et al., Culture, Medicine and Psychiatry 36), the Pere-Lachaise dolmen and both
   inscriptions. "About ten thousand" FEB institutions follows Wikipedia; other Spiritist sources give up to 14,000, so
   the figure is fine as an approximation. Optional: the 2022 census (published June 2025) is newer than 2010 -
   the text is true as written.
7. NOTE - quotes: Mani via al-Biruni (Sachau 1879, p. 190) - real; the attribution would be more exact as "Mani,
   Shabuhragan (quoted by al-Biruni)". Kardec's tomb inscription and Lovelock's Gaia (1979) sentence are right.
8. NOTE - Gaianism is told soberly: real people and dates (Lovelock 1919-2022, the 1972 / 1974 papers, Golding's naming,
   Council of All Beings 1985, Bron Taylor, Schumacher College 1991 / MSc 1998, Earthrise 24 December 1968, Blue
   Marble 7 December 1972, Carlisle 1993, Ramsey Creek 1998, GEN 1991 / 1995 / 2001), and the two invented
   institutions are marked as what a Gaian body "can be expected" to build - acceptable.
9. NOTE - play: inside the live range (Cao Dai / Baha'i / Jain sets); the National Wonders (Arzhang, Publishing House)
   are modest. Old save: as FA finding 2 - the founding techs are new leaves, so the first researcher founds.
10. NOTE (for the coordinator / architect, not FB's) - the plan gives `TECH_HZ_SPIRITISM` the OR prerequisite
    `TECH_HZ_PSYCHOANALYSIS` (x 81). Kardec's Spiritism is 1857; psychoanalysis is 1895-1900, so the order is
    backwards. FB's own proposal (Pedagogy + Journalism) is right.

## What the author must do

Findings 1 (regenerate), 3, 4, 5 in `gen_fb.py`; update `notes_FB.md` (Cao'an source); re-run `verify_fb.py` to 0.
