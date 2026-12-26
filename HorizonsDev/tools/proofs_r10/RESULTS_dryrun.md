| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-9 state | PASS | 4865 of 4865 files identical |
| A1 install round 10 | PASS | exit 0; installed 72 files; round-9 files archived first: 1; DLL now rebuilt8-rc1 |
| A2 check --deep | PASS | exit 0; files: 4673  {'same': 4673}; round 10: final/ carries 8 batches (GX GW GS GL GO GE GU GK); installed 8 (GX GW GS GL GO GE GU GK); round-9 state archive: 1 files in C:/Users/jeffr/; engine unit: in use rebuilt8-rc1 (sha1 b6d48e32b9b9); record before round 10 rebuilt7g, round 10 uses rebuilt8-rc1 (C:/Users/jeffr/AppData/Local/Temp/ |
| A2b the core files, each change once | PASS | schema blocks 2; option x1, last True, index 95; plot-art file generated True; GU text blocks 3; Python lines 11 |
| A2c Python 2.4.1 (the game's python24.dll) compiles the installed Python files | PASS | CvGameUtils.py (514 lines, 1 round-10 lines); CvRandomEventInterface.py (7333 lines, 9 round-10 lines); HzAtlas.py (1215 lines, 1 round-10 lines); HzTapestry.py (1358 lines, 0 round-10 lines); HzFirmament.py (674 lines, 0 round-10 lines) |
| A3 install again | PASS | exit 0; installed 0 files; core files after the second install byte-identical to the first |
| A4 what changed against round 9 | PASS | added 82, removed 0, changed 11: CvGameCoreDLL.dll, CvGameCoreDLL.pdb, HzAtlas.py, CvGameUtils.py, CvRandomEventInterface.py, CIV4PlotLSystem.xml, CIV4GameOptionInfos.xml, Build_CIV4GameText.xml, Global_CIV4GameText.xml, Improvements_CIV4GameText.xml, C2C_CIV4TerrainSchema.xml |
| A5 remove round 10 = round-9 state | PASS | exit 0; 4865 of 4865 files identical; 1 archived round-9 files put back; DLL now rebuilt7g; save note printed |
| D1 remove round-9 batch BR while round 10 is installed | PASS | exit 1; remove REFUSED: round 10 is installed (GX GW GS GL GO GE GU GK) - remove round 10 first: |
| D1b remove GL alone (round 10 content goes as a whole) | PASS | exit 1; remove REFUSED: round 10's content (GX GW GS GL GO GE) goes only as a whole - GX GW GS GO GE GU GK would stay. Remove together: |
| D1c engine use rebuilt7g while round 10 is installed | PASS | exit 1; engine use REFUSED: round 10 is installed (GX GW GS GL GO GE GU GK) and needs a rebuilt8 DLL - remove round 10 first (its removal puts rebuilt7g back). Nothing  |
| D2 state unchanged after the refusals | PASS | 4947 of 4947 files identical |
| D3 remove GK alone: only GK's files go | PASS | exit 0; removed 3 (Horizons_GK_CIV4Hints.xml, Horizons_GK_CIV4NewConceptInfos.xml, Horizons_GK_CIV4GameText.xml), changed 0, added 0 |
| D4 then the rest of round 10 = round-9 state | PASS | exit 0; 4865 of 4865 files identical; DLL now rebuilt7g |
| B1 install killed right after the DLL switch; remove round 10 = round-9 state | PASS | kill exit 9 (DLL then rebuilt8-rc1); check exit 0; remove exit 0; 4865 of 4865 files identical; DLL now rebuilt7g |
| B2 install killed after 10 files; install again completes | PASS | kill exit 9; check exit 0; install again exit 0 |
| B3 removal killed after 3 files; remove again = round-9 state | PASS | kill exit 9; check exit 0; remove again exit 0; 4865 of 4865 files identical |
| B4 removal killed just before the DLL goes back; remove again = round-9 state | PASS | kill exit 9 (DLL then rebuilt8-rc1); remove again exit 0; 4865 of 4865 files identical; DLL now rebuilt7g |
| U1 uninstall from round 10 | PASS | exit 0; 0 originals restored differently []; 0 pack files / backups / archives left []; DLL = rebuilt7g (the round-9 DLL); save note printed |
| G1 install --dll rebuilt7g | PASS | exit 1; install REFUSED: round 10 needs a rebuilt8 DLL, not rebuilt7g (--dll). Nothing was changed.; 4865 of 4865 files identical |
| G2 gather with GX but without GW | PASS | exit 1; gather: round 10 - GX ship only together with GW (not staged). Stage them, or leave round 10 out (--no-r10). |
| T1 test_stage install round 10 --dll rebuilt8-rc1 | PASS | exit 0; test install: 79 files; DLL now rebuilt8-rc1; plot-art file generated from Assets/XML/Buildings/CIV4PlotLSystem.xml (sha256 e18e3b563e17): 1072434 bytes, 45 complemen |
| T1b the core files during the stage | PASS | schema 2, option last True, plot-art generated True, GU 3, Python lines 11 |
| T2 status; integrate.py install refused while a stage is in place | PASS | status exit 0 (engine unit: rebuilt8-rc1 in use (sha1 b6d48e32b9b9); the stage asked for rebuilt8-rc1; before the s); install exit 1 |
| T3 test_stage remove = round-9 state; fingerprint diff | PASS | exit 0; 4865 of 4865 files identical; fingerprint: added 0, removed 0, changed 0, unchanged 4865; DLL now rebuilt7g |
| T4 stage killed after 10 files; remove = round-9 state | PASS | kill exit 9; remove exit 0; 4865 of 4865 files identical |
| T5 stage killed right after the DLL switch; remove = round-9 state | PASS | kill exit 9; remove exit 0; 4865 of 4865 files identical; DLL now rebuilt7g |
