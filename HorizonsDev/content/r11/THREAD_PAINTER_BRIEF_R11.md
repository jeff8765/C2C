# Round 11 - brief for a thread painter

You paint every picture of the THREAD batches named in your task EXCEPT the technology icons (other painters do
those as `art\icons_r11_tech_<code>.py`): per thread about eight ordinary-building icons, four World Wonders and
one capstone National Wonder (each an icon AND a splash), and up to three unit buttons - about twenty-five
pictures a thread. The pack's pictures are PAINTED BY CODE: Python scene descriptions with the round's painting
kit, rendered, looked at on contact sheets, improved. `HZ` = `<mod>\HorizonsDev`.

## Read first

`HZ\content\r11\AGENT_RULES_R11.md`; `HZ\content\r11\ART_BRIEF_R11.md` - ALL of it (the kit's vocabulary, the
per-kind rules, id and file conventions, the review method on contact sheets, the commands: your full method,
binding); `HZ\content\r11\DECISIONS_R11.md` decision 8; `HZ\content\r11\ART_FIXLIST_R11.md` (the kit's known bugs
to work round - `person()` with a custom pose needs `wang=`, `bell()` in small sizes, the riding pose seats the
rider too high, `K.dish` draws as a crescent - and the kit candidates other painters wrote); `HZ\art\ART_GUIDE.md`
for the standing rules. Look at these finished sheets with the Read tool (you can see images) - they are the
standard: `HZ\art\out\r11_ph\r11_ph_icon_1.png` (wonders drawn as themselves), `HZ\art\out\r11_um\r11_um_icon_1.png`
(unit buttons), one sheet of `HZ\art\out\r11_sample\`.

## Inputs

Per thread `<B>`: `HZ\staging\<B>\art_<B>.tsv` (`id kind subject brief`; skip rows whose id starts `hz_tech_`),
the batch's `notes_<B>.md` and its review file `_work\review_<B>.md` (the thread has been REVIEWED: items may have
been dropped, moved or renamed - the tsv as it stands now is the truth; re-read it before each second pass). Where
a brief is thin, fetch a reference page yourself from the shell (curl) for the thing's real APPEARANCE - shape,
materials, colours, setting. No helper agents.

## Write

ONE module per thread, `HZ\art\icons_r11_<b>.py`, in the form the art brief gives (an `ICONS = {...}` table, one
entry per id; a wonder's icon and splash from ONE scene description); rendered output and contact sheets under
`HZ\art\out\r11_<b>\`. Motifs: COPY what you need from the finished painter modules into your own (never import
from or edit another painter's module, never edit `r11kit.py` or `build_art.py`) - `icons_r11_pa.py` / `pb.py` /
`pc.py` / `pf.py` (arches, domes, minarets, East Asian roofs, pagodas, locomotives, ships, a press),
`icons_r11_ph.py` / `pg.py` (spacecraft, landers, trusses, habitats, worlds), `icons_r11_ur.py` (hulls, aircraft,
vehicles, suited figures), `icons_r11_ub.py` / `um.py` (figures with hats, shields, weapons, horses),
`icons_r11_wm.py` / `ea.py` (a `figure()` with many poses, halls, crowds). Within ONE thread you may share your
own helpers between that thread's entries; keep each thread's module self-contained.

## The bar

- Every World Wonder and capstone is drawn as ITSELF - its real silhouette, material and setting - never a
  generic building with another label.
- Ordinary buildings may start from the kit's parametric building, but two buildings of one thread must differ
  in silhouette, and each shows the ONE thing that says what it is (a dragon kiln climbing a slope, an ice
  warehouse's sawdust-packed blocks, a sorting office's pigeonholes).
- Space buildings: orbital ones against black sky with hard shadows; named-world ones on that world's ground and
  sky (grey regolith, ochre dust, Titan's orange haze).
- Unit buttons show the defining equipment so that units of one line can be told apart at 64 px.
- Everything reads at 64 px; neighbours on a sheet differ in silhouette and colour.
- No text, flags, logos or living likenesses; NEVER a plain red cross or red crescent on a white ground (a
  protected emblem); weapons as objects, never in use against a person; religious buildings and the customs of
  living peoples with respect - architecture and landscape, no ritual, no persons at worship.

## Method

Thread by thread: first pass of all its pictures, render, LOOK at every sheet, list what reads badly, second
pass; then the next thread. Check free disk space before rendering (stop below 5 GB). Other painters render at
the same time: stay in a foreground wait loop (commands of at most 9 minutes), never wait for a background
notice. Do not send messages. End your turn with a final text of at most ten lines: the modules, ids painted per
thread, where the sheets are, the five pictures you are least happy with and why, motifs worth moving into the kit.
