| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-8 state | PASS | 4277 of 4277 files identical |
| A1 install round 9 | PASS | exit 0; installed 584 files; round-8 files archived first: 6 |
| A2 check --deep | PASS | exit 0; files: 4602  {'same': 4602}; generation generation installed: r8; final/ carries: r8; round 9: final/ carries 15 batches (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK); installed 15 (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK); round-8 state ar |
| A2b the Python patches, once each | PASS | CvRandomEventInterface.py: 1 firmament block(s), blocks in order crescendo firmament tapestry atlas; HzTapestry.py: 2 firmament and 3 crescendo insertion(s); HzFirmament.py present |
| A3 install again | PASS | exit 0; installed 0 files; Python files after the second install byte-identical to the first |
| A4 what changed against round 8 | PASS | added 585, removed 0, changed 7: Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Bonus.xml, Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml, Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Movie.xml, Assets/Python/Contrib/HzTapestry.py, Assets/Python/EntryPoints/CvRandomEventInterface.py, Assets/res/Fonts/GameFont.tga, Assets/res/Fonts/GameFont_75.tga |
| A5 remove every round-9 batch = round-8 state | PASS | exit 0; removed 39 files of batches; 4277 of 4277 files identical; 6 archived round-8 files put back; save note printed |
| D1 remove round-8 batch KY while round 9 is installed | PASS | exit 1; remove REFUSED: round 9 is installed (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK) - remove round 9 first: |
| D1b remove round-7 batch TX while round 9 (BA) is installed | PASS | exit 1; remove REFUSED: round 9 is installed (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK) - remove round 9 first: |
| D2 state unchanged after the refusals | PASS | 4862 of 4862 files identical |
| D3 remove BR alone: fonts = the round-8 textures, only BR goes | PASS | exit 0; fonts = round 8; removed 86, changed 3 (Horizons_CIV4ArtDefines_Building.xml, GameFont.tga, GameFont_75.tga), added 0 |
| D4 then the rest of round 9 = round-8 state | PASS | exit 0; 4277 of 4277 files identical |
| B1 install killed after 10 files; install again completes | PASS | kill exit 9; check exit 0; install again exit 0 |
| B2 removal killed after 3 files went; remove again = round-8 state | PASS | kill exit 9; check exit 0; remove again exit 0; 4277 of 4277 files identical |
| U1 uninstall from round 9 | PASS | exit 0; 0 originals restored differently []; 0 pack files / backups / archives left []; saves note printed |
