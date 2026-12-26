# Round 9 - standing decisions of the coordinator (read before you ask; follow without asking)

Newest at the end. Usage is scarce: these rules exist so that nobody has to wait for an answer.

## 2026-11-15 (start of the round)

1. **Scope is fixed**: buildings, wonders, space resources with their improvements, trade goods. No technologies,
   no events or stories, no units, no promotions, no civics, no Python inside a batch, no change to any existing
   entry (no merge entries except the worker builds of batch BR, as batch OT did). If your subject needs one of
   these, describe it in your notes under "for a later round" and go on without it.
2. **Quotas are exact for slots** (one building per slot of yours) and targets elsewhere (one or two over is fine).
3. **A quotation is not needed.** Buildings carry no quotation; do not invent one.
4. **Names.** No display name of a living organisation or company; a real proposal carries its author's name only
   where the thing is known by it ("Glaser's ..." is fine, a made-up eponym is not). One display name per thing in
   the whole game: the name search decides; if it shows an EXACT clash, rename.
5. **Overlaps between round-9 batches**: the guide's section 6 decides by theme; a subject another round-9 batch has
   already staged is theirs (the name search shows it). Telescopes belong to BS, laboratories to BL, anything that
   makes a resource to BI, anything exclusive per city to BG, anything bound to a place to BZ or BR.
6. **Round 3's megacity buildings** (hulls, life support, districts) may be required in the city but are never
   changed; do not make a round-9 building a requirement of anything live.
7. **The validator `R9\tools_wip\validate_r9.py` is the judge.** While it does not exist yet, write your generator
   and table, and validate as soon as it appears (the tools agent announces it by creating
   `R9\tools_wip\VALIDATOR_R9.md`).
8. **Reviewers fix through the batch's generator** and record it in `R9\review\REVIEW_<B>.md`; one pass per batch.
10. **Charters are NOT exclusive** (the player, 2026-11-15, after the first version of the guide): a city may hold
    all eight. Guide 6.6 was rewritten the same evening - no `PrereqNotInCityBuildings`; instead one-time
    population gates (charter more than 30 citizens; the four steps of its line more than 40, 90, 160, 240), each
    step needing the step before it. Anyone who read 6.6 before that: read it again. In decision 5, "anything
    exclusive per city" now reads "the charters and their lines".
11. **Batch BR, answers to `BR_STAGE1.md` section 10** (2026-11-15): Q-A own glyphs in font row 13 (indices -100
    ... -87), sharing live glyphs as the automatic fallback - the font tool change waits until round 8 has closed;
    Q-B in a running game: engine-uniform placement with round 7's rules, a new trigger and the explicit list of
    the 14 Types, unimproved plots first - PLUS one guarantee: the first copy of each resource goes, where the
    terrain allows, onto a plot inside the work radius of an existing orbital city (a random eligible city of any
    player; unimproved plot first, an improved one only if the radius has no other), so that a running game sees
    the round at once; Q-C seed changes accepted (14 resources, 10 improvements, 14 buildings); Q-D parity yield
    rule accepted (never below the best live improvement of the terrain, at most 25 percent above); Q-E the two
    orbit-ring resources accepted; Q-F improvement food 0-2 accepted; Q-G round 8's workers stay without the new
    builds (note for a later round); Q-H the simulator copy may run in Stage 2 (single core).
12. **Answers to the first authors' questions** (2026-11-15 late): National Wonders DO get a splash request and a
    `MovieDefineTag` (as round 8). Requiring a round-3 hull, life-support or district building in the city is
    allowed. Round 8's specialists (`SPECIALIST_HZ_ATHLETE`, `_ENVOY`, `_WARDEN`) may be given slots where they fit.
    A National Wonder may add commerce to every copy of a partner building of its own batch
    (`GlobalBuildingExtraCommerces`): at most 5 per copy, at most four such wonders per batch. Subject overlaps
    between round-9 batches are settled in the review: the batch whose THEME the subject is keeps it (guide 6 and
    decision 5); the other keeps its building only if its angle is plainly different (a trading service against an
    instrument), else it gets a new subject.
13. **Round budget - CORRECTED 2026-11-15 late (the first version of this item, with budgets of 2,400 research /
    1,500 gold / 950 culture, was wrong: it measured against a test city that had built almost none of the live
    buildings).** The yardstick is what the 373 LIVE late buildings of a cislunar city add when all are built
    (`research\coordinator\live_sums_r9.py`): research +13,280 flat and +290 percent, gold +18,298 and +155,
    culture +4,050 and +15, production +2,556 and +740, espionage +505, happiness +205, health +213, defence +700.
    The round as staged (`tools_wip\slots_check_r9.py` section 5) adds research +4,566 / +75 percent, gold +4,275 /
    +44, production +1,361 / +53, culture +3,465 / +61, espionage +755 / +20, happiness +236, health +145. That is
    a third of the live sum for research and gold and is ACCEPTED as it is. To trim in the review, through the
    generators: **culture percent** (61 against a live 15): every batch halves its summed culture percent
    modifiers (round down; a building left with 1 percent loses the modifier and gains 10 flat culture);
    **city defence** (decision 15): BM halves `iDefense` and `iBombardDefense`. Nothing else is scaled. The
    deciding game test compares a megacity with every live building built, before and after the round.
14. **Answers to BG, BZ, BI, BC** (2026-11-15 late): the maintenance cap -5 / -10 / -15 is by class (ordinary /
    National / World Wonder), as the validator reads it. Espionage defence is not a percent modifier. BZ's belt
    buildings keep `FEATURE_ASTEROIDS` gates (on the Sol map the belt stands on inner-system terrain - READ by
    r9-bz; the player's WorldBuilder map is unchecked: game test). BI: one building may make two live resources;
    `PrereqBonuses` gates that switch off stay as batch OP has them. Open for the game tests: whether a trade good
    made in one orbital city reaches the others; the outer-terrain and feature gates on the player's map.
15. **BM** (2026-11-15 late): the Earthguard Directorate's +10 defence in every city (Earth cities too) stays - it
    is the planetary-defence wonder. The summed city defence of the batch (+365 percent, bombard +145) is cut to
    about half in the review (the live space buildings give 35 to 45 each; a habitat should not become
    unconquerable through this round alone). Whether flammability acts in space cities: game test.
16. **Wonder overlaps** (2026-11-15 late): a subject belongs to the batch that staged it first. BX keeps "The Great
    Orbital Exposition" (the 1851 exhibition as model) - BQ's "The Solar Exhibition" takes another subject. The
    hypertelescope belongs to BY (Transhuman); BQ's duplicate Type takes another subject. KEO is BQ's.
17. **BR as staged is accepted** (2026-11-15 late): 11 improvements (the rig split into an inner Asteroid
    Processing Rig and an outer Volatile Extraction Rig), Graveyard Orbit on cislunar space only, the Low-Energy
    Corridor on outer space only, the three re-angled buildings, and in the first-copy guarantee plots owned by
    the chosen city's owner first.
18. **Two more round sums are capped** (2026-11-15 late, found by r9-rev-d): **stability** (`iRevIdxLocal`): over
    the whole round at most -40 in one city - BC keeps it on at most six buildings (-5 ordinary, -10 National
    Wonder), the Forum charter line of BG at most -10 in all, nobody else; **maintenance** (`iMaintenanceModifier`):
    over the whole round at most -35 percent in one city - BC -15 in all, BG's Forum line -15 in all, BZ -5,
    nobody else. A building that loses such an effect gets a small flat effect of its own kind instead (10 to 20
    culture, espionage or gold inside guide 5) and a true Strategy line.
19. **Charter lines do not take subjects that guide 6 gives to another batch** (found by r9-rev-c): pilots,
    bonded stores and clearing houses are BE's, baths and clinics BH's, customs seals BM's. BG re-subjects its
    Swarm Pilotage Office, Outbound Bonded Warehouse and Low-Spin Bathhouse.
20. **BR after its review** (2026-11-15 late): the engine's discovery of resources on worked plots
    (`CvPlot::doBonusDiscovery`) will now also add copies of the BR resources on worked space plots - ACCEPTED: it
    is the base mod's own rule for every map resource, it slows as copies grow (odds fall with copies + 1) and
    with game speed, and each new copy opens its building to one more city; measure it in test P7 / BR-G7 and
    damp it only if the count runs away. Copies on feature plots on new maps: accepted. "Corridor Toll House"
    keeps its name. For the round's Python (after round 8 closes): round 7's `_doProspect` must apply the
    first-copy guarantee to the 14 BR resources (`staging\BR\prospectors_BR.md`).
21. **`iMilitaryProductionModifier` builds no ships** (found by r9-rev-f, READ in the engine: the modifier reaches
    only units with the "military production" flag, and of the space units only four infantry kinds have it; no
    space warship does). A round-9 building that promises faster ships uses `UnitCombatProdModifiers` for the ship
    unit combats instead, as r9-rev-f did in BX and BY (Fusion Drive Proving Ground, Medusa: copy their shape).
    Still to change: BG (3 uses, the Shipyard charter line), BI (1), BM (1) - unless the building really means
    infantry. The guide's 6.6 named the wrong tag; that was the coordinator's error.
22. **Flammability is given in the one-time form live buildings use, never as a per-turn source** (found by
    r9-rev-b: a per-turn flammability source reaches every fire threshold within turns). This is about
    flammability only: crime, disease, education, tourism and pollution keep the per-turn constant sources that
    live buildings use for them. Fixed in BI; BL and BX one building each (r9-rev-b). The
    validator does not catch the form yet (tools follow-up). **Live faults found by the reviews, owed to a later
    install, nothing touched now:** two live FutureBuildings carry the same per-turn flammability form
    (`review\REVIEW_BI.md` names them); the live round-3 Mirror Furnace Works quotes Odeillo figures that do not
    match the source; the live Earth-side flammability / fire events DO act in space cities (seven fire events
    without a map category).
23. **Culture stays as it is** (the player, 2026-11-15, told that the round's culture percent is +32 against a
    live +15: "It's fine if the orbital cities have more culture in the end, they should be bigger after all").
    Culture - flat and percent - is NOT trimmed further, and the game test does not judge it against the "about
    equal" line of guide 5. **The player then asked for the old values back ("let's have the old +61 to culture
    back"): the culture-percent halving of decision 13 is UNDONE** - BC, BG, BX and BQ return to the culture
    percent modifiers their authors wrote (and lose any flat culture given in exchange).
24. **Batch BA (the round's Python, by r9-python) is accepted as written** (2026-11-16), with its three departures
    from `prospectors_BR.md` (work radius taken as 21 plots, 9 when it cannot be told, 37 when the city works the
    third ring; copy counts drawn before the first copy; "found near <city>" only when the player's team has
    revealed plot and city). For the tools: `integrate.py remove TX` (round 7) is REFUSED while BA is installed -
    remove round 9 first. BA's one `event` picture is painted with the second art wave.
25. **Partner bonuses, completed** (2026-11-16, asked by r9-tools-int): a National or World Wonder's
    `GlobalBuildingExtraCommerces` may name a building of its own batch OR a LIVE player-built building an orbital
    city can build (the reviewers accepted BC's, BX's and BY's live partners) - never a building of another
    round-9 batch. Limits as decision 12 (at most 5 per copy, four such wonders per batch). BZ's small-moon and
    ring feature gates count with its belt line. Decision 9 (quiet machine) ended with round 8's close.
26. **The Martian Polar Mirror (BY) keeps `BUILDING_SPACE_COLONY_MARTIAN` as its partner** (2026-11-16): the
    mirror serves Mars, so its bonus per Martian colony core (one per Mars city, at most 5 per copy) is meant,
    although no orbital city builds that core. The validator's warning stands as a note.
27. **Research and gold stay as they are** (the player, 2026-11-16, shown the game measurement: a fully built
    megacity of 340 goes from 54,022 to 88,206 research and from 20,223 to 34,291 gold with round 9 - 0.63 and 0.70
    of what the live late buildings give, above guide 5's "half" line): "let's keep research and gold as they
    are". Guide 5's deciding test is thereby met by decision; nothing is scaled. The Saves folder of the player
    (16 files since 2026-11-15 18:08) was the player's own clean-up - no fault, nothing to restore.
28. **A new game is the case that matters** (the player, 2026-11-16: "I'm going to start a new file once the mod is
    done, backward compatibility isn't that important"). The remaining tests are weighted accordingly: Stage 5
    (an AI game on a new Sol map) comes first; of the old-save reruns one confirmation of BA's fix is enough
    (S4R71); the survey popup need not be photographed on the old save. The player's save files are still never
    written, moved or deleted.
9. **The machine must stay quiet** while round 8's timing tests run: no parallel renders, no all-core jobs. Art is
   painted after round 8 closes; authors only write `art_<B>.tsv`.
