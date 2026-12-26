# KE art - registration (painter r12-art-b, 2026-12-01)

No registration lines are needed. `art\build_art.py scene_registry()` imports every `art\icons_*.py` and reads its
`ICONS`, so the two story modules are found by name:

- `art\icons_r12_ke.py`  - stories 1-15 of `art_KE.tsv` (and the shared story helpers)
- `art\icons_r12_ke2.py` - stories 16-30 (imports its helpers from `icons_r12_ke.py`: keep those names importable)

Both use the round-11 `@event` decorator (`r11kit.kinds`), so every id is in `r11kit.EVENT_IDS` and renders only in
`PAINT_MODE=event` (256 x 256, wooden frame), exactly like round 11's `icons_r11_ea/eb/ec`.

Checked in Python: the 30 ids of `ICONS` (both modules together) = the 30 ids of `art_KE.tsv`; no id is defined in
any older painter module.

Painter previews (not production): `art\out\r12_ke\` and `art\out\r12_ke2\` (sheets `*_event_N.png`).
