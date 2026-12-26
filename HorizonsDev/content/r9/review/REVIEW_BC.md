# Review of batch BC "Agora" (round 9) - 2026-11-15

**Verdict: ACCEPTED WITH CHANGES** - culture percent halved (decision 13), two subjects replaced (a live repeat and a
religious-monument anchor), the Lawyer slots named as the game names them, nine texts corrected after fact checks.

Final runs (after the changes): `gen_bc.py` -> 34 buildings (29 REG, 5 NW), 102 texts, 39 art rows;
`verify_bc.py` -> `BC CHECK: 0 problems`, flat culture 975, culture percent 10, great-people buildings 10 (6 ordinary);
`validate_r9.py staging\BC` -> `ERRORS: 0  WARNINGS: 2` (both R9-E13, judged below); `names_r9.py --batch BC` ->
`0 clash(es)`.

## Changes (all through `_work\gen_bc.py`)

Numbers:
* Culture percent (decision 13), batch sum 21 -> 10: Strand Library 3 -> modifier removed and +10 flat culture
  (20 -> 30); Commons Broadcasting Trust 4 -> 2; Archive of the Hulls 4 -> 2; The Great Lexicon 5 -> 3; Keepers of the
  Calendar 5 -> 3. Summaries changed with them (Strategy lines name no percentages).
* Nothing else changed in numbers.

Subjects:
* Plague Column (`BUILDING_HZ_PLAGUE_COLUMN`) -> **Epidemic Memorial** (`BUILDING_HZ_EPIDEMIC_MEMORIAL`), same
  technology, class, cost and effect. Reason: a plague column is a Baroque votive monument (Vienna's is a Holy Trinity
  column) - a religious form the guide keeps out of BC. New anchors: the AIDS Memorial Quilt (1987) and the National
  Covid Memorial Wall (2021). Icon request rewritten.
* Hall of Ancestral Faces (`BUILDING_HZ_HALL_OF_ANCESTRAL_FACES`) -> **Hall of Lost Works**
  (`BUILDING_HZ_HALL_OF_LOST_WORKS`), same technology, class, cost, effect. Reason: Ancestral Reconstruction already has
  four live buildings on the same theme; the live Reconstruction Laboratory tells the same Gerasimov story and the live
  Lineage Archive the same "families meet their ancestors". New subject: reconstruction of lost art (the Amber Room,
  1941 / 1979-2003). Icon request rewritten.

Texts:
* "Statesman slot(s)" -> "Lawyer slot(s)" in four summaries and four Strategy lines (Genome Rights Court, Guardians'
  Chamber, Legislative Drafting Office, High Court of the Habitats). `SPECIALIST_LAWYER` displays as "Lawyer"
  (`TXT_KEY_LAWYER_SPECIALIST`); it does give Great Statesman points (`UNIT_GREAT_STATESMAN`), so the slot is right,
  only its name was wrong.
* Commons Broadcasting Trust: "first Royal Charter took effect ... Reith described its purpose as inform, educate and
  entertain" -> the BBC came into being under a Royal Charter on 1 January 1927 with Reith as first director-general,
  and the BBC sums up its purpose in three words credited to him (no contemporary evidence that Reith said them).
* The Great Lexicon: Philological Society resolved "in 1857" -> "in January 1858".
* Connectome Gallery: "every neuron of a small worm by 1986, every neuron of an adult fly's brain by 2024" -> the
  worm's wiring traced from micrographs and published in 1986; by 2024 a whole adult fruit-fly brain, about 140,000
  neurons.
* Genome Rights Court: "On 11 November 1997 ... forbids discrimination" -> "In 1997 ... calls the genome, in a
  symbolic sense, the heritage of humanity and holds that everyone has a right to respect ... regardless of their
  genetic characteristics" (the declaration's own wording).
* Robot Repertory Theatre: "opened at the National Theatre" -> "given its first professional performance" (an amateur
  company played it on 2 January 1921 in Hradec Kralove).
* Guardians' Chamber: guardians "named by the Crown / by the iwi" -> "one from the Crown and one from the river's iwi".
* Strand Library: "wrote a whole book ... and read it back" -> "wrote the draft of a whole book".
* Colour Organ Hall: Castel's harpsichord "a colour for every note" -> keys that show coloured light.
* Immersion Playhouse: Sensorama "wind, vibration and smells" -> "a moving seat, wind and smells".
* Library of Ideal Commonwealths: "In 1885 ... published" -> "In the nineteenth century ... edited" (year not found
  at a source).
* Translation Commons: "a computer in New York" -> place dropped; "solved within a few years; it took more than six
  decades" -> its makers expected it solved "within three to five years; it proved far harder".

## Repeats judged (kept)

Genome Rights Court vs live Habitat Magistracy (same technology): a general colonial court against a body for
genetic rights - kept, angle different. Hologram Atelier vs live Holographic Amphitheatre: workshop against stage -
kept. Colour Organ Hall vs live Sensorium Gallery: concert hall against gallery - kept. Immersion Playhouse vs live
Crew Simulation Decks / Cislunar Simulated World: drama with actors against leisure simulation - kept. Strand Library
vs live Orbital Genome Vault: literature archive against biosphere backup - kept. Petition Commons vs live Colony
Ombudsman Office: collective petitions to the council against complaints to an officer - kept (closest call).
Archive of the Hulls vs live Orbital Memory Vault (its prerequisite): state records against cultural memory - kept.
Gerousia vs live Elder Crew Habitat and BH's Elders' Hall: a chamber of government against a residence / a social
hall - kept. Blue Marble Gallery: kept; BZ's Whole-Earth Watch no longer tells the Blue Marble photograph.

## Partner bonuses (decision 12, R9-E13 warnings)

Both partners are live, ordinary, player-built buildings that orbital cities build: `BUILDING_FB6_LIGHT_LAG_BROADCAST_RELAY`
(FutureBuildings6, Media Hivemind, all space categories, no auto-build, no instance limit) and
`BUILDING_HZ_FEDERAL_DELEGATION` (Horizons_CD, Interplanetary Federalism, all space categories, no auto-build). Both
bonuses are +5 culture per copy: allowed. Note: both partners can also stand in planetary space cities, which the
bonus reaches too.

## Fact checks (claim - source - verdict)

National Wonders:
* BBC under Royal Charter from 1 January 1927, Reith first DG; "inform, educate, entertain" - en.wikipedia "BBC",
  "John Reith, 1st Baron Reith" - date and DG right; the three words not contemporary -> text says "credited to him".
* Archives nationales 1790 - en.wikipedia "Archives nationales (France)" - right.
* Public Record Office Act 1838 - en.wikipedia "Public Record Office" (royal assent 14 August 1838) - right.
* OED: Philological Society 1857; finished 1928 - en.wikipedia "Oxford English Dictionary" - resolution was 7 January
  1858 (committee 1857) -> corrected; last fascicle 19 April 1928 - right.
* High Court of Australia first sat 1903, federation 1901 - en.wikipedia "High Court of Australia" (6 October 1903,
  1 January 1901) - right. Judiciary Act 1789 / Marbury v. Madison 1803 - not separately fetched (standard).
* Julian calendar 45 BC; 4 October 1582 followed by 15 October - en.wikipedia "Gregorian calendar" - right.

Ordinary buildings:
* Sambadrome 1984, Niemeyer - en.wikipedia "Sambodromo da Marques de Sapucai" - right.
* Connectome: worm 1986, fly 2024 - en.wikipedia "Connectome" - worm reconstruction published 1986 (complete as a
  data set 1992), fly brain 139,255 neurons 2023-2024 -> reworded.
* UNESCO declaration 1997, heritage of humanity; GINA 2008 - en.wikipedia (declaration; GINA signed 21 May 2008) -
  day and "forbids" not supported -> reworded to the articles' wording.
* R.U.R. 25 January 1921 National Theatre - en.wikipedia "R.U.R." - professional premiere; amateur 2 January ->
  reworded; "robot" introduced by the play - right.
* Te Awa Tupua Act 2017, two guardians - en.wikipedia "Whanganui River" - right; appointment wording softened.
* DNA storage 2012 / 2013 - en.wikipedia "DNA digital data storage", Nature news and press coverage of Goldman et al.
  2013 (154 sonnets, photograph, King speech clip 26-30 s) - right; "read it back" for 2012 not shown -> dropped.
* Carnegie libraries 2,509, 1883-1929, free to all - en.wikipedia "Carnegie library" - right.
* Irish Citizens' Assembly 99 members 2016-2018, referendum 2018 - en.wikipedia "Citizens' Assembly (Ireland)" -
  right.
* Castel 1725 Jesuit; Prometheus 1910, with light New York 1915 - en.wikipedia "Louis Bertrand Castel",
  "Prometheus: The Poem of Fire" (21 March 1915) - right; the "colour per note" detail reworded.
* Barker panorama patent 1787, Leicester Square 1793; Sensorama patent 1962 - en.wikipedia - right; "vibration" not
  supported -> "moving seat".
* Morley's Ideal Commonwealths (More, Bacon, Campanella) - Project Gutenberg 18638 - contents right; year 1885 not
  found -> dropped.
* Georgetown-IBM 7 January 1954, more than sixty sentences, "three or five years" - en.wikipedia - right; "New York"
  not supported -> dropped.
* Gerousia: 28 over sixty plus two kings, life members by acclamation, probouleusis, capital trials - en.wikipedia
  "Gerousia" - right.
* Blue Marble 7 December 1972; Pale Blue Dot 14 February 1990, about 6 billion km - en.wikipedia "Pale Blue Dot" -
  right.
* New subjects: AIDS Memorial Quilt on the National Mall 11 October 1987, 1,920 panels - en.wikipedia "NAMES Project
  AIDS Memorial Quilt" - right. National Covid Memorial Wall, hearts painted from 29 March 2021 by volunteers with
  bereaved families, South Bank opposite the Palace of Westminster, one heart per UK death with COVID-19 -
  en.wikipedia "National Covid Memorial Wall" - right. Amber Room taken October 1941 to Konigsberg, lost; Soviet
  decision 1979 to rebuild, 24 years, opened 2003 - en.wikipedia "Amber Room" - right.

Not checked (author's sources in `notes_BC.md`, plausible, no reader-visible doubt): Cajal's Nobel, Gabor 1947/1971,
Museum of Holography 1976, Cromwell 1538, Dolly 1996, Gabo / Calder / Duchamp, Dienel, Stone 1972, Bill of Rights /
First Amendment / UK e-petitions, Federal Writers' Project, Office of the Parliamentary Counsel 1869, Catala 2021,
Nuremberg interpretation, census 1790 / Hollerith 1890, Porto Alegre 1989, Physiologus / Kalevala 1835, UDHR 1948 /
Huxley 1957, kleroterion / Venice 1268, Orbis Pictus 1658, Polykleitos / Vitruvian Man.

## For the coordinator

1. Stability: 13 BC buildings carry `iRevIdxLocal`, -115 in all in a city that holds every one (live: Magistracy -5,
   Ombudsman -15). Inside no cap of the guide; left as the batch's stated output. Decide if a cap is wanted.
2. Maintenance: five BC buildings give -5 / -5 / -5 / -5 / -10 percent (-30 in one city), BZ's Wild Worlds Trust -10.
   Each is inside its class cap; the sum is not capped by the guide.
3. `notes_BC.md` (the author's) still says "Statesman" for the Lawyer slots and lists the two old subjects; this file
   supersedes it (a pointer line was added at its end).

## To be seen in the game

The Epidemic Memorial and Hall of Lost Works icons (new art requests); the Lawyer slots show as "Lawyer"; the two
partner bonuses appear on every Light-Lag Broadcast Relay / Federal Delegation the player owns (including planetary
ones).

## Follow-up: decision 18 caps (2026-11-15 late)

Applied through `_work\gen_bc.py`. Stability (`iRevIdxLocal`) now on five buildings, batch sum -30: High Court of the
Habitats -20 -> -10 (NW); Citizens' Jury Hall, Petition Commons, Participatory Budget Council, Chamber of Lots -10 -> -5.
Maintenance now -15 on three buildings (-5 each): Legislative Drafting Office, Habitat Census Bureau, Gerousia.
Buildings that lost an effect, with the flat replacement:
* Genome Rights Court, Registry of Kin, Guardians' Chamber, Equal Standing Commission: stability removed -> +10 espionage.
* Legislative Drafting Office: stability removed -> +10 espionage (keeps -5 maintenance).
* Habitat Census Bureau: stability removed -> espionage 10 -> 20 (keeps -5 maintenance).
* Gerousia: stability removed -> gold 20 -> 30 (keeps -5 maintenance).
* Keepers of the Calendar (NW): stability removed -> culture 80 -> 95.
* Petition Commons: maintenance -5 removed -> gold 5 -> 15.
* High Court of the Habitats (NW): maintenance -10 removed -> gold 40 -> 60.
Summaries and Strategy lines rewritten to match (no "steadier citizens" / "lower maintenance" left where the effect
is gone). All inside guide 5 (largest ordinary: Gerousia 50 commerce of 90; High Court 120 of 180).
Re-run: `BC CHECK: 0 problems` (flat culture 990, culture percent 10); `validate_r9.py staging\BC` -> `ERRORS: 0
WARNINGS: 2` (the two R9-E13 partner bonuses, allowed). Points 1 and 2 of "For the coordinator" above are settled.

## Culture percent restored (decision 23, 2026-11-15 late)

The decision 13 halving is undone through `_work\gen_bc.py`: Strand Library +3 percent culture again and its
exchange +10 flat culture removed (30 -> 20); Commons Broadcasting Trust 2 -> 4; Archive of the Hulls 2 -> 4; The
Great Lexicon 3 -> 5; Keepers of the Calendar 3 -> 5 (its +15 culture from decision 18 stays: 95). Summaries follow
the numbers; the Strategy lines name no percentages. `verify_bc.py` was never changed (it reports the sum, holds no
culture-percent limit). Batch culture percent 10 -> 21, flat culture 990 -> 980. Everything else in this review stays.
Re-run: `BC CHECK: 0 problems`; `validate_r9.py staging\BC` -> `ERRORS: 0  WARNINGS: 2`. BZ: no culture percent was
halved there (Homeworld Trust's +5 never changed) - nothing to restore.
