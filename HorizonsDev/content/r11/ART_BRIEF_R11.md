# Round 11 "Grandeur" - art brief (art lead, 2026-11-28)

`HZ` = `<mod>\HorizonsDev`, `R11` = `HZ\content\r11`. Painters read, in order: `R11\AGENT_RULES_R11.md`, this file,
`HZ\art\ART_GUIDE.md` (coordinates, `paint.py`, style rules), the head of `HZ\art\r11kit.py` and all of
`HZ\art\icons_r11_sample.py` (48 worked examples). `ROUND7_ART.md` / `ROUND8_ART.md` finishes still hold.

## 1. Finding: where the painting effort went (rounds 7-9, measured)

* 51 painter sessions wrote 2,237 ids in 120,127 module lines = **54 lines per id**. By kind (module lines / id):
  round-7 thread modules (tech + building + wonder) 61-108; round-8 thread modules 41-52; round-9 buildings 36-46;
  round-9 wonders 85-116; units 48-62; civics 32-44; story pictures 63-100; promotions **14** (one parametric
  function drew all 107 ids: emblem per line + rank marks - the one kind that was already cheap).
* Output per id (painter transcripts, deduplicated): round-7 ~7k tokens, round-8 threads ~4.4k, round-8 units ~5.7k,
  round-9 buildings ~2.9k, round-9 wonders ~9.6k, civics 4.4k, promotions 1.7k. The code is only about a quarter of
  that: **the cost is composing each picture from bare primitives** (choosing coordinates for 20-70 shapes).
* Review rework was modest: 0-46 small fix edits per session (0-15 % of a module), median 7-8 renders, ~15 picture
  reads. Two review passes are cheap; first composition is not.
* Re-use failed: `kit.py` / `kit_extra.py` were called 1,624 times in rounds 7-9, about 80 % of them backgrounds
  (interior 209, hills 164, space 148, sky 135, planet 119, tree 116 ...); their buildings and objects were barely
  used (temple 2, pyramid 3, dome 16). Every painter re-invented the rest: **28 separate human-figure functions, 13
  horses, 6 camels, 6 elephants**, 33 copies of `mw`, 16 sheet makers; the best (figure + animals of
  `icons_r8_units_a`, rooms of `icons_r8_threads_a`, the field of `icons_r8_promo`) never reached the next painter.
  Shareable: settings, finishes, figures, mounts, vehicles, building fronts, one object signature, splashes, lint.

## 2. The kit: `HZ\art\r11kit.py` (`from r11kit import *`)

A scene body paints only the subject; the decorator makes the canvas (seed from the id), paints the setting,
finishes (frame, badge, vignette) and registers the id. Decorators come from `kinds(ICONS)`:

| decorator | does | finish |
|---|---|---|
| `@tech(era, thread='RP', field=None)` | parchment before Industrial, graded field to Nanotech, space after; small thread seal bottom-right (glyph + colour per thread, `THREADS`; `mark=False` per icon, `HZ_R11_SEALS=0` for all) | azure |
| `@building(era, place, frame=None, national=False)` | setting by place; bronze < Industrial <= steel; in space by body (`BODY_FRAME`) | bronze/steel/... |
| `@wonder(era, place, flank=..., people=..., light=..., splash=fn, national=False)` | ONE body for icon and splash; splash adds the full-width setting, `flanks()` beside the central square, small figures for scale, optional `splash(cv)` extra. Use it for projects too | gold+badge / silver |
| `@unit(place, era)` | one figure or craft in its setting | jade |
| `@civic(category)` | symbol on the category field (`CIVIC_FIELDS`: government, legal, economy, society, military, religion, welfare, language, foreign, agriculture, labour, family, cities, doctrine, space) | copper |
| `@promo(colour, rank=0..5, marks='chevrons'/'pips', ribbon=False)` | emblem on the round-8 woven field, rank marks drawn for you | jade |
| `@event(place, era)` | 256 px story picture | wood |

Settings (`place`): parchment field interior workshop lab hall town country meadow steppe desert snow tundra forest
mountain river coast sea harbour city industrial night underwater space orbit moon mars titan europa callisto
habitat deep; `tod=` day noon dawn dusk night; `horizon=`, `ground=` colour, `limb_y=`, `clouds=`.
Motifs - all `motif(cv, cx, cy, s, **style)`, filling a box of height s at (cx, cy), so they swap, combine and go on
signs: scroll slips book quill sword spear fire_lance cannon balls vase armillary ice_block hemispheres
cable_section transistor helix scissors saddle_frame posthorn letter parcel lamp_bulb gear coins scales flask atom
chip fish crown urn shield laurel hourglass anvil magnifier bell key flame drop sheaf leaf star_badge hand;
`emblem(cv, part, part, part)` lays out 1-3 motifs automatically.
Architecture (stand on `base`): `house(cv, cx, base, w, h, wall, roof=gable|hip|flat|dome|onion|vault|shed|sawtooth|
tiers|spire|pyramid, windows=rows|arched|slits|grid|band|portholes|none, courses=brick|stone|timber|glass, lit=)`,
`sign(cv, x, y, r, motif)` (hanging trade sign), `awning`, `chimney`, `yurt`, `kiln_long`, `crane`, `module_cyl`,
`solar_wing`, plus `K.temple/pyramid/dome/tower/wall/castle/factory/lighthouse/dome_hab...`.
People and craft: `person(cv, cx, base, s, d, pose=stand|hold|walk|shoulder|aim|brace|raise|carry|ride, coat, legs,
head=<HEADGEAR>, weapon_=spear|pike|lance|halberd|staff|fire_lance|flag_pole|rifle|musket|needle_gun|carbine|sword|
baton|tablet, armour=, cape=, belt=)`; `mounted(cv, cx, base, s, mount=horse|camel|elephant, ...)`;
`ship(kind=steamer|liner|sail|schooner|cog|galley|tug|supply|dredger|cable)`, `aircraft(kind=jet|airliner|prop|
awacs)`, `submersible(kind=research|bathyscaphe|sphere)`, `quadruped_robot`, `spacecraft(kind=tanker|tug|depot|
capsule)`, `boat`. Low level: `S` (solid piece), `D` (detail on a piece), `mw`, `tp`, `glowdot`, all of `paint.py`.

Examples (complete scenes of the sample; the other 45 are in `icons_r11_sample.py`):
```python
@tech('industrial', thread='LF')
def hz_tech_ice_trade(cv): ice_block(cv, 0.5, 0.56, 0.62)
@unit('country', 'industrial')
def hz_needle_gun_rifleman(cv): person(cv, 0.42, 0.92, 0.74, pose='aim', coat='#1e2a4a', head='pickelhaube', weapon_='needle_gun')
```
Drop to plain paint code whenever the subject deserves it (the body is an ordinary function). A motif you need twice
goes into YOUR module with the motif signature (`sheep()` in the sample); never edit `r11kit.py`.

## 3. Rules per kind (house style unchanged: no text, digits, flags, logos, living likenesses; reads at 64 px)

* **Technology**: ONE object or principle, large, `emblem()` or one motif; the object, not the building of the same
  thread (the building shows the PLACE). Keep the bottom-right 0.76-0.91 corner free for the seal.
* **Building**: the PLACE. Vary roof / wall / courses / place / time of day across a sheet; a trade sign or the
  trade's object in front tells WHAT it is. Do not let 330 icons become "a house with a sign": at most one in four.
* **World Wonder**: the main subject recognisably ITSELF - hand-write it (as the 8 sample wonders, 8-30 lines): right
  silhouette, towers, colours; kit pieces for the surroundings; `flank`s that belong there. For the twenty or so
  greatest wonders add a `splash=` function with a real scene (people at the place, a moment).
* **Unit**: one figure or craft, era readable from dress, headgear and weapon. **Story**: `@event`, a moment with people.
* **Civic**: one symbol, the category's field; the civics of one category clearly different in shape.
* **Promotion**: one bold emblem per LINE; ranks of a line = the same emblem + `rank=n` (lint flags them as
  look-alikes on purpose). Traditions `ribbon=True`.

## 4. Files, ids, requests

Module `HZ\art\icons_r11_<name>.py` (name from your task), `ICONS = {}` then `tech, building, wonder, unit, civic,
promo, event = kinds(ICONS)`, ends with `if __name__ == '__main__': run(__name__, ICONS, 'r11_<name>')`. Scene ids =
the function names = exactly the ids of the request tables `HZ\staging\<B>\art_<B>.tsv` (`id kind subject brief`,
written by the content authors; kinds icon / splash / event / promo; glyph / model / reskin rows are not yours).
Id forms: PRIMER section 1 (`hz_tech_`, `hz_civic_`, `hz_promo_`, `hz_proj_`, `hz_corp_`, `hz_bonus_`, `hz_impr_`,
`hz_<name>` buildings / wonders / units, `hz_<b>_<name>` stories). An id with icon + splash rows = one `@wonder`.
Era and place: from the item's technology in `R11\TECH_PLAN_R11.tsv` (or the draft). Authors: start each brief with
`era; place;`. Sample scenes may be taken over (its ICONS stay empty unless `HZ_R11_SAMPLE=1`).

## 5. Review method

1. Before rendering, list your ids with shape + two colours each; change pairs that collide.
2. Render all scenes of one mode in one command; read every sheet `out\r11_<name>\r11_<name>_icon_N.png` (cells at
   192, 64, 48, 32 px). Fix what is unclear at 48 px, cropped, hidden by badge or seal, too dark.
3. `run()` prints a **lint** (too dark, too flat, look-alike pairs by shape AND colour; calibrated so the round-8
   rank icons are caught and none of the 48 sample icons). It says where to look, not what is wrong.
4. Second pass only for failed pictures (ids on the command line make `_sel` sheets); then the splashes. Hand-back:
   ids of `ICONS` = ids of your request rows (checked in Python), weakest pictures named.

## 6. Commands (from `HZ\art`; at most 4 render processes per painter, `--procs 4`)

```
python icons_r11_<name>.py [ids] [--procs 4] [--sheets]          icons -> out\r11_<name>\icon, big, sheets, lint
$env:PAINT_MODE='splash'; python icons_r11_<name>.py; Remove-Item Env:PAINT_MODE      the wonder / project splashes
$env:PAINT_MODE='event';  python icons_r11_<name>.py; Remove-Item Env:PAINT_MODE      story pictures
```
A splash costs ~50 s of one core on a quiet PC (several minutes under load): render splashes once, at the end, in
9-minute foreground waits. Production rendering (`build_art.py render` into `prod\`) is the tools' job.

## 7. Numbers and staffing

* Sample (`icons_r11_sample.py`): 48 ids in 336 scene lines = **7 lines per id** (tech 4.2, building 8.2, wonder
  14.6 with hand-drawn subjects, unit 3.2, civic 5.8, promotion 5.0) against 54 before. The kit was written while
  choosing the sample, so its motifs existed; for new subjects expect a new motif (15-30 lines) for about half the
  technologies and a third of the buildings: **realistic 12-18 lines and ~1.2-1.8k output tokens per id, 3-4x
  cheaper; ~5x for units / civics / promotions, ~2x for wonders and stories** (their subjects stay hand-made).
* Working time: the 48 ids took ~4 minutes of writing once the kit existed, plus two review passes (~25 min, mostly
  render waits on a PC at 77 % CPU load); kit + sample + reviews 45 min, ~160k output tokens all told.
* A painter session can now do ~150 tech / building / unit / emblem ids, or ~45 wonders with splashes, or ~45 story
  pictures (old: 40-90 ids). Round 11 (~1,290 ids, ~1,480 pictures) -> **14 painters instead of ~28**, split by KIND
  (one style per sheet; lint compares like with like), within a kind by thread order: tech_a / tech_b (R* / L* +
  rest), build_a / build_b (same), wonder_a..d (PA+PB, PC+PF, PG+PH, the threads' wonders), unit_a (UB UC UM) /
  unit_b (UD UE UR), emblem_a (IA-IE, NA NB), emblem_b (JB JC WM WN), story_a (EA) / story_b (EB EC). Two waves of
  seven; at the end one `lint(..., others=...)` per kind over all modules catches look-alikes between painters.
* Render on this PC, quiet, 4 processes (round-9 rates): ~1,290 icons 10 min, ~205 splashes 42 min, 90 stories ~8
  min = about an hour (about four times that under today's load). Disk: masters ~95 MB (icon 9 KB, splash 400 KB,
  story 80 KB), game DDS ~55 MB, pack cache ~60 MB.

## 8. Cheaper routes per kind

Built: promotions as a symbol set (`@promo`); a thread seal for technologies (30 glyphs + colours; coordinator's
call whether it stays on - older tech icons have none). Not available: unit buttons rendered from the donor model
(nothing renders a `.nif` outside the game; game pictures need the bench) - figure / mount / vehicle generators instead.

## 9. For the tools engineer (what `build_art.py` must learn; the art lead edited nothing there)

* `R11_BATCHES` = the codes of `R11\BATCHES_R11.tsv` in its order (LG, KZ request nothing; harmless), in step with
  `integrate.R11_BATCHES`; `render --r11` / `status --r11` as `--r9` (`cmd_render` line 814 knows only --r7 / --r9).
* Painter modules are per KIND (`icons_r11_tech_a/b, _build_a/b, _wonder_a..d, _unit_a/b, _emblem_a/b, _story_a/b`),
  so one batch's ids live in several modules: status --r11 names the module from `scene_registry()`, not from a
  batch table like `R9_PAINTERS`.
* `load_manifest()`: the round-9 branch (`R7_ID_KINDS` + `R8_ID_KINDS`, `staged_types`) for R11_BATCHES;
  `STANDIN_BATCHES += R11_BATCHES`. Collision base: `game_files_before()` returns for round-11 items the files of
  the ROUND-10 game - a new `r10_game_files()` from the fresh `tools\fingerprint_before_install_r11.json` +
  `tools\art_catalog.json`; `cmd_collisions` reports round 11 likewise.
* Scenes are plain zero-argument functions returning a Canvas (`_render` unchanged). `r11kit.py` is not scanned
  (not `icons_*`) but IMPORTS `icons_r8_units_a`, `icons_r8_threads_a`, `icons_r8_promo`: never rename or remove
  those. `icons_r11_sample.py` registers nothing (guarded). Glyphs: a `glyphs_r11.py` as `glyphs_r9.py`, not kit work.

## 10. What the sample shows, honestly

Sheets `HZ\art\out\r11_sample\r11_sample_icon_1..4.png`, `_splash_1..2.png`, `_event_1.png`. Against round 8 / 9:
tech emblems, civics, promotions, units at the same standard; buildings a little plainer (the parametric front can
look generic - the post house); wonder icons recognisable; AUTO splashes = "the subject in its landscape", like the
round-6 / 9 landscape splashes, plainer than round 8's story-scene splashes. Weakest: hz_led_foundry,
hz_tech_solid_state_physics, hz_thingvellir, hz_tech_orbital_refueling (dark).
