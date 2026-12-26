# Round 14 "Cavalcade" - brief for a painter

The pack's pictures are PAINTED BY CODE: Python scene descriptions with the pack's painting kit, rendered,
looked at on contact sheets, improved. `HZ` = `<mod>\HorizonsDev`, `R14` = `HZ\content\r14`.

## Read first

`R14\AGENT_RULES_R14.md` (binding; with the one exception below you are read-only outside `R14`);
`R14\DECISIONS_R14.md`; `HZ\content\r11\ART_BRIEF_R11.md` - ALL of it (the kit's vocabulary, the per-kind rules,
id and file conventions, sizes, the review method on contact sheets, the commands: your full method, binding
where this page does not say otherwise); `HZ\content\r11\THREAD_PAINTER_BRIEF_R11.md` ("The bar" and "Method"
apply to every round-14 painter); `HZ\content\r11\ART_FIXLIST_R11.md` (the kit's known bugs to work round);
`HZ\art\ART_GUIDE.md`. Look at finished sheets with the Read tool - they are the standard:
`HZ\art\out\r11_ph\r11_ph_icon_1.png`, one sheet each of `HZ\art\out\r13_fd\` and `HZ\art\out\r13_ya\` (the newest
work; `HZ\art\icons_r13_fd.py` and `icons_r13_ya.py` are the newest module form).

## Where you may write (the exception to rule 1)

ONE module per batch `HZ\art\icons_r14_<b>.py` and its output folder `HZ\art\out\r14_<b>\` - new files only.
Never edit a kit, another painter's module or `build_art.py`; never run `build_art.py promote`, `pack` or
anything that writes to `HZ\art\prod`, `HZ\staging`, `HZ\final` or the game (round 13 is still being installed
from them). If the render command of the art brief needs `build_art.py` to know your batch, do not change it:
render through the kit's own render / sheet functions from a small driver of your own
(`HZ\art\out\r14_<b>\render_<b>.py`), writing masters in the sizes and folder layout the art brief gives
(`out\r14_<b>\icon\`, `splash\`), so that the tools can promote them later.

## Inputs

Per batch `<B>`: its art request table - `R14\staging\<B>\_work\art_<B>.tsv`, or `R14\staging\<B>\art_<B>.tsv`
where an author put it there (`id kind subject brief`); the batch's `notes_<B>.md` and, where it exists, its
review file `_work\review_<B>.md` (items may have been renamed or dropped: the table as it stands now is the
truth; re-read it before your second pass). Where a brief is thin, fetch a reference page yourself (curl) for
the thing's real APPEARANCE - shape, materials, colours, setting. No helper agents.

## The bar (in addition to round 11's)

- A World Wonder and a capstone is drawn as ITSELF; its icon and splash come from ONE scene description.
- A proposal or study is drawn as its published design shows it, soberly.
- Technology icons: one clear object or diagram of the craft, readable at 64 px; no text.
- Civic icons: an emblem of the institution (a ballot urn, a ledger, a gate), no persons' likenesses.
- No text, flags of living states, logos or living likenesses; NEVER a plain red cross or red crescent on a
  white ground; weapons as objects; living faiths and peoples with respect - architecture and landscape.

## Method

Batch by batch: first pass of all its pictures, render, LOOK at every sheet, list what reads badly, second
pass; then the next batch. Write `HZ\art\out\r14_<b>\WEAK.md` (the pictures you are least happy with and why).
Check free disk space before rendering (stop below 5 GB). Other painters render at the same time and the kit's
imports take minutes: stay in a foreground wait loop (commands of at most 9 minutes), never wait for a
background notice. Do not send messages. End your turn with a final text of at most ten lines: the modules, ids
painted per batch, where the sheets are, the five weakest pictures.
