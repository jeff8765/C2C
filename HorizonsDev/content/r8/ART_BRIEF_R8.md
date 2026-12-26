# Round 8 "Crescendo" - brief for a painter

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`. Your batches and your module name are in your task.

You paint the pictures of your batches with the pack's procedural painter (Python + numpy + Pillow: one scene
function per picture). Nothing is drawn by hand and nothing is downloaded: every picture is original, made from
shapes, light and colour in code.

Read, in this order:

1. `HZ\content\r8\AGENT_RULES_R8.md` (hard rules; rule 8 about long jobs matters for rendering);
2. `HZ\art\ART_GUIDE.md` (the painter, the kit, coordinates, the style rules - and its instruction to read
   `kit_test.py` / `extra_test.py` and look at the example sheets first);
3. `HZ\art\ROUND8_ART.md` (this round: kinds of picture and their finish, rendering rules) and `HZ\art\ROUND7_ART.md`,
   `HZ\art\ROUND3_ART.md` (contact sheets and review rounds);
4. two existing scene modules as models of good work: `HZ\art\icons_r6_outbound.py` (wonders: icon + splash) and
   `HZ\art\icons_r4_qa.py` (event pictures with people in them); for units look at a round-2 unit module
   (`HZ\art\icons_*ua*.py` or similar - find it);
5. your request tables `HZ\staging\<B>\art_<B>.tsv` (columns `id, kind, subject, brief`): every row of kind `icon`,
   `splash`, `event` or `promo` is yours (rows of kind `glyph`, `reskin` or `model` are not; rows whose subject or
   brief starts with `=` are aliases). An id with both an `icon` and a `splash` row is ONE scene function, rendered
   in two modes. For what a thing IS, read its text in the batch's
   `HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml`.

Write ONE module `HZ\art\icons_r8_<name>.py`. Do not edit any other file in `HZ\art` and nothing outside it. Review
with the contact sheets and the Read tool in at least two rounds: fix whatever is unclear, cropped by the frame,
hidden by the badge, too dark, or too similar to a neighbour. Real buildings, machines, animals and instruments must
be recognisable as themselves. Do not spawn agents.

Do the whole task in ONE turn (usage is scarce): two review rounds at most, the second only for pictures that
failed the first look. At hand-back the ids of your module's `ICONS` and of your request tables must match exactly
(none missing, none extra) - check it with a few lines of Python and say the counts.

Hand-back (changed 2026-11-15): do NOT send a message to `main`. END YOUR TURN with your hand-back as your final
text, at most 10 lines: the module path; how many scenes of each kind are rendered (and any that are not, with the
reason); the paths of your final contact sheets; the pictures you are least satisfied with.
