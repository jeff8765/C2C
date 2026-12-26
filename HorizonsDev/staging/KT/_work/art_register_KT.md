# KT art - registration (painter r12-art-b, 2026-12-01)

No registration lines are needed. `art\build_art.py scene_registry()` imports every `art\icons_*.py` and reads its
`ICONS`; the 22 technology icons are in `art\icons_r12_kt.py` (round-11 `@tech` decorator, azure finish, 64 x 64).

Checked in Python: the 22 ids of `ICONS` = the 22 ids of `art_KT.tsv`; no id is defined in any older painter module.

Ground: by era as round 11 (parchment to Renaissance, the graded field Industrial to Nanotech, space from
Transhuman), except three Sol icons that choose theirs: Super-Greenhouse Gases on the Mars surface (`field='mars'`, the
orange sky the request asks for), Soil Genesis on the plain dark field (`field='field'`).

**No thread seal.** Round 11's tech icons carry a small seal of their thread (`r11kit.THREADS`, 30 codes); the
Earthworks thread has no code there, and painters do not edit the kit. If the coordinator wants the seal on these 22,
the kit needs one new `THREADS` entry (code, colour, glyph - a sluice gate or a wave would suit) and the module's
decorators a `thread='<code>'` argument; nothing else changes.

Painter previews (not production): `art\out\r12_kt\r12_kt_icon_1.png`, `_2.png`.
