# Round 7 "Tapestry" - brief for the glyph artist (17 font symbols for the new map resources)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

Every map resource of the game has a tiny picture in the game font (shown in the city screen's resource list, in
trade screens, in help lines such as "+1 health from (symbol)"). Round 7 adds 17 resources (batch TR); they get
the 17 empty cells 233-249 of the two font textures. You draw those 17 symbols.

## Read first

1. `HZ\content\r7\AGENT_RULES_R7.md` (hard rules).
2. `HZ\content\r7\ENGINE_FACTS_R7_BONUS.md` section 3.2 (the glyph: cell sizes 20 x 20 in `GameFont.tga` and
   16 x 16 in `GameFont_75.tga`, where the cells are, what must not be touched).
3. `HZ\content\r7\bonus_probe\font_cells.py`, the sheets in `bonus_probe\font\` (the live glyph cells of both
   textures - LOOK at them magnified with the Read tool: how the live resource symbols are drawn, how many
   colours, how much of the cell they fill, their dark outline or lack of one, how they sit on a transparent
   background) and `bonus_probe\font_patch.py` (the patch tool and its `--selftest`).
4. The contract of the installer: `HZ\tools\core_units.py`, the docstring point 2 (lines 27-38) and
   `painted_glyph()` - it takes `HZ\art\prod\glyph\hz_glyph_<name>.png` (square RGBA, transparent background; give
   it exactly 20 x 20) and the optional `hz_glyph_<name>_16.png` (exactly 16 x 16).
5. `HZ\staging\TR\glyphs_TR.tsv` (resource, cell index, what the symbol shows) and the 17 rows of kind `glyph` in
   `HZ\staging\TR\art_TR.tsv`; the resources' texts in
   `HZ\staging\TR\XML\GameText\Modules\Horizons\Horizons_TR_CIV4GameText.xml` for what each thing is.

## The task

* One module `HZ\art\glyphs_r7.py` that draws all 17 symbols by code and writes, for each,
  `HZ\art\prod\glyph\hz_glyph_<name>.png` (20 x 20) and `hz_glyph_<name>_16.png` (16 x 16). Draw each size for
  itself (a reduced 20 px picture turns to mud at 16: fewer details, the same idea) - supersample and reduce if
  you like, then correct the pixels that matter by hand in the code.
* In the manner of the live resource symbols, so that the new ones look at home beside wheat, fish and gems:
  same fill of the cell, same weight of outline, clear flat colours, light from the upper left if the live ones
  have it. Every symbol must stay inside its cell (do not touch the outermost pixel row or column if the live
  ones keep it free), must read on the game's DARK panels (most text is shown on dark brown or black) and also on
  the light parchment of the pedia, and must be told apart at a glance from the 232 live symbols and from the
  other 16 (lapis / opals / malachite are three gem stones: make their shape and colour differ strongly; oysters
  must not look like the live clam or pearls; sturgeon not like the live fish).
* No letters, no digits.
* Proof sheets (write them to `HZ\art\out\r7_glyphs\`): (a) all 17 at real size in one row on a dark panel
  colour and on a light one, in both sizes, with a row of about 20 live symbols above them for comparison; (b) the
  same magnified 8 times; (c) the two patched textures built in a scratch folder with
  `python bonus_probe\font_patch.py <scratch dir> 233=<20px>,<16px> ...` (never into `Assets`), with the bonus
  rows cut out and magnified, to prove that the tool accepts your files and that nothing outside the 17 cells
  changed. Look at every sheet with the Read tool and iterate at least twice.

Change nothing outside `HZ\art\glyphs_r7.py`, `HZ\art\prod\glyph\` and `HZ\art\out\r7_glyphs\`. Do not start the
game. Final message: the files, the sheet paths, the three symbols you are least satisfied with. Keep it compact.
