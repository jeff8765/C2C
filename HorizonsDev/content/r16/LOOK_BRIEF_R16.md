# Round 16 "Sunward" - the picture probe (`r16-look`)

You are the modeller AND the game's only owner in Stage 1 (decision 4 of `R16\DECISIONS_R16.md` lifts rule 1 of
`R16\AGENT_RULES_R16.md` for you: the game, the bench and the test stage are yours; `<mod>\Assets` changes only
through `tools\test_stage.py`, never by hand; everything else stays read-only). Your paper:
`R16\LOOK_R16.md`; your folders: `R16\look\` (models, scripts, pictures) and a probe batch under
`R16\staging\<code>`.

**The question the round hangs on:** what can be SEEN around and on the Sun in the real game? The design waits
for your verdict. Be quick and plain: probe pieces, not finished art.

## Read first

- `R16\AGENT_RULES_R16.md`, `R16\DECISIONS_R16.md`.
- Memory notes: `c2c-3d-model-pipeline.md` (the art3d kit, the slab rule, the Venus finding: bright terrain drew
  over blended parts - the Sun's terrain may do the same), `bench-pictures.md`, `mouse-input-allowed.md`,
  `foreground-sessions-standing-ok.md`, `civ4-launch-and-altroot.md`, `grandeur-bench-findings.md`,
  `worldwright-bench-findings.md`, `strata-bench-findings.md`, `bash-tool-backslash-and-path-traps.md`,
  `civ4-startup-scans-mod-folder.md`.
- `HZ\art3d\README.md`; `HZ\bench\SHOTS.md`; `HZ\content\r15\PICTURES_R15.md` (the newest foreground picture
  sessions: the recipe that works today); `HZ\content\r12\BENCH_R12.md` "Stage G1" (how round 12's stage
  features were staged over the installed game and photographed on Venus; `test_stage.py --over-installed`,
  `HZ\tools\R12_TOOLS.md` section L); `HZ\staging\KS` (round 12's stage features: the XML a feature with a
  model needs, its generator).

## Rules that are not negotiable

- Engine `rebuilt18` everywhere; reference fingerprint `HZ\content\r15\tools\_stageb\fp\after_p152.json`.
- A `Civ4BeyondSword.exe` that is not yours -> wait and write it down; never close it. The test stage is ON only
  while you run; whenever you end your turn or stop: your game closed, `python tools\test_stage.py remove` done,
  `test_stage.py status` = nothing installed, `integrate.py check --dll rebuilt18` exit 0, fingerprint = the
  reference, `bench.py finish` done if a run was interrupted.
- Never touch the player's saves; never `/ALTROOT`; launch through Steam + the autorun ini; never edit
  `Assets\Python` while the game runs. Verify every .nif byte for byte after it is staged (a truncated .nif
  kills the game silently).
- Foreground picture sessions are allowed without asking. Write `RUN STARTED <time>` / `RESTORED <time>` into
  your paper for each. Only the bench's own game window: no clicks in other windows, no whole-screen captures.
  Other sessions run compute jobs on this PC: timings mean nothing today, pictures are what counts.
- Foreground wait loops of at most 9 minutes; never wait for a notice. C: below 20 GB free -> stop.
- Pick a batch code for the probe that is free in every round's registry (not NC) and write it into your paper.

## What to find out (in this order; stop and report after L3)

L0. **Baseline.** A new C2C_Sol game (the smallest world size that keeps the Sun at full size is enough; say
    which you used): pictures of the Sun as it draws today - close, wide, the widest zoom the game gives, and the
    globe view - of the ring of `TERRAIN_INNER_SOLAR_SYSTEM` plots around it, and of Mercury. How many plots of
    the Sun fit on one screen at the widest zoom? This says how big a "whole Sun" change can be seen at once.
L1. **Probe pieces** (art3d kit; each a few hundred triangles; soberly drawn: thin mirror / collector films
    holding station on sunlight, no fantasy machinery):
    a. a collector field for ONE space plot in three densities (a few glints; an arc of films; a dense band),
       each in the material kinds 'blend', 'cutout' / `cutout_nb` and 'opaque', so that we learn which kinds
       show on space terrain next to the Sun;
    b. a piece meant to lie OVER a Sun plot (a veil / shell segment that dims what is under it; again in the
       three kinds), and one tall piece that stands above a Sun plot (does anything rise above the Sun's art);
    c. look at what the live game already has before you model: `ART_DEF_IMPROVEMENT_DYSON_SPHERE` (P2K), the
       live space improvements' models, the Sun terrain's own art define and textures (is the Sun a terrain
       texture, a feature, a model?).
L2. **In the game**, by Python on a test stage, in a foreground session:
    a. the probe features (or improvements - whichever the engine lets you place; say what you did) on ring
       plots: one alone, six in a row along the ring, the whole ring filled; close, wide and widest zoom;
    b. the same on Sun plots, if Python can set them there at all (say what the engine answered);
    c. a terrain swap of a few Sun plots at run time to another live terrain (to learn whether "the Sun changes
       its look" could be a terrain change: does it redraw without a reload, what does the border look like);
    d. the same pieces on Mercury's terrain and on one asteroid plot (a mine / stripped look is wanted there
       later; today only: do blended / cutout / opaque parts show).
L3. **Verdict** in `R16\LOOK_R16.md`: a table piece x place x material kind -> shows / hidden / wrong, with the
    picture's file name; what the widest view shows of a full ring; your recommendation for (i) how a field
    should be drawn, (ii) how the stages of the whole Sun should be drawn (many plot pieces, a few big pieces
    centred on the Sun, a terrain swap), (iii) Mercury. One contact sheet PNG of the best 8-12 pictures at
    `R16\look\SHEET_LOOK_R16.png` for the player. Then restore, check, END YOUR TURN with a report of at most
    twelve lines.

If a step cannot be done (the engine refuses, a tool is missing), write exactly what happened and go on with the
next; do not stall on one item for more than about twenty minutes.
