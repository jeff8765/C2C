# Round 7 "Tapestry" - brief for a painter

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`. `<B>` = the batch (or batches) named in your task, `<b>` = the same in lower case.

You paint the pictures of batch `<B>` with the pack's procedural painter (Python + numpy + Pillow: one scene
function per picture). Nothing is drawn by hand and nothing is downloaded: every picture is original, made from
shapes, light and colour in code.

Read, in this order:

1. `HZ\content\r7\AGENT_RULES_R7.md` (hard rules; rule 8 about long jobs matters for rendering);
2. `HZ\art\ART_GUIDE.md` (the painter, the kit, coordinates, the style rules - and its instruction to read
   `kit_test.py` / `extra_test.py` and look at the example sheets first);
3. `HZ\art\ROUND7_ART.md` (this round: kinds of picture and their finish - technology emblems `fin(cv, 'azure')`,
   civics `fin(cv, 'copper')`, resources as medallions, wonders icon + splash from ONE scene function ...);
   `HZ\art\ROUND3_ART.md` for contact sheets and review rounds;
4. two existing scene modules as models of good work: `HZ\art\icons_r6_outbound.py` (wonders: icon + splash) and
   `HZ\art\icons_r4_qa.py` (event pictures with people in them);
5. your request table `HZ\staging\<B>\art_<B>.tsv` (columns `id, kind, subject, brief`) - every row of kind `icon`,
   `splash` or `event` is yours (rows of kind `model` or `glyph` are not; rows whose subject or brief starts with
   `=` are aliases made by the tools). An id that has both an `icon` and a `splash` row is ONE scene function,
   rendered in two modes. For what a thing IS, read its text in
   `HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml`.

Write ONE module `HZ\art\icons_r7_<b>.py` with `ICONS = {'<id>': function, ...}` and the usual `run(...)` main block
(as the example modules have it). Do not edit any other file in `HZ\art`. Scene ids are exactly the ids of the
table. Render through your own module (`python icons_r7_<b>.py [ids]`, `PAINT_MODE=splash`, `PAINT_MODE=event` as
ART_GUIDE says) - the round-7 packing tool is still being written, your pictures are packed later from your module.
Render ALL scenes of one mode in ONE command (Python start-up costs one to three minutes here and many painters
render at the same time; a batch may take ten minutes or more - start it in the background and stay in a
foreground wait loop until the sheet file appears). Review with the contact sheets and the Read tool in at least
two rounds: fix whatever is unclear, cropped by the frame, hidden by the badge, too dark, or too similar to a
neighbour. Real buildings, machines and instruments must be recognisable as themselves.

No text, letters or digits in any picture; no flags of present-day nations; no logos; no likeness of a living
person.

Final message: the module path; how many scenes of each kind are rendered (and any that are not, with the
reason); the paths of your final contact sheets; the pictures you are least satisfied with. Keep it compact.
