ACCEPTED (after fixes applied by the reviewer, 2026-11-15)

# Review of batch CD - "the Seal" (administration and statecraft)

Reviewer `r8-rev-threads-3`, 2026-11-15, under `DECISIONS_R8.md`. Snapshot before my edits:
`review\_work\r8-rev-threads-3\before\CD\`. Helpers: `review\_work\r8-rev-threads-3\live.py`, `refs.py`.

Checks at the end (final plan of 08:50):
* `gen_cd.py` -> 16 buildings (NW 1, REG 10, WW 5), 80 texts, 30 art rows, 2 re-homes
* `verify_cd.py` -> `16 buildings (NW 1, REG 10, WW 5; 2 for space cities; Envoy slots on 3), 8 technologies, 0 problems`
* `validate_r8.py staging\CD` -> `ERRORS: 0   WARNINGS: 0` (both re-home rows pass the acceptance rule)
* `names_r8.py --batch CD` -> 0 clashes

## Findings

1. **FIX (applied)** - Provincial Administration quotation "These are stopped neither by snow nor rain nor heat nor
   darkness..." was given as Godley's Loeb translation of Herodotus 8.98, but I could not confirm the wording (Perseus
   would not serve the chapter; as I remember it Godley writes "stayed", not "stopped"). Replaced by the same sentence
   in its famous rendering, verified on Wikipedia "Royal Road": "Neither snow nor rain nor heat nor gloom of night stays
   these couriers from the swift completion of their appointed rounds." - Herodotus (inscribed on New York's General
   Post Office, 1914). It occurs nowhere else in the live or staged texts.
2. **FIX (applied)** - capstone pedia (Diplomatic Academy of Vienna), checked against Wikipedia "Diplomatic Academy of
   Vienna" (fetched): "held to be the oldest school for diplomats" -> "one of the oldest"; the claim that the Nazi
   regime closed it in 1938 is not in the source -> "between the two world wars it taught students of many nations";
   its seal "a volume of Persian poetry of 1778 ... for the law, for the king" -> what the source says: Athena with a
   pyramid and a palm tree and a Persian inscription "for the law and the ruler". Founding (1 January 1754, Maria
   Theresa, the Oriental Academy), Kreisky's refounding of 1964 and the move into the Theresianum in January 1965
   confirmed.
3. **FIX (applied)** - Chancery pedia: "the medieval popes counted a Chancery of Apostolic Briefs among their four great
   offices" - the Briefs office is a later creation; now "the popes kept an Apostolic Chancery that drafted and sealed
   their bulls". E-Government pedia: Estonia's Information System Authority dates from 2011, not 2001 -> "In 2001 the
   state launched the X-Road".
4. **NOTE** - capstone `BUILDING_HZ_CAPSTONE_SEAL` (coordinator's question; a prerequisite of the Concord's first
   station): no `ObsoleteTech`, no replacement, `bNeverCapture`, tradition block immediately before
   `<MapCategoryTypes>`. Its prerequisites never obsolete and are replaced by nothing: 3 Legations (Resident
   Embassies) and 2 Governor's Residences (Provincial Administration). The Legation's continuous need of Paper or Books
   holds for the whole game - both goods have live provider chains to the end (Paper -> Electronic Paper Maker at
   Animamaterials; Printer's Workshop -> Factory (Books) -> Manufacturing District, via `ObsoletesToBuilding`); the
   Governor's Residence needs a Courthouse at construction only (never obsolete). So it can be built in any later
   era. Global bonus +1 per target building (4 per city with both) - round 7's capstone size.
5. **NOTE** - play against live neighbours: Governor's Residence -10 percent maintenance at c38 (live Courthouse -10 at
   c34, Tax Office -10 at c55, Civil Servants' School -8 at c42); Khipu House -5 at c31 (Tablet Archive -5 at c30);
   Archive of the Crown of Aragon -20 percent anarchy (live: Nara's Giant Buddha -50, Cristo Redentor -100, five WWs /
   NWs at -25); Palermo Stone +2 percent gold everywhere, Pavillon de Breteuil +3 percent production everywhere (round
   7's Dinorwig +5), Estonian Data Embassy -10 percent maintenance everywhere (round 7's Palazzo San Giorgio -10). All
   inside the envelope. No wonder that feeds or heals carries a population gate. The two space buildings carry no
   per-citizen effect. Envoy slots on 3 buildings (Legation 2, Conference Hall 1, Federal Delegation 2).
6. **NOTE** - re-homes: Chancellor's Office Parliaments 48 -> Chancery 49 (one column later; it still waits for its
   King's Council; named only by traits) and Digital Voting Direct Merchandising 93 -> E-Government 89 (earlier) -
   both safe and accepted by the 09:10 rule.
7. **NOTE** - other quotations genuine and correctly attributed: Luke 2:1 (KJV); "Verba volant, scripta manent"
   (proverb); Wotton (Wikiquote gives exactly "for the commonwealth", fetched); the Treaty of Bern, Article 1; Wiener,
   The Human Use of Human Beings; Ostrom's Nobel lecture; Madison, Federalist 14. Census figures (Han census of AD 2:
   57,671,400 people, 12,366,470 households), the Charter, Patent and Close Rolls (1199, 1201, 1204), Tranchedini and
   Milan's 1455 envoy, the Telegraph Union (17 May 1865) and Metre Convention (20 May 1875) checked. Theme ownership
   (G06, G08, G09, G33, G54) respected; no subject of CH (the Black Chamber, the Cipher Secretariat) repeated.

## Files changed by the reviewer

`staging\CD\_work\gen_cd.py` (table only) and the regenerated outputs. `notes_CD.md` not edited (this review is the
record).
