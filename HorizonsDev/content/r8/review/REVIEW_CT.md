ACCEPTED (after fixes, 2026-11-15 10:00) - fixes applied by the reviewer through `staging\CT\_work\gen_ct.py`

# Review of batch CT "the Tale" (round 8) - reviewer r8-rev-threads-1

After the changes: `gen_ct.py` -> 16 buildings (NW 2, REG 10, WW 4), 3 re-homes; `verify_ct.py` -> 0 problems;
`validate_r8.py staging\CT` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CT` -> 0 clashes. The generator was first
re-run against the final plan (Historiography now cost column 36, arrow from Geography, AND Literature).

## Findings

1. FIX (applied) - plan sync: the Historiography pedia did not name its new neighbours (the checker's notes). It now
   calls written history "a new branch of Literature" and says Herodotus "filled it with the Geography and the
   customs of the peoples he had visited" (true of the Histories; no claim about which arrow the tree draws). To stay
   within 200 words the sentence on the codex was dropped.
2. FIX (applied) - continuous population gate on a wonder whose happiness reaches other cities:
   `BUILDING_HZ_GRAND_HISTORIAN` (+1 happiness in every city with an Annals Office) now uses the one-time
   `ConstructCondition` Greater ATTRIBUTE_POPULATION 4 (helper `pop_once`; round-7 review finding 9;
   `CvCity::checkBuildings` CvCity.cpp 20623-20634). NOTE: Toledo (6), Don Quixote (6) and Villa Diodati (8) keep
   `iPrereqPopulation`.
3. FIX (applied) - fact: "Paper, made in Baghdad by 793" -> "from the 790s" (the first mill is usually dated
   794-795).
4. NOTE - quotations: Homer, Iliad 1.1 (Butler); Thucydides I.22 (Crawley); al-Kindi, On First Philosophy (Ivry) -
   Wikiquote's sourced wording, accepted; Austen, Northanger Abbey ch. 5 (elision marked); Thoms's Athenaeum letter
   of 1846; Gernsback's Amazing Stories editorial of April 1926; Sagan, Cosmos (1980) - all as I know the texts.
5. NOTE - facts spot-checked: Academie francaise (22 February 1635 letters patent as Wikipedia gives it, dictionary
   1694, ninth edition completed 2024, Quatre-Nations since 1805); the first imperial dragoman on record carried a
   treaty to Venice in 1479 (Wikipedia, Dragoman); Hunayn, Gerard of Cremona, Robert of Chester 1145, the Siyi guan
   1407, Ramsay 1725 / Leake 1728, Relation 1605, Gazette 30 May 1631, Oxford Gazette 7 November 1665 and Pepys,
   Cervantes' dates, Finnish Literature Society 16 February 1831, Lonnrot, Villa Diodati 1816 and Tambora, Argosy
   1896, the Rosetta Disk, Memory of Mankind 2012, Arctic World Archive 2017, Southampton 2013, Beresheet 2019 and
   Odysseus 2024 - consistent with what I know.
6. NOTE - names: the capstone "Acad&#233;mie fran&#231;aise" (numeric entities, as decided) and the Finnish
   Literature Society are learned bodies of long standing (DECISIONS_R8 item 2).
7. NOTE - play: capstone pays 4 per city with both buildings (no value 2); the Finnish Literature Society's +2
   culture per Folk Tale Archive is one building type, inside the live NW range (Kunstkammer 4 per city); the Glass
   Memory Vault (+8 research, +12 culture at column 109) sits below live ordinary buildings of columns 105-113 (up
   to 30); the Orbital Memory Vault's 0.1 research / 0.2 culture per citizen gives about 40 / 80 in a city of 400
   (DECISIONS item 8: modest). Orbital map categories CISLUNAR + SOLAR_SYSTEM as round 3's convention; lunar LUNAR.
8. NOTE - re-homes (grep over Assets XML and Python): Heroic Epic Literature 34 -> Epic Poetry 31 is earlier (named
   only by the Great Artist's build list and a wonder's per-building bonus); House of Wisdom Theology 42 ->
   Translation Movement 49 is later, but only a culture building's production bonus and round 5's world-race trigger
   name it (nothing stranded; its subject, Baghdad c. 800, belongs to the technology); the Rosetta Project 108 -> 109
   (the coordinator gave it to CT). Neither is named by the mod's Python.
9. NOTE - ownership: libraries, newspapers, publishers, translators, archives of literature and folklore are CT's
   (guide 4.6; themes G22, G49, G50, G52); Envoy slots on two buildings; Deep-Time Archives' strategy names DK's Hall
   of the Ages, whose PrereqTech is indeed this technology.

`notes_CT.md` predates these changes; this file is the record.
