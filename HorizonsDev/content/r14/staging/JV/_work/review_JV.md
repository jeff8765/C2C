# Review of batch JV (the Ballot) - reviewer r14-rev-t2, 2026-12-06

## 1. Rebuild and re-check
Before: verify_jv ERRORS 0; names 0 clashes; validator ERRORS: 0 WARNINGS: 0; cost check 0 PRICE / WEAK.
After: the same (verify_jv's chain rule brought to decision 26); capstone 1.03 of the counting-copies bar.
Backups: session scratchpad `gen_jv.orig.py`, `emit_jv.orig.py`, `verify_jv.orig.py`.

## 2. Against the plan
13 plan rows, 6 technologies as the plan (columns 46-126, none bGlobal or disabled). Effect substitutes (notes 3)
accepted: plain happiness / crime / culture instead of civic-conditional or revolt effects, one free Envoy on the
Observers' Mission. Unconfirmed plan facts (Belgium 1899, Nicaragua 1990, Pliny) correctly left out.

## 3. Facts and quotations (fetched by me: Gutenberg 6762 Politics tr. Ellis, 5669 Mill; Avalon Golden Bull tr.
Henderson; the author's `_work\src\Secret_ballot.txt`)
- Aristotle IV.9 (Ellis), Golden Bull ch. 2 (Henderson), Mill ch. VII: verbatim with correct ellipses; Proverbs
  16:33 KJV and UDHR 21 (1), 21 (3): correct. One KJV verse; two UDHR clauses of one article - acceptable variety.
- Capstone text replaced (see 5); every sentence of the new pedia is in en Secret ballot (Chartists' six points,
  Macaulay 1842, Grote's failed attempts, London School Board 1870, Ballot Act 1872, the Pontefract box sealed in
  wax with a liquorice stamp in the town's museum, Belgium 1877 ballot and booth, France booth 1913, Kentucky's
  oral vote ended 1891).

## 4. Text rules
ASCII, no percent, no ':' in names, museum tone, no living persons, no brands.

## 5. Engine sense and balance
- **Free hand-over removed (decision 26)** as in JD / JM (`FREE_HANDOVER = False`, writer and checker patched,
  "becomes" texts rewritten).
- **Chain lock-outs fixed:** the Kleroterion needed an Allotment Court and the Doge's Palace an Electors' Chamber
  in the city; both are replaced by the Electoral Office at Secret Ballot -> `PrereqOrBuildings` with the
  Electoral Office added; texts updated. Capstone gates (Polling Station, Electoral Office) are chain ends.
- **Capstone (decision 17):** "Hall of the Great Council" told the Venetian chamber (14th c., redecorated
  1577-82) on Secret Ballot (Industrial) - two eras off - and is a room of the batch's own Doge's Palace wonder.
  Moving it to Electoral Colleges is impossible (its gate buildings come at Secret Ballot) and would duplicate the
  wonder. Re-told as a kind of institution of its own era (decision 26): name "Hall of the Secret Ballot" (names
  tool: free; old claim released), new pedia, icon and splash; Type, gate, effects and price unchanged (1.03).
  Secret Ballot's tech strategy and two building strategies name it.
- Wonders: Kleroterion 1.31 x, Doge's Palace 1.50 x of the era median; the Doge's Palace `iAnarchyModifier` -25
  is player-wide on a World Wonder (one per world) - accepted. Dates: c. 350 BC Classical, 1340 Medieval.

## 6. Art
Capstone icon (a gilded hall with an urn) and splash (Venetian patricians) replaced: a red-brick civic hall with a
clock tower and a carved sealed ballot box; an 1870s town hall with curtained booths and a wax-sealed box. Others
differ in silhouette; no emblems or real faces.

## Open / for the coordinator
- The capstone re-telling (name changed, Type kept) is my reading of decisions 17 / 26; the coordinator may
  prefer another name.
