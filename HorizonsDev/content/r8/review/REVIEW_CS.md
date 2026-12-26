ACCEPTED (after fixes, 2026-11-15 09:45) - fixes applied by the reviewer through `staging\CS\_work\gen_cs.py`

# Review of batch CS "the Stage" (round 8) - reviewer r8-rev-threads-1

After the changes: `gen_cs.py` -> 15 buildings (NW 2, REG 9, WW 4), 1 re-home; `verify_cs.py` -> 0 problems;
`validate_r8.py staging\CS` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CS` -> 0 clashes. The generator was first
re-run against the final plan (08:50); costs follow the plan's cost columns.

## Findings

1. FIX (applied) - display name of a living organisation (DECISIONS_R8 item 2). The Cinematheque francaise is a
   living association; `BUILDING_HZ_CINEMATHEQUE_FRANCAISE` is now displayed as "Paris Film Archive" (name free in
   `names_r8.py`); Type, art id and pedia (which tells its history under its real name) unchanged; the Immersive
   Cinema strategy text names it. The capstone "Comedie-Francaise" stays: a state theatre company since 1680, a
   public body of long standing.
2. FIX (applied) - continuous population gates on wonders whose happiness reaches other cities (round-7 review
   finding 9; `CvCity::checkBuildings` switches the building off below `iPrereqPopulation`, and with it the
   empire-wide `BuildingHappinessChanges`): `BUILDING_HZ_YORK_MYSTERY_PLAYS` (5) and `BUILDING_HZ_LE_CHAT_NOIR` (8)
   now use the one-time `ConstructCondition` Greater ATTRIBUTE_POPULATION (helper `pop_once`). `verify_cs.py` was
   taught to accept that form as the World Wonder population gate. NOTE: Teatro Olimpico (6) and the Labyrinth
   Pavilion (10) keep `iPrereqPopulation` (local culture and research only).
3. FIX (applied) - facts that could not be confirmed: Puppetry pedia "an inscription of 903 already names a wayang
   performance" -> "inscriptions of the early tenth century already name wayang performances"; Kerala leather
   puppets "over as many as forty-one nights" -> "over many nights" (runs of 41 and more nights are recorded);
   Pageant House: the 1377 / 1387 dates rested on a search summary -> "the city's records of the late fourteenth
   century already mention a house where three of the Corpus Christi pageants were stored, and later the pageant
   houses stood together on Toft Green" (the York facts that remain - 1376, 48 pageants, twelve stations, the
   1463-1477 manuscript in the British Library, 1548, 1569, the 1951 revival under E. Martin Browne - match
   Wikipedia's York Mystery Plays page; Roger Burton's 1415 order of pageants is standard).
4. FIX (applied) - living faith framing: Ritual Masks pedia "The Egungun masquerades of the Yoruba are the ancestors
   themselves" -> "For the Yoruba the Egungun masquerades are the ancestors themselves come to visit" (the Mask Dance
   Ground pedia already frames it so).
5. NOTE - quotations checked at the source: Xenophon, Symposium 4.55 in O. J. Todd's Loeb translation ("Fools, in
   faith. They give me a livelihood by coming to view my marionettes." - cts.perseids.org, word for word; Dakyns'
   translation differs); T. S. Eliot's "London Letter", The Dial vol. 73 (December 1922), Wikisource page 780 -
   "performing part of the work of acting" is the Dial's wording (the later essay "Marie Lloyd" reads "part of the
   act"); Wilde, "The Critic as Artist" (1891); Jonson, "An Expostulation with Inigo Jones" (1631); Heilig's patent US
   3,050,870 (an honest primary-document epigraph); Quem quaeritis in Gassner's English (a primary text, named).
6. NOTE - play: capstone pays 4 per city with all three buildings (no value 2), inside the round-7 pattern; every
   ordinary building is inside its column's envelope (author's table, spot-checked with `peers.py`); the Labyrinth
   Pavilion's +2 gold +1 culture per Giant-Screen Cinema is one building type on a 10,110-hammer wonder - accepted.
   Bonuses gate early enough (Masks col 9, Leather 11, Dye 6, Horse 16, Hit Movies 69).
7. NOTE - re-homes: `UNIT_HZ_VAUDEVILLE_TROUPE` (round 2's UA) Gas Lighting 64 -> Variety Theatre 70, later by six
   columns; grep over Assets (XML, Python) and the engine source finds only its own unit, art and text entries and
   round 3's guide text (XY) - nothing stranded. The two rejections (Puppet Theater would strand round 4's Hero's
   Automaton Theatre; Mask Carver would strand the Jade Death Mask Carver) are right.
8. NOTE - engine and ownership: tradition block before `MapCategoryTypes`, no ObsoleteTech, `bNeverCapture`, three
   never-obsolete prerequisites 2/2/2; Athlete slots on Music Hall (1) and Big Top (2); theme G17 (puppets, circus)
   and theatres, music halls, circuses and cinemas are CS's (guide 4.6); nothing of round 7's Song (opera, ballet,
   clubs) is rebuilt. Variety Theatre's pedia opens with gas light and never claims an arrow source; Immersive
   Cinema (one of the 22 historically-younger arrows) does not say it grew out of Urban Culture.

`notes_CS.md` still names the old display name and the old Pageant House dates; this file is the record.
