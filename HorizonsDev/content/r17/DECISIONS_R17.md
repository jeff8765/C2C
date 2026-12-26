# Round 17 "Mosaic" - standing decisions

The coordinator answers questions HERE and nowhere else. Newest decisions are at the end. `R17` =
`HZ\content\r17`.

## 0. The request and the shape (2026-12-19)

The player: "Can you extend the mod with a new version, some techs don't have many worthwhile buildings and
wonders, we should add them!" The name "Mosaic" and the shape below are the coordinator's.

## 1. What counts, and the floor

`R17\research\_work\thin_techs_r17.py` (from the balance audit's tables of 2026-12-13 = the game as installed).
A building COUNTS for a technology when that technology is the most advanced one it needs and it is
- buildable (not a marker, trophy or auto-built effect),
- general: no religion / corporation / civic gate, not a culture-unit building,
- worthwhile: not FOR-SHOW, not NET-NEGATIVE, value per 1,000 iCost at or above the 25th percentile of the core
  buildings of its class and era.
Ordinary buildings, National Wonders and World Wonders count alike. **FLOOR = 2.** 97 technologies have none, 201
have one. The 35 religion-founding technologies (`bGlobal`) are EXEMPT (their buildings are the faith's own).
Result: **263 thin technologies, 326 new items** - `R17\research\thin_techs_r17.tsv` is THE PLAN (columns
`batch`, `tech`, `need`; `has` / `weak` / `special` / `units` = what the technology unlocks today).

## 2. Scope

Only buildings: ordinary, National Wonders, World Wonders - `BuildingInfo`, their art defines and texts. No
technologies, units, promotions, civics, events, projects, resources, improvements, Python, engine, map. One
install unit ("round 17"), removable as a whole; nothing of an older round is edited; saves made before it load
after it.

## 3. Batches (registry `R17\BATCHES_R17.tsv`)

By era of the technology: FP Prehistoric, FQ Ancient I (columns to 27), FH Ancient II (28-34), FL Classical,
FM Medieval, FR Renaissance, FI Industrial, FT Atomic I (to 109), FU Atomic II (110 on), FO Information,
FS Nanotech + Transhuman + Stellar. FG = generated guide pages and hints (tools agent). Type prefix
`BUILDING_HZ_`, files `Horizons_<B>_...` as in round 14.

## 4. Rules for every new item

4.1 **Home.** `PrereqTech` = the plan row's technology, exactly; any further `TechTypes` are of an EARLIER column.
    Each plan row gets at least `need` items that COUNT by decision 1 (so: general, worthwhile). One more than
    `need` is allowed where a true World Wonder belongs to the technology; a batch stays within `need` + 15 %.
4.2 **Theme.** The item is what that technology really brought: read the technology's Civilopedia and what it
    unlocks today (`has` / `weak` / `special` / `units`, the neighbours on its column). Not a second copy of a
    live building under a new name (names tool; the value tool's DOMINATED / NEAR-DUPLICATE flags are errors).
    A military technology gets what stands behind its units (an armoury, a stud, a proving ground, a drill
    school), not another unit.
4.3 **Mix.** At least a quarter of a batch's items are wonders (World or National). A technology with no World
    Wonder today (`ww_now` 0) and `need` 2 gets one ordinary building and one wonder whenever a true anchor
    fits. A World Wonder is a real monument, work or feat whose real date lies in the technology's era (round 14
    decisions 12 + 17); a National Wonder is an institution every nation could found once. The census of round
    14 lists free real candidates: `HZ\content\r14\research\wonder_candidates_r14.tsv` (check each against the
    names tool - many were used since).
4.4 **Worth.** By the round-17 value tool (the balance audit's model): an ordinary building or National Wonder
    sits between the MEDIAN and the 75th percentile of the core buildings of its class and era, per 1,000
    iCost; a World Wonder between its era's core median and 1.6 times it. No FOR-SHOW, NET-NEGATIVE, DOMINATED,
    NEAR-DUPLICATE, SHORT-LIVED or OVERPOWERED flag. A strong empire-wide effect needs a live precedent of the
    same era named in the notes, else the effect is local. No free population; Earth buildings may give flat
    food (round 14 decision 22), space-only buildings none.
4.5 **Production.** The AI's deciding build choice looks at production first (AI audit, 2026-12-13). Every
    workplace (works, mill, forge, yard, kiln, mine, plant, shop ...) carries production - flat hammers or a
    production modifier - and at least a third of a batch's ordinary buildings do. Culture and religion-flavoured
    buildings do not get production for its own sake.
4.6 **General.** No religion, corporation or civic gate. A resource gate only where the thing cannot exist
    without the resource, the resource is common and tradeable by then (`TechCityTrade` at or before the item's
    column) - at most a third of a batch; prefer a bonus that makes the building BETTER (`BonusYieldModifiers`,
    `BonusHappinessChanges` ...) over a gate. Coast / river gates where the thing needs water. Map category:
    Earth for every batch but FS; in FS each item goes where the technology's own buildings go (space-only items
    follow round 9's rules, validator R11-SPACE).
4.7 **Life.** At least 12 columns between the item's column and its `ObsoleteTech`; wonders obsolete late or
    never, by the live convention of their kind. An ordinary building says in the notes what it stands beside
    and what, if anything, it obsoletes into; a requirement on a live building lists the whole replacement
    chain in `PrereqOrBuildings`.
4.8 **Price.** The house cost rule through the cost tool; `iHurryCostModifier` and the cost ratings as the model
    batch has them.
4.9 **Texts, facts, art requests.** As round 14 (author brief): name, strategy, Civilopedia, help where the
    effect needs it; every date, place, name and number fetched and sourced in the notes; ASCII only, no percent
    sign, no ':' in a Description. One button per item, one splash per World Wonder, each with a one-line
    `brief` of what the thing LOOKS like.

## 5. Order of work

Tools Stage A (round-17 copies of the names tool, validator, cost and value tools) runs beside the authors;
authors start with their lists, facts and texts. Then reviewers (fix through the generators), painters, Stage B
(registry, assemble / integrate / test stage, sandbox proof), ONE bench agent (load, census, save copy, turn
time), install, catalogue, smoke steps, guide.

## 6. Open item for Stage B

`python tools\integrate.py check --dll rebuilt21` exits 1 today for one reason only: "round 10: the DLL in use is
rebuilt21, the round-10 record says rebuilt20" (`backups\r10_engine.json` was not updated when rebuilt21 went in
on 2026-12-14). The tools agent settles it in Stage B.

## 7. Tool levels accepted (2026-12-19, after `r17-tools` Stage A)

Stage A is proven (`R17\tools\_proof\prove_r17.txt`, `PROOF: PASS`; `R17\R17_TOOLS.md` "## A. Author tools ready").
The three levels its "COORDINATOR" section asks about stand as built:
- a batch above `need` + 15 % is an ERROR; a row above `need` + 1, a batch under a quarter wonders, or more than a
  third resource-gated items is a WARNING (reviewers judge those by decision 4);
- NEAR-DUPLICATE is judged against every live building, core included;
- SHORT-LIVED uses the 12 columns of decision 4.7; a FOR-SHOW building the model cannot value still counts as
  flagged (give it an effect the model can see, or name the live precedent in the notes for the reviewer).

## 8. Rulings after batch FM (2026-12-19)

- Decision 4.3 asks for "a wonder" on a need-2 row with no World Wonder: a NATIONAL Wonder satisfies it where the
  obvious world anchors are already in the game. Never force a monument: where no true anchor exists, two ordinary
  buildings are right (FM: Rat Catching, Coal Mining). The batch-wide quarter of wonders still holds.
- National Wonders reach their band through strong LOCAL effects (the validator's R17-EVERY forbids
  `GlobalBuildingExtraCommerces` and the like); one small empire-wide line is allowed only with a live precedent of
  the same era named in the notes (FM: Magistracy of Health after the Hospitals of Jayavarman).
- A single large flat number that exists only to fill the band (FM: Imperial Post, gold 26) is spread by the
  reviewer over two or three effects that fit the thing.

## 9. Reviewers (2026-12-19)

`r17-rev1` FP FQ FH; `r17-rev2` FM FL FR; `r17-rev3` FI FT FU; `r17-rev4` FO FS. Brief `R17\REVIEW_BRIEF_R17.md`.
A reviewer takes its batches in the order their authors hand them back; a batch not yet handed back is left alone.

## 10. Ruling after batch FP (2026-12-19)

"The wonder's real date lies in the technology's era" (4.3) is read by the TECHNOLOGY, not by a calendar: the mod's
Prehistoric columns hold Neolithic crafts (tracks, flint mining, herding), so a Neolithic site that is the defining
real example of such a technology belongs on it (FP: Sweet Track, Spiennes flint mines, Shillourokambos -
accepted). What stays out is a monument of a clearly later age than the craft it sits on. Texts that rest on
disputed or thin evidence say so plainly (FP: Terra Amata, hostages, tamed beasts) - that is the right form.

## 11. Rulings after batches FL and FR (2026-12-19)

- FL Insurance: two ordinary buildings, no wonder - accepted (decision 8).
- A thing named after a later state of itself is named as it was in the technology's age (FR: the powder mills at
  Waltham Abbey became "Royal" only in 1787 - the reviewer renames or re-words). An effect that is a thin fit (FL:
  Great General points on the Hippodrome of Constantinople) is swapped for one that fits. A link the source does not
  state (FR: Bock Casemates and mine warfare) is settled from a second source or the item is re-themed.
- Every batch stages its own button art defines (`Horizons_<B>_CIV4ArtDefines_Building.xml`), as `R17_TOOLS.md`
  says; the tools agent checks them for all batches in Stage B.

## 12. Rulings after batch FS (2026-12-19)

- A published visionary work (FS: Bruno Taut's "Alpine Architektur") may anchor a wonder of the space ages when it
  is named as what it was - a utopian portfolio of drawings, with its real year - and fits its technology; the text
  must not present it as an engineering study. A thin study anchor for a World Wonder (FS: Project Dragonfly) is
  kept only if the reviewer finds it carries the item; otherwise it becomes a National Wonder or gets a truer
  anchor.
- Where `cost_r17.py check` prints WEAK on round 14's wonder bar and `value_r17.py` passes, the VALUE tool is the
  bar of this round (decision 4.4); the WEAK line is noted in the review file and left.
- A building whose whole point is security or order may keep a SMALL crime effect that fits it, as long as the
  value tool's band holds; do not strip the fitting effect and fill with an unrelated one.

## 13. A living faith's house of worship never stands on a technology that reads as a verdict (2026-12-19)

FM had the Koutoubia Mosque on Fundamentalism (whose Civilopedia ties the word to extremism and which unlocks Alamut
and the Hashishin). It is REPLACED - and not by another living faith's house (Citeaux is a working abbey: the same
fault). The replacement is a site of a movement that no longer exists, told as a museum label (first choice:
Montsegur, the Cathar stronghold that fell in 1244, if the name is free and the facts hold), or, failing a true
anchor, an ordinary building of the age (decision 8: never force a monument). The rule holds for every batch:
technologies such as Fundamentalism, Fanaticism, Inquisition, Propaganda, Totalitarianism carry no mosque, church,
temple, synagogue or monastery of a living faith. A new Type and art id are allowed for such a replacement (release
the old claim, fix the art request row).

## 14. An institution wears the name of the technology's age (2026-12-19)

National Wonders have no date rule, but the NAME must not be of a clearly later age than the technology: FQ's
"Exchequer" on Abacus and "Grand Falconer's Office" on Falconry are medieval names on Ancient technologies -
OVERRULED as named. Each is renamed and re-told as the Ancient institution of the same craft (a royal counting
house of scribes and counters; a king's falconers as Assyrian and later courts kept them - whatever the fetched
sources carry), and the medieval office may be mentioned in the Civilopedia as its famous descendant. New Types and
art ids are allowed for this (release the old claims, fix the art rows). `r17-rev1` does it when it is woken for FH.
The rule holds for every batch, both ways: no medieval office on an Ancient technology, no Bronze Age shrine on an
Industrial one.

## 15. Rulings after the review of FS and FO (2026-12-19)

- FS "Taut's Alpine Architecture": the cost tool's WEAK line stays for good (decision 12).
- Three clinics with a Doctor slot (FO Precision Medicine Clinic, FO Neuroprosthetics Clinic, FS Rehabilitation
  Robotics Centre) sit on three different thin technologies and carry no NEAR-DUPLICATE flag: accepted as they are.
- FO's extra splash for the National Animal Gene Bank (a National Wonder) is kept and painted; no other National
  Wonder needs one.

## 16. Every National Wonder carries a movie tag and a splash (2026-12-19; replaces the last line of decision 15)

`r17-rev3` found that 221 of the 223 live pack National Wonders carry a `MovieDefineTag` and PRIMER 4.2 asks for tag
+ splash. So: EVERY wonder of round 17, National as well as World, has the `MovieDefineTag` and a `splash` row in
its batch's art table, in the form FI and FT have (`wlib_r17.py` of FT is the reference writer). Already so: FL, FR,
FI, FT, FO, FH (no NW). To do through the generators: FP + FQ (`r17-rev1`), FM (`r17-rev2`), FS (`r17-rev4`), FU
(`r17-rev3` in its review). Stage B generates movie defines for National Wonders as well as World Wonders.

## 17. Rulings after the review of FP, FQ, FH (2026-12-19)

All 326 items are staged and all 263 plan rows met (`hz_r17.py`).
- FQ "Saqiyah" keeps its name: it is the standard English name of the device, as "Persian wheel" is no older.
- FH Weather Lookout stays beside the live Cloud Observer's Hut (different gate and role; both retire at Meteorology).
- Obsolescence as `r17-rev1` applied it stands for every batch: an item retires where the mod's own building of the
  same craft retires; an item whose craft never retires in the live game, and every wonder, keeps no ObsoleteTech
  unless the live convention of its kind says otherwise.

## 18. All eleven batches written and reviewed (2026-12-19 about 20:35 local); rulings after FI, FT, FU

- Industrial and later workshops keep for ever: the live ones retire into Nanotech complexes that had their effects
  folded in by batch XR, which round 17 may not edit; retiring ours would only take effects away. No fold is ordered.
- Feat wonders stand (FT Solvay Conference; FU Asilomar Conference, Miller-Urey Experiment, Canada Geographic
  Information System): the game already holds wonders for works and feats.
- FU "Proportional Representation Society" (display name; the Type keeps its id) and FT "International Ice Patrol"
  (a public body) stand.
- FI Tyre Works gets a rubber line that makes it BETTER, not a gate (decision 4.6) - `r17-rev3`.
- Painters: `r17-art1` FM, `-art2` FL FR, `-art3` FP, `-art4` FS, `-art5` FO, `-art6` FH FQ, `-art7` FI, `-art8` FT;
  FU goes to the first painter that finishes.
- Stage B begins (`r17-tools`, owner of the shared tools by `content\audit\BENCH_LOCK.txt`): everything that needs
  no game. The bench agent takes the lock after it.

## 19. Stage B done, whole round CLEAN, bench begins (2026-12-19 22:20 local)

`r17-tools` Stage B: `R17\INSTALL_R17.md` (sandbox proof 28 checks pass, live game unchanged, decision 6 settled:
`integrate.py check --dll rebuilt21` exits 0). FL Andron (DOMINATED by FH's Funerary Papyrus Workshop with all
batches in view) got its own effects (`r17-rev2`); the coordinator re-ran guide, mirror and
`check_round_r17.py`: WHOLE ROUND: CLEAN (326 buildings, 0 flagged, 422 masters, mirror 0 differ).
Counts: 230 ordinary, 33 National Wonders, 63 World Wonders; 18 guide pages, 12 hints; 326 buttons, 96 splashes.
`r17-bench` owns the game from now (`R17\BENCH_BRIEF_R17.md`, paper `R17\BENCH_R17.md`).

## 20. Bench verdict INSTALL; round 17 INSTALLED LIVE (2026-12-20 01:50 local)

`BENCH_R17.md`: T1-T6 clean, verdict INSTALL. Installed by the coordinator (`INSTALL_R17.md` section 8), deep check
8286 same. Not changed before the install (bench notes, for a later round): Herb Lore Hut / Gossip Circle / Kebara
Cave get little AI interest (single-property items); AIs take National Wonders slowly; the early game is somewhat
FASTER with the round (AIs +16 % technologies, +36 % population at Snail turn 734, one seed pair). Owed: pictures of a
Mosaic page and a hint (foreground), the capital's AI value ranking (no Python getter).
`r17-bench` does a live load proof next; `r17-tools` final papers + catalogue with the install date.
