# Round 13 patch 13.1 - hand-over from `caveman2cosmos-d6` (2026-12-06 about 11:00), for `r14-tools`

The five files are in `HZ\staging` now and frozen (round 13 changes nothing under `staging`, `final` or `tools`
until this install is done).

| # | staged file | full sha1 | live path it replaces | live sha1 before |
|---|---|---|---|---|
| 1 | `staging\DT\Python\Contrib\HzDeepTime.py` | 1862100bcc924c940b3b768e69fb6616000519bc | `Assets\Python\Contrib\HzDeepTime.py` | eb2f03bfc0f3 |
| 2 | `staging\DT\Python\Contrib\HzDeepTimeData.py` | 80d67a52695949d1c0b1f31f47a55268040a1c62 | `Assets\Python\Contrib\HzDeepTimeData.py` | c9a5a9cb2995 |
| 3 | `staging\DT\XML\GameText\Modules\Horizons\Horizons_DT_CIV4GameText.xml` | 6c8c87a0c9b18625d9e74f5fe5599cb1d70fa6a6 | `Assets\XML\GameText\Modules\Horizons\Horizons_DT_CIV4GameText.xml` | b12f1c8272ab |
| 4 | `staging\WA\Modules\Horizons\Horizons_WA_CIV4UnitInfos.xml` | e5ffbdbf6bac2a8170235d77d5fd38a7e4800fb9 | `Assets\Modules\Horizons\Horizons_WA_CIV4UnitInfos.xml` | ccd6ef78159f |
| 5 | `staging\DM\Python\Contrib\HzDeepTimeRules.py` | f629e620f8ee1bac1dd3bc9adf1defe278d90aeb | `Assets\Python\Contrib\HzDeepTimeRules.py` | 1f6cf5f34d14 |

Expected fingerprint: exactly these 5 live files changed, 0 added, 0 removed. No type added or removed, no save
change. Reason: decision 38 (with additions g, h) at the end of `content\r13\DECISIONS_R13.md`; details under
"Patch 13.1" in `staging\DT\_work\notes_DT.md` and `mapfix\v4\CHANGES.md`. Round 13's tests: `test_dt.py` 0 of
518 failed (Python 3.11) / 0 of 515 (2.4.1); `validate_r13` on `staging\DT` 0 errors.

From round 13:
- (a) The assembly re-runs generators: `gen_dt.py` and `gen_wa.py` are already patched and their other outputs
  are byte-identical to the installed copies, so no other DT / WA file should move. If the assembly prints a
  "changed DURING" line for DT, WA or DM: STOP and report (the coordinator tells round 13).
- (b) The map script `C2C_Sol.py` is NOT part of the patch (unchanged, fef746fb37a0).
- (c) `HzDeepTime` registers its World tab as before (`HzHistory.registerTab(2, "HzHistTabWorld", ...)`).

Round 14 changed none of these five files (its install: 881 added, 6 changed = 3 planned merge files, core
`CIV4TechInfos.xml`, `HzAtlas.py` / `HzTapestry.py` same bytes).
