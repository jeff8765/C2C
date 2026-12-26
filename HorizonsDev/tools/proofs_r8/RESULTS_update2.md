| proof | result | detail |
|---|---|---|
| U0 the sandbox is the installed state the kept final gave (fingerprint_after_update_r8.json) | PASS | 4277 of 4277 files identical (705 by sha256, 3572 by size + time) |
| U1 install the update | PASS | install exit 0; check --deep exit 0 (files: 4024  {'same': 4024}  (every file compared byte for b); added 0 (final's new: 0), changed 7: hz_impr_boreal_woodland.dds, hz_impr_boreal_woodland.nif, hz_impr_salt_pans.dds, hz_impr_salt_pans.nif, hz_impr_tundra_meadow.dds, hz_impr_tundra_meadow.nif, hz_irish_elk_antlers.dds; removed 0 |
| U2 take the update back (HZ_FINAL_ROOT=final_r8_2109; install) | PASS | install exit 0 (pruned 0 stale files from the pack's own folders); check --deep exit 0 (files: 4024  {'same': 4024}  (every file); against U0: 4295 of 4295 files identical; folders of the update left: 0 [] |
| U3 the update again | PASS | install exit 0; against U1: 4295 of 4295 files identical |
| U4 remove every round-8 batch = round 7 (fingerprint_before_install_r8.json) | PASS | remove exit 0; 2562 of 2562 files identical (503 by sha256, 2059 by size + time, 2059 of these also byte for byte with U0); folders of the update left: 0 []; round-7 archive left: False; journal left: False |
