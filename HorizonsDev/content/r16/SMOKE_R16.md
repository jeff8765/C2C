# Round 16 "Sunward" - smoke test for a HUMAN (r16-story, 2026-12-08)

Round 16 was installed on 2026-12-08 at 08:34 (`INSTALL_R16.md` section 10, decision 24). The bench proved the
mechanics in runs W3-W11 (`BENCH_R16.md`, verdict "INSTALL AFTER THESE FIXES", fixes X5-X9 done). The live load proof
(run lp1, 08:40) had not reported when this list was written.

These steps cover what the bench could not see. Sources:
- the bench's "Owed to a person's eyes" and "other notes for eyes";
- decision 22.4 (`INSTALL_R16.md` section 8);
- the FIXLIST "For the bench" items the runs did not reach;
- the reviews' open points (`staging\SW\_work\review_SW.md` 7, `staging\SU\_work\review_SU.md` 4, `staging\SF\_work\review_SF.md`
  "For the bench").

**How to use it.**
- One line per step: what to do -> what to expect.
- Report a step as `S<n> ok` or `S<n> <what you saw>`.
- Use a NEW test game for Tiers 2 and 3. WorldBuilder or the Python console may grant technologies and place buildings.
  Never test on the player's save itself, except in Tier 1, which only looks.
- The History screen opens with Alt+Ctrl+H.
- Column numbers are those of the technology screen (188 columns): Mercury Disassembly 171, Swarm Orchestration 177.
- The player's guide is `content\ROUND16_GUIDE.md`.

**Marks.**
- **[bench: part, W<n>]**: the bench proved this by code or by picture in run W<n>; what is left is named.
- **[eyes]**: the bench did not test it, or only a person can judge it.

## Tier 1 - ten minutes in the player's own game (column 32: round 16 is asleep there)

- S0 [bench: part, W7] Load the player's save after the install -> it loads without an XML or Python error window. If
  the "recalculate modifiers?" question comes, answer it once. Play three turns: End Turn feels as before.
  - W7 measured this on a copy: zero round-16 calls, an identical game, turn time +0.9% (noise), memory 1,617 against
    1,610 MB.
  - Whether the question comes at all was not recorded (UNVERIFIED).
- S1 [bench: part, W6] Alt+Ctrl+H -> five tabs, with "Swarm" leftmost (Swarm, Voyages, World, Book, Ledger). The title is
  clear of the tabs at the player's own resolution. The Swarm page shows only "No empire has begun to build around the Sun
  yet ..." naming Mercury Disassembly and Swarm Orchestration. No Python error.
  - W6 saw the tab at 1920, 1366 and 1024, in new games only.
- S2 [eyes] Civilopedia ->
  - Concepts holds "The Swarm around the Sun" (seven bold paragraphs, the two technology links work);
  - the Collector Cohort page shows its own button;
  - the Swarm Keystone page and the feature pages (Collector Berth, Collector Field, Swarm Veil, Mass Quarry) are readable;
  - no raw `TXT_KEY_` anywhere.
- S3 [eyes] Hover Mercury Disassembly (171) and Swarm Orchestration (177) on the technology screen -> "Open a Mass Quarry"
  and the Collector Cohort / "Lay a Collector Field" are listed. Kardashev Ascension costs 650,000 at Normal (more at
  Snail), the Dyson Swarm Coordinator 80,000.
  - FIXLIST DY asked the bench for the Pedia numbers; no run reports them.

## Tier 2 - a NEW test game past the swarm technologies (C2C_Sol, random events ON, Large or bigger; grant technologies)

- S4 [bench: part, W3 W5] Grant Swarm Orchestration -> within about 7 turns:
  - the message "The stations around the Sun have been surveyed: N collector berths ...";
  - the survey story popup with its picture;
  - faint berth markers on the ring.
  - Can you find the berths at the player's zoom? They are known to be faint (decision 19).
  - W5 saw the berths drawn at the old pace of 40 a turn; the installed pace is 16.
- S5 [bench: part, W3 W4] Open a Mass Quarry by hand with each of the three workers (Rigger, Orbital Assembly Swarm, Belt
  Prospector) -> 1,000 gold, the worker kept, the Mass Quarry picture. Then do the same on a Mercury plot that already has
  a Solar Array: the array stays. Hover the build button there: the help says that no new improvement can follow.
  - The bench ordered these by script, never through the button.
- S6 [bench: part, W4] A space city with a Docking Bay, mass below 12 -> the Collector Cohort is greyed with "Requires
  Collector Feedstock" in red and the explanation. Play until the stock reaches 12 -> the unit becomes trainable in the
  OPEN city screen without closing it.
  - W4 proved the state turns at once; the screen's own refresh is not proven (`review_SW.md` 7.3).
- S7 [eyes] Lay a field by hand -> the button on a berth, greyed on a berth inside a rival's borders, absent on a bare plot
  or a field. The Cohort is gone, and the "unfurling" picture appears.
  - Also try two Cohorts in ONE selection group on a berth: one is used, the other stays. Never tested (W3: CyUnit has no
    `joinGroup`).
- S8 [bench: part, W5 W6] Reach Glitter and Arcs (WorldBuilder Cohorts are quickest) -> one news line per stage, and a
  stage story popup with its picture.
  - Take the SECOND choice of at least two stories. The bench always clicked the first row.
  - "The Driver Sings", second choice -> the mass stock grows by one field's worth (12 at Normal). W4 proved the
    callback, not the popup.
- S9 [bench: part, W5 W6] On the Swarm tab, click every [+] and [-] with the mouse ->
  - the dial row changes and the page redraws;
  - the capital's research (city screen) and a space city's production follow at once;
  - a dim button does nothing.
  - W6 clicked all eight after answering a popup that had swallowed the first clicks.
- S10 [bench: part, W5] Sails 8/8 with a round-15 flight under way -> the Voyages tab's turns fall. Mirrors 8/8 during a
  round-12 Mars or Venus stage -> the stage speeds up, possibly only after up to 10 turns.
- S11 [bench: part, W5] Move the Palace -> on the next turn the beam markers stand in the new capital only.
- S12 [bench: part, W5 W6] Reach The Swarm Entire with at least a quarter of the places yours -> the Keystone in the
  capital, and its story popup.
  - Answer the popup AT ONCE: the Keystone line stands ONCE in the message log.
  - X8 traced the doubled line to a popup that was re-shown while unanswered; the bench's own doubled line is
    "not settled".
- S13 [bench: part, W10] Victory, two games ->
  - (a) a NON-Mastery game with random events ON: the Coordinator plus the Keystone end the game with "... has won a
    Dyson Swarm Victory!!!". The bench saw the ending only with random events OFF (e10).
  - (b) a Mastery game: round 8's Epilogue "The Kept Sun" pops up only once both stand. f12 saw the trigger fire; the
    popup as a person sees it is owed.
- S14 [eyes] Mirror Swarms built near the Sun BEFORE Swarm Orchestration is granted -> after the survey, those plots hold
  no berth, and the Mirror Swarms keep their yields (decision 22.4).
  - W7 could not place a Mirror Swarm by script.
- S15 [eyes] With the veil on the Sun (stage 4 or 5):
  - a Rigger can still build a Sun Scoop on a veiled plot;
  - a ground unit cannot enter.
  - W3 saw only the unveiled Sun.
- S16 [eyes] Found a space city on a ring berth -> the berth is cleared, the tab's place count falls by one, and the
  chart shows a white city frame.
  - W6 never had a city on the ring, so the frame was never seen.

## Tier 3 - look and feel (an hour; a late test game)

- S17 [bench: part, W6, models sheet] The five stages at the player's own zoom and resolution, with a unit at the ring ->
  - do the five stages read as five different things?
  - Known limits: the octagonal outline, the small veil tabs at the Sun's corners, the faint berths.
  - The bench saw zoom 0.45 at 1920 and 1024, zoom 1.0 far view, close views.
- S18 [eyes] (ANSWERED by patch 16.1: a builder now sees the Sun through the fog; check it as S29.) Fog (decision 22.2) -> move every unit away from the Sun: the swarm turns dull olive / grey.
  - Is that acceptable with the guide's advice ("keep a unit at the ring"), or is patch 16.1 (an engine export for sight)
    wanted?
- S19 [eyes] The tab chart at 1024 x 768 at stage 5 (decision 22.4) -> does the striped Sun still read as the Sun, or as an
  olive disc? Also check:
  - light-grey squares (unmet or fallen empires) told apart from the grey berth dots;
  - the tab at 2560 x 1440 (never seen);
  - no box with a scroll bar or a cut last row (`review_SU.md` 4: BOX_PAD 12 is UNVERIFIED).
- S20 [eyes] The quarry pictures at play distance -> Mass Quarry, Deep Quarry and Hollowed Crust are told apart. Known:
  faceted grey cuts, and the Hollowed Crust overhangs a small rock.
- S21 [bench: part, W8] Rivals over a long game with AIs past Swarm Orchestration (decision 22.4) ->
  - the news lines name the civilization ("Rome has unfurled a collector field at the Sun.");
  - a rival you have not met is never named;
  - is their pace (about one field per rival every 6 Normal turns after a wait of 15) a RACE or NOISE?
  - W8 saw 30 lines over turns 22-40, with the old grammar, fixed since (X6).
- S22 [eyes] Pace at the player's speed (Snail, Giant) -> 72 mass a field; quarries deepen after 90 and 270 turns; rivals
  wait 90 turns and pay 3,600 gold. These numbers come from the speed rule, never seen. Does the swarm finish before
  Kardashev Ascension and help pay for it?
- S23 [eyes] The tone of the 18 stories -> read at least the five stage stories and two others: sober and concrete, real
  names, no invented discovery, no aliens.
- S24 [eyes] Only if seen by chance (decision 22.4, W11): the tab suddenly lists all fields under "fallen empires", and
  your beam, mass and dial are reset -> the record was rebuilt after damage. Report it with the save; this is not to be
  provoked.

**What the bench proved and needs no eyes** (W3-W11; picture sheets `look\SHEET_BENCH_R16.png` and
`look\SHEET_GAME_MODELS_R16.png`):
- the berth count and its exclusions;
- the field and quarry rules;
- movement over the ring;
- rule 11 (cities' nine plots untouched for 61 turns);
- the feed gate;
- quarries deepening and the stock's cap;
- stages at their thresholds with one story each;
- the dial's four yields;
- recalculation and Palace moves;
- the Keystone rules (events on, no events, no Sun, an old Coordinator);
- victory only with both buildings;
- the Epilogue gate;
- the rivals' caps;
- the turn cost (steady 3.1 ms; a look turn about 15 ms on screen);
- the player's save with zero calls;
- the save that does not load after removal.

**Untested anywhere:**
- multiplayer;
- AI autoplay of the player's own seat with the two builds (W4: the AI made 0 quarries and 0 Cohorts; a known limit).

## Patch 16.1 "Sun Room" (installed 2026-12-09 19:29, engine rebuilt19b) - S25-S34

The bench of the patch (`grow\BENCH_161.md`, verdict INSTALL, three sittings, 25 runs in part two) proved the growth,
the painting, the records, new games and the way back by code. These steps are its "Not verified" list 1-8 and what
only a person can judge.
- Marks as above; **[bench: part, P<n>]** names the bench stage.
- Guide: `content\ROUND16_GUIDE.md`, part "Patch 16.1 - Sun Room".
- Before the first load, keep the game's newest save as it is: it is the way back. Save the converted game under a new
  name.

**Tier 1 - the first load of the player's own game (it converts at this load)**
- S25 [eyes] Load the newest save ->
  - the "recalculate modifiers?" question may come first; the bench answered No;
  - then the message "Sun Room: the map has grown east - the new, larger Sun stands there with Mercury and Venus
    beside it." appears ONCE.
  - It fades after a few seconds and may hide behind the question; nobody has seen it on screen (Not verified 2).
  - Whether it also stands in the message log is UNVERIFIED (it is an immediate message).
  - Save under a new name, reload it -> no message, nothing painted again.
- S26 [bench: part, P8] The minimap -> it shows the whole map, 188 columns, with no seam at the old east edge.
  - The new columns are black where nobody has explored.
  - Send a fast space unit east, or look on a COPY in WorldBuilder ->
    - a large round Sun near the east edge, a little south of Earth's row;
    - Mercury straight south of it, with the Caloris Basin;
    - Venus south-west of it, with Maxwell Montes;
    - the belt, Kuiper rocks and the Oort cloud in the corners.
  - The bench pictured all of this at 1920 x 1080 on a copy (`grow\SHEET_BENCH_161.png`). Judge it at your own zoom.
- S27 [bench: part, P2 P8] The old places of the Sun, Mercury and Venus (the west of the inner system) -> plain
  inner-system space, nothing left behind: no yellow plot, no Mercury or Venus ground. Each natural wonder stands once
  only (the bench counted 45 of 45). Earth and the cities look exactly as before.

**Tier 2 - a NEW Sun-room game (C2C_Sol, Giant, "Sun room" On, random events ON; grant technologies)**
- S28 [bench: part, P6] Lay the first field on the new Sun ->
  - the Swarm tab shows **1 beam point** (the rule was changed after the bench; never seen in a game);
  - 232 places, and "Fields for each stage" 1 / 35 / 93 / 163 / 209;
  - the berths first take about 20 turns to appear (12 a turn).
- S29 [bench: part, P7 P8] Hold a field, then move every unit away from the Sun ->
  - the Sun and the plots within 3 of it stay in full colour, the rest of space grey under the fog;
  - an empire without fields does not get this sight;
  - save, reload -> still in colour;
  - press Ctrl+Shift+R -> still in colour (Not verified 7; the bench sends no keys).
- S30 [eyes] First contact through the sight (Not verified 1). Let an empire you have NOT met push its border onto a
  sighted plot. The quickest way: WorldBuilder, a city of that empire beside the ring ->
  - you meet it at that moment;
  - look at what the screen shows: the first-contact greeting or diplomacy screen, and its message.
  - The bench proved the contact by code; nobody has seen the greeting.
- S31 [bench: part, P6 P8] Reach The Veil and The Swarm Entire (WorldBuilder Cohorts are quickest) -> the veil starts
  at the rim and closes inward at 12 plots a turn. Play on about 48 turns per veil -> the Sun is fully covered, first by
  the open veil, then by the closed one (Not verified 3: the bench saw only the first rim rings).
  - Does the slow closing read well, or does it lag the stage too much?
- S32 [eyes] A whole play session in a Sun-room game (Not verified 8) ->
  - the Swarm tab at 1024 x 768 with the large Sun: nothing cut, chart readable;
  - two rival fields per purchase turn in the news;
  - the large Sun as a goal: does 209 fields for stage 5 feel like the right size of work?

**Tier 3 - cost and the rest**
- S33 [bench: part, P3 P8] Turn time on a QUIET PC (Not verified 4) ->
  - ten turns of the converted game with the camera on the Sun, ten with it on the capital: no felt difference;
  - against the old game, about +11% processor time per turn is expected (11.56 s against 10.44 s on the bench).
  - The bench's 3 + 3 turns ran at 96% machine load.
- S34 [eyes] Only if it comes up: a game that does NOT get the new Sun ->
  - the message "this game's Dyson swarm has already begun around the old Sun, so the new Sun was NOT laid out" shows
    once, and the extra columns stay unpainted.
  - The bench saw the refusal in its record, not on screen (Not verified 2).
  - It needs a Giant Sol game made before the patch that already holds a field or a Mass Quarry, so the player's own
    game will not show it.

**Not for a person's eyes, and open:**
- whether the OLD Deep Time rules misplace their climate noise on a converted map (Not verified 5). This matters only
  after the way back, which a game played on 16.1 should not take;
- start distances and river crossings of the grown plots, checked by reading only (Not verified 6).

**Known and not this patch's:** reloading a turn-0 C2C_Sol game fills PythonErr.log with `isActionRecommended`
"unidentifiable C++ exception" lines. It happens without the patch too.

## For the memory checklist

```
## Round 16 'Sunward' (installed 2026-12-08 08:34) - step codes S; full list HorizonsDev/content/r16/SMOKE_R16.md
- S0 player's save loads, three turns as before (recalculation question? not recorded)
  T1 (ten minutes, player's game): S1 Alt+Ctrl+H five tabs, Swarm leftmost, "No empire has begun" | S2 pedia: concept
     page, Cohort button, Keystone + feature pages | S3 tech hovers 171 / 177; Kardashev 650,000, Coordinator 80,000
  T2 (new Sol game, events ON): S4 berths found at play zoom (faint) | S5 quarry by hand x3 workers, Solar Array stays |
     S6 Cohort greyed -> trainable in the OPEN city screen | S7 lay a field by hand; two Cohorts in one group | S8 stage
     popups, SECOND choices, Driver Sings +12 mass | S9 dial by mouse | S10 sails / mirrors | S11 Palace move | S12
     Keystone line ONCE | S13 victory ends a NON-Mastery events-ON game; Kept Sun popup in Mastery | S14 Mirror Swarms
     keep plots | S15 Sun Scoop under the veil | S16 city on a berth: white frame on the chart
  T3: S17 five stages at own zoom | S18 fog dull olive: patch 16.1? | S19 striped Sun at 1024, grey squares vs dots, 2560
     | S20 quarry looks | S21 rival news: race or noise | S22 Snail pace | S23 story tone | S24 rebuilt record (only if seen)
  Pure eyes: S2 S3 S7 S14-S16 S18-S20 S22-S24; untested anywhere: multiplayer.
- Patch 16.1 'Sun Room' (installed 2026-12-09 19:29, engine rebuilt19b): S18 is answered by it (fog sight)
  T1 (first load converts the player's game; keep the old save): S25 "Sun Room: the map has grown east" ONCE, never seen
     | S26 minimap 188 wide, new Sun / Mercury (Caloris) / Venus (Maxwell Montes) in the east | S27 old places plain space
  T2 (new Giant Sun-room game): S28 first field = 1 beam point, 232 places | S29 fog sight with no unit, after reload,
     Ctrl+Shift+R | S30 first-contact greeting through the sight (NEVER seen) | S31 veil closes rim inward, ~48 turns |
     S32 a whole session, tab at 1024
  T3: S33 turn time on a quiet PC, Sun on screen (+11 % expected) | S34 refusal message (only an old game with a field or quarry)
```
