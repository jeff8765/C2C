# Round 17 "Mosaic" - brief for a painter

The pack's pictures are PAINTED BY CODE: Python scene descriptions with the pack's painting kit, rendered,
looked at on contact sheets, improved. `<mod>` = `C:\Users\jeffr\Downloads\Caveman2Cosmos`, `HZ` =
`<mod>\HorizonsDev`, `R17` = `HZ\content\r17`.

## Read first

`R17\AGENT_RULES_R17.md` (binding; with the one exception below you are read-only outside `R17`);
`R17\DECISIONS_R17.md`; `HZ\content\r11\ART_BRIEF_R11.md` - ALL of it (the kit's vocabulary, the per-kind rules,
id and file conventions, sizes, the review method on contact sheets, the commands: your full method, binding
where this page does not say otherwise); `HZ\content\r11\THREAD_PAINTER_BRIEF_R11.md` ("The bar" and "Method");
`HZ\content\r11\ART_FIXLIST_R11.md` (the kit's known bugs to work round); `HZ\art\ART_GUIDE.md`;
`HZ\content\r14\ART_BRIEF_R14.md` (the round whose form you follow: module per batch, own render driver).
Look at finished sheets with the Read tool - they are the standard: one sheet each of `HZ\art\out\r14_zl\` and
`HZ\art\out\r14_zp\` (infill buildings and dated wonders of round 14; `HZ\art\icons_r14_zl.py` and
`icons_r14_zp.py` are the module form to follow).

## Where you may write (the exception to rule 1)

ONE module per batch `HZ\art\icons_r17_<b>.py` and its output folder `HZ\art\out\r17_<b>\` - new files only.
Never edit a kit, another painter's module or `build_art.py`; never run `build_art.py promote`, `pack` or
anything that writes to `HZ\art\prod`, `HZ\staging`, `HZ\final` or the game. The module is its own render driver,
as round 14's were: copy the `if __name__ == '__main__':` part of `HZ\art\icons_r14_zl.py` (buildings) /
`icons_r14_zp.py` (wonders with splashes), so that `python icons_r17_<b>.py [ids] --procs 3` writes masters, big
previews, contact sheets and lint under `out\r17_<b>\` (`icon\`, `splash\`) in the sizes and folder layout the
art brief gives - the tools promote them from there later.

## Inputs

Per batch `<B>`: its art request table `R17\staging\<B>\_work\art_<B>.tsv` (`id kind subject brief`); the batch's
`_work\notes_<B>.md` and its review file `_work\review_<B>.md` (items may have been renamed or dropped: the table
as it stands now is the truth; re-read it before your second pass). Where a brief is thin, fetch a reference page
yourself (curl, a few at a time) for the thing's real APPEARANCE - shape, materials, colours, setting.

## The bar (in addition to round 11's)

- A World Wonder is drawn as ITSELF; its icon and splash come from ONE scene description.
- A building is the PLACE, in the dress of its era: a Prehistoric item is a hearth, a rack, a pit, a shelter of
  hide and bone under open sky - never a house with a sign; an Ancient one mud brick, reed and timber. Vary
  silhouette, material, setting and time of day across a sheet.
- A proposal or study (space ages) is drawn as its published design shows it, soberly.
- No text, flags of living states, logos or living likenesses; NEVER a plain red cross or red crescent on a
  white ground; weapons as objects; living faiths and peoples with respect - architecture and landscape.

## Method

Batch by batch: first pass of all its pictures, render, LOOK at every sheet, list what reads badly, second
pass; then the next batch. Write `HZ\art\out\r17_<b>\WEAK.md` (the pictures you are least happy with and why).
Check free disk space before rendering (stop below 5 GB). Other painters render at the same time and the kit's
imports take minutes: stay in a foreground wait loop (commands of at most 9 minutes), never wait for a
background notice. Do not send messages. End your turn with a final text of at most ten lines: the modules, ids
painted per batch, where the sheets are, the five weakest pictures.
