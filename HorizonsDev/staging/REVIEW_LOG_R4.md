# Horizons round 4 "Curiosities" - review log

Each reviewer appends its own section. Append, never overwrite.

## How the round was checked (2026-11-12)

* Every batch has a generator under `_work\` with self-checks; the event batches have independent checkers
  (`verify_qa.py`, `verify_qh.py`, `verify_qz.py`), the troupes a Python checker that runs the embedded blocks in the
  game's own python24.dll (`QP\py_check\`).
* Real game, unattended (`bench\scenarios\curiosities_check.py`, runs `r4a`-`r4e`, `r4final` and `r4final2` under
  `bench\out`): era by era,
  every building tested where it belongs, every trigger fired after its conditions were set up (required building,
  population, plot, a neighbouring civilization for the two diplomatic stories), every troupe trained and performing
  at home, and abroad in another civilization's Earth city (the Zero-G Acrobats only at home: no other civilization
  had an orbital city in the test). All 46 triggers fire and apply; the four memorial buildings are granted; plot events put the
  resource on the map (silk); the subdued wolf, horse and emu are granted; the ceilings of the Perform action hold.
* Three fact-check passes with web sources (follies twice, cabinets and troupes, the three event batches) and the
  independent review (`review_parts\R4_review.md`).

## Fact checks - about 50 text corrections, all applied in the generators

The two the review rated MAJOR (a false fact told as true): Pliny did not believe that tongue stones fell from the sky
(he reported it and rejected it - QC Cabinet of Curiosities); the ninth-century gunpowder warning is one of the oldest
mentions, not the oldest recipe (QA Book of Warnings). The rest, by batch:

| batch | corrected |
|---|---|
| QF | Winchester House built "for the next twenty years", not until her death; the Pineapple's height left out and pineapples hired "by the day"; the Bronze Immortal's move (the heaviest figures were left behind, not the dew immortal; no year; "nearly seventy"); the ornamental hermit told as legend, "beard or nails"; Eurysaces' grain "delivered and recorded"; Hellbrunn's theatre about 1750; the Crooked Spire's causes "usual explanations"; Nek Chand gathered first, built later; Rock Garden acreage dropped |
| QC | Ennigaldi-Nanna's museum (half a dozen objects, one clay drum in two languages - Woolley's own report); the Turk was shown "between long spells in storage"; Barnum bought on credit, one Egress sign; Houdini's nickname dropped; Worm's narwhal throne "soon afterwards"; Makapansgat (Eitzman, then Dart 1974); Voynich "convincingly identified" |
| QP | first musical instruments (not music) in space; the circus named by Hughes and Dibdin; Mezin "percussion instruments" |
| QA | old royal purple from sea snails (1856 purples were lichen dyes); Wilson's pigeons ("the hiss barely changed"); Hiero's crown was a temple offering; Pliny's glass story not "exactly" |
| QH | Nero was thrown from the chariot (it did not overturn); Herostratus "has confessed" (not a calm boast); spaghetti callers asked how to grow a tree; Liechtenstein's 81st man is a popular legend |
| QZ | Incitatus was to be consul, not senator; tardigrades survive vacuum, not boiling; Hachiko was fed by street sellers; Clever Hans got "almost" every sum wrong; "this may be how dogs begin" |

The QZ painter changed the Hachiko picture to match (a street seller sets down the bowl).

## Independent review - open findings and what was done

| # | batch | finding | done |
|---|---|---|---|
| 1 | QP | MAJOR: the three early troupes could settle up to three free Artists in every city from x15; no live ordinary building gives a free specialist before x42 (and the player's game has 161 cities) | the first three troupes leave no resident (culture burst and festival only) and cost 60 / 90 / 200; residents start with the Troubadours (x48) |
| 2 | QA, QP | two Prehistoric accidents retold round 1's Kilns of Dolni Vestonice and Divje Babe Flute; the Bone-Flute Band told the Divje Babe bone a third time | both triggers replaced with Prehistoric accidents told nowhere else in the mod; the troupe's pedia sentence dropped |
| 3 | QP | shows abroad gave a permanent +2 attitude per AI for two cheap troupes and gold at 75 percent of the hammers | attitude +1 once per civilization; ticket money half the troupe's cost |
| 4 | QH | DANCING_PLAGUE and PIG_WAR had no choice that costs nothing | the ban on music and "hold the line" now cost nothing |
| 5 | QC | Barnum's pedia closed with a joke about the 1865 fire, in which most of the museum's animals died | stated plainly |

Known and left as it is: the Bronze Immortal and the Dunmore Pineapple switch off when their conditions go (Medicine,
no fruit); four memorial buildings carry no PrereqTech by design (validator warnings); the AI never trains troupes;
the AI always takes a memorial or a free animal when an event offers one.

## After installing - catalogue cross-check and last fixes (2026-11-12, about 13:00)

The catalogue builder (`catalog\crosscheck.py`, now covering rounds 3 and 4) compared the XML, the game's own help
text and the pack's texts. XML and game help text agreed for all 28 buildings and 9 units; it found these in the
pack's own texts and rules:

| # | batch | finding | done |
|---|---|---|---|
| 6 | QZ | INCITATUS had no choice that costs nothing; under a stricter check the SACRED_GEESE golden litter (a culture gain) did not count either | Incitatus choice 2 pays 80-120 gold without anger; the litter is an 8-turn festival without culture; `verify_qz.py` fails a trigger without a choice free of every cost |
| 7 | QH | MOON_HOAX: choice 1 risked anger through its follow-up, the other two cost gold | choice 2 is now "Write to the astronomer and ask him" (+8 percent research, free); `verify_qh.py` counts a costly follow-up as a cost |
| 8 | QG | Curiosities 3 and hint 10 said every troupe leaves a resident Artist (the first three leave nobody; later ones may leave a Celebrity) | page and hint rewritten; two more hints brought into line with the fact checks (Ennigaldi's clay drum; the spaghetti callers asked how to grow a tree) |
| 9 | QC | Phaistos Disc's strategy left out settled Great Scientists; the Chess Turk's text named only the Watchmaker's Shop | both texts completed (a Hypermarket also qualifies) |

Re-assembled and installed (902 files, all matching) and re-run in the real game (`r4final2`): all 46 triggers fire,
0 Python errors, help dump 0 errors; crosscheck 0 disagreements. Every `iTechPercent` choice of the round sits on a
trigger that goes obsolete no later than TECH_STELLAR_ENGINE (a mandatory Kardashev prerequisite), and the installed
DLL (`rebuilt5`) computes the share in 64 bits anyway.
