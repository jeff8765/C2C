ACCEPTED (2026-11-15) - reviewer r8-rev-destiny - batch DA as a system (stage 2)

Batch DA (author r8-python): the four victories, `HzCrescendo.py` / `HzCrescendoData.py`, the wrappers, the two core
patches, Old Books 2, the concept pages - reviewed together with the six content batches as they are staged now (DS
DV DG DC DK DF, after this reviewer's fixes). No change to DA was needed. Last runs: `verify_da.py` 0 ERROR / 0 BLOCKER
/ 0 WARN; offline harness 158 checks, 0 failed, in the game's python24.dll and in Python 3; `validate_r8.py` ERRORS 0,
WARNINGS 2 (the Chronicle's Monumental culture level = decided; the screen-only key `TXT_KEY_HZ_CRESCENDO_DESTINIES`).
Cross-check script: `review\_work\r8-rev-destiny\da_system.py` (0 problems).

## 1. Victories against the stations really staged

* `Horizons_DA_CIV4VictoryInfo.xml`: VOYAGE, GARDEN, CONCORD, CHRONICLE in this order, appended after the 11 core
  victories (indices 11-14), no delay, no movie, no `bDiploVote` / `bTotalVictory`; the Chronicle adds
  `CULTURELEVEL_MONUMENTAL` x 3 (decided).
* Carriers (threshold 1 each, none obsolete, none replaced, no `VictoryPrereq` anywhere in the six batches): Voyage 5
  (Cartography, Precursors, Fleet Away, Landfall, Beacon), Garden 5, Concord 5, Chronicle 4 (+ the culture cities).
  No victory can be won with fewer conditions than its road. Every finale is a World Wonder with `iConquestProb 0`
  (DC's corrected in its review), so no destiny changes hands by capture.
* Map categories: markers and the Epilogue rewards list every Sol category; station 1 / 2 buildings stand on Earth
  (DV's also in orbital cities); the Voyage's finale and halls are orbital - all reachable on the Sol map. On maps
  without Mars or without space cities the Garden / the Voyage cannot be completed - accepted in the spec.
* Projects carry no threshold; the Assembly has no `bVictory` vote (so VICTORY_DIPLOMATIC is unaffected).

## 2. Markers

The nine rules (`_ruleFleet` ... `_ruleWonders`) match the help texts of DV DG DC DK word for word: 4 different halls
of the 12 (AX 6 + DV 6) after the Precursor Program; Landfall 40 x speed / 100 turns after the Fleet marker's build
year (AX's proven `_turnsSince`); Green Mars = ceil(Martian land / 4), at least 12, plots owned by the team, gate
Institute + the technology of `BUILD_TERRAFORM_MARS` (Planetary Terraforming); 3 of the 17 Terraformed World Wonders;
Speaker = the source is active, has a secretary vote and elected this team (no Speaker by default for the builder);
Charter = Speaker + 4 of DC's six articles passed; Open Skies = Envoys, no war with a living major team, open
borders with half (at least one) of those met; Crafts = 20 of the 39 capstones; Wonders = 30 World Wonders (the
engine's own definition) with 2 each in 9 eras. At most one new marker per team per turn (the rest a turn later),
no world news of its own (each marker's chronicle event announces it), team copies for every member (rule b).

## 3. The record that follows the capital (rule a)

One SdToolKit value ("Horizons", "crescendo"); per player the civilization Type, the turn each of the 28 TRACKED
buildings was first seen, the Filters' turns and the Coordinator turn. A tracked building the player no longer owns is
put back into its current capital (silently; next turn if it has no capital), so a lost capital costs nothing of the
destinies, the Filters' answer, the lessons or the rewards. Every tracked building is `bNeverCapture` - required: a
capturable one would exist twice after a capture (DS's Kept Sun was capturable and was fixed in its review). A
re-given marker does not repeat its chronicle popup (each trigger fires once per player). A slot taken over by
another civilization starts empty.

## 4. The Filters against `filters_DF.tsv`

The 12 rows of the data module equal DF's table (trigger and event Types, era, alternatives - capstones resolved to
`BUILDING_HZ_CAPSTONE_*`). Offer once, from the Atomic gateway; warning k only with ACCEPTED, only while the gateway two
eras later is unknown, after every earlier filter is resolved or left behind, 25 turns after the previous trial (or
the answer); trial 10 turns after its warning; the trial's city is the capital (only `BUILDING_PALACE` has `bCapital`
in the live XML, so a trial can always pick it). Turn counts unscaled, as the spec says. DF's texts promise exactly
these numbers. Declined = DECLINED marker = nothing ever fires.

## 5. Old Books, second volume

169 technologies = the plan's 175 round-8 rows minus the six founding technologies of FA / FB (checked: none of them
in the table); the 19 Stellar destiny technologies only for a player in the Stellar era; grants are the gaps whose
prerequisites the team holds, in dependency order, silent (`setHasTech` without announcement); AI players wait until
every human has answered (round 7's F1 fix); the decline help says that technologies may then arrive through tech
sharing with their own announcement.

## 6. What the player's own game gets (Mastery, Transhuman era, 161 cities, round 8 arriving in a running save)

* Needs the DLL with fix E1 first (INSTALL_CHECKLIST 6): then the Dyson Swarm and the four destinies are switched on
  in the 2024 save. Under Mastery a met destiny never ends the game; it is recorded (countdown 0), shown by the
  victory-screen patch, and its Epilogue gives the lasting reward. Without E1 everything except the victory record
  still works (markers, finales, Epilogues have no `VictoryPrereq`); only the Dyson Swarm Coordinator stays unbuildable.
* First new turn after the install: the recalculation popup, the Filters' offer (one popup; every AI accepts
  silently) and Old Books 2 (one popup) - nothing else at once. Round-8 stories are paced (8r+4 slots).
* No marker is due at once: every station 1 needs round-8 capstones that do not exist in the save yet.
* Filters: crises 1-4 are skipped (left two ages behind); 5-7 (Nanotech) come one at a time, then 8-10, then 11-12
  after the Stellar gateway: at most eight crises, two popups each, at least 25 + 10 turns apart; every loss is hurry
  anger in the capital only (DF's review removed the replayed Preparedness drains and the improvement-destroying
  asteroid).
* Cost: 0.41 ms per player per turn worst case, 12.7 ms on the heaviest turn (author's harness estimate); about 25
  engine calls per player per turn while no destiny gate is open; the Martian plot cache is built once per session.

## Findings

1. NOTE (for the install checklist) - DS's Epilogue now has `PythonCanDo hzSwarmEpilogue` (DS review): DS must never
   be installed without DA, or its Epilogue never fires. Add DS to the rule of checklist item 18 (DA ships only with
   DV DG DC DK).
2. NOTE (for the coordinator) - Batch YP's `preparedness_block.md` section 4 recommends an EventInfo `<Properties>`
   block as a "one-time" Preparedness change. It is replayed on every modifier recalculation (CvCity.cpp 18791 without
   the `adjustModifiersOnly` guard, `m_Properties` not cleared at 22200). No staged batch uses it any more (DF's seven
   uses were removed); the document should say so before anyone builds on it.
3. NOTE - In a game where the human declines Old Books 2, the AI players then enter their books and the player's tech
   sharing hands those technologies over with splash screens, as round 7 observed; the decline help text says so.
