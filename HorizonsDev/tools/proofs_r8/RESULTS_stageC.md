# Stage C proof results (prove_install_r8.py, 2026-11-15 14:35-14:53)

The REAL final\ of the final assembly (14:41), the REAL tools, a sandbox of the round-7 game (HZ_MOD_ROOT).

| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-7 state | PASS | 2562 of 2562 files identical |
| A1 install round 8 | PASS | exit 0; installed 1662 files; core tech file 0caa9f5c -> 9c28ee51 |
| A2 check --deep | PASS | exit 0; files: 3952  {'same': 3952}; generation generation installed: r8; final/ carries: r8; victories VICTORY_HZ_VOYAGE 5, VICTORY_HZ_GARDEN 5, VICTORY_HZ_CONCORD 5, VICTORY_HZ_CHRONICLE 4 |
| A3 install again | PASS | exit 0; installed 0 files |
| A4 what changed against round 7 | PASS | added 1661, removed 0, changed 23: Horizons_AB_CIV4BuildingInfos.xml, Horizons_AO_CIV4BuildingInfos.xml, Horizons_CIV4ArtDefines_Building.xml, Horizons_CIV4ArtDefines_Movie.xml, Horizons_FW_CIV4BuildingInfos.xml, Horizons_HC_CIV4BuildingInfos.xml, Horizons_HN_CIV4BuildingInfos.xml, Horizons_HP_CIV4BuildingInfos.xml, Horizons_HR_CIV4BuildingInfos.xml, Horizons_OH_CIV4BuildingInfos.xml, Horizons_OW_CIV4BuildingInfos.xml, Horizons_TX_CIV4TechInfos.xml, Horizons_UA_CIV4UnitInfos.xml, zDepend_Horizons_TX_CIV4BuildingInfos.xml ... |
| A5 remove every round-8 batch = round-7 state | PASS | exit 0; removed 199 files of batches; 2562 of 2562 files identical; tech unit swapped back |
| D1 remove DV alone | PASS | exit 1; victories: VICTORY_HZ_VOYAGE has no threshold building in the pack - every team would win it at turn 11 (batch DA ships only with DV DG DC DK) |
| D2 remove thread CA alone | PASS | exit 1; Horizons_CA_CIV4GameText.xml carries 28 texts of technologies that stay installed: TXT_KEY_TECH_HZ_BALL_GAMES, TXT_KEY_TECH_HZ_BALL_GAMES_PEDIA, TXT_KEY_TECH_HZ |
| D3 remove DA alone | PASS | exit 1; Horizons_DC_CIV4BuildingInfos.xml refers to 1 Types / Python functions of the removed batches: VICTORY_HZ_CONCORD |
| D4 state unchanged after the refusals | PASS | 4223 of 4223 files identical |
| B1 install killed after 10 files: check | PASS | kill exit 9; check exit 1; HALF STATE (the game loads): the module tech file Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos. |
| B1 install again completes | PASS | exit 0 |
| B2 removal killed after the patch came off and 3 files went; remove again = round-7 state | PASS | kill exit 9; check exit 1 (HALF STATE (the game loads): the module tech file Assets\Mod); remove again exit 0; 2562 of 2562 files identical |
| B3 removal killed after the round-7 module file came back (before its patch); remove again = round-7 state | PASS | kill exit 9; check exit 1 (HALF STATE (the game loads): the module tech file Assets\Mod); remove again exit 0; 2562 of 2562 files identical |
| U1 uninstall from round 8 | PASS | exit 0; 0 originals restored differently []; 0 pack files / backups left []; saves note printed |
