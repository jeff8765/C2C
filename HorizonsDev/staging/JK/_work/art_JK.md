# JK - the History button picture (painter r12-art-c, 2026-12-01)

Delivered: ONE picture, scene id `hz_history_button` in `HZ\art\icons_r12_jk.py` (rendered and looked at:
`HZ\art\out\r12_jk\icon\hz_history_button.png`, preview on the HUD disc beside the live HUD icons at 28 px:
`HZ\art\out\r12_jk\r12_jk_hud.png`).

- Game file once packed: `Art/Interface/Buttons/Horizons/hz_history_button.dds` (the pack's icon folder, `PIC_FOLDER`
  of build_art.py; 64 x 64, A8R8G8B8).
- An open book (cream pages, dark red binding), a red ribbon from the spine, a white quill. NO frame: unlike every other
  pack icon it is a TRANSPARENT-ground object like the live HUD icons (`Resource\GUI\HUD_icons_0.tga`), because
  `HzHistory.createButton` draws it with `Button_HUDSmall_Style`, i.e. on the round parchment disc of
  `Resource\Civ4\HUD\HUD_button.tga` (C2CTheme_HUD.thm line 421). The scene returns a canvas whose `render()` gives
  RGBA with alpha (the object fills 80 percent of the square, as the live icons do). `build_art.py` keeps alpha for
  icons (`_render` saves the RGBA png; `pack` writes `ddsio.save_a8r8g8b8` from RGBA), so no tool change is needed for
  the alpha - only for picking the id up.

For the tools agent / JK owner (not done by me - not my files):
1. The art build needs a request row for JK, e.g. a new `staging\JK\art_JK.tsv`:
   `id	kind	subject	brief` / `hz_history_button	icon	History screen main-interface button	open book with ribbon and quill, transparent ground (HUD style)`.
2. The art define the module looks up (`HzHistory._buttonArt`, `INTERFACE_HZ_HISTORY_BUTTON`), as an interface art
   info in a pack art-define file:
   `<InterfaceArtInfo><Type>INTERFACE_HZ_HISTORY_BUTTON</Type><Path>Art/Interface/Buttons/Horizons/hz_history_button.dds</Path></InterfaceArtInfo>`
   (UNVERIFIED that a module file may add InterfaceArtInfos - if not, the Python can use the path directly).
3. Game test: the button shows the book on the disc, rollover brightens it (style), no dark box around it (alpha).
