| proof | result | detail |
|---|---|---|
| U0 the sandbox is the 15:46 install (fingerprint_after_install_r8.json) | PASS | 4205 of 4205 files identical (705 by sha256, 3500 by size + time) |
| U1 install the update | PASS | install exit 0; check --deep exit 0 (files: 4024  {'same': 4024}  (every file compared byte for b); added 72 (final's new: 72), changed 5: Horizons_WA_CIV4ArtDefines_Unit.xml, Horizons_WC_CIV4UnitInfos.xml, Horizons_WI_CIV4ArtDefines_Improvement.xml, Horizons_WT_CIV4ArtDefines_Improvement.xml, Horizons_OG_CIV4GameText.xml; removed 0 |
| U2 take the update back (HZ_FINAL_ROOT=kept 15:46 final; install) | PASS | install exit 0 (pruned 72 stale files from the pack's own folders (copies in C:/Users/); check --deep exit 0 (files: 3952  {'same': 3952}  (every file); against U0: 4223 of 4223 files identical; folders of the update left: 0 [] |
| U3 the update again | PASS | install exit 0; against U1: 4295 of 4295 files identical |
| U4 remove every round-8 batch = round 7 (fingerprint_before_install_r8.json) | PASS | remove exit 0; 2562 of 2562 files identical (503 by sha256, 2059 by size + time, 2059 of these also byte for byte with U0); folders of the update left: 0 []; round-7 archive left: False; journal left: False |
