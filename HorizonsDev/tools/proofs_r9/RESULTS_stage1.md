| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-8 state | PASS | 4277 of 4277 files identical |
| A1 install round 9 | PASS | exit 0; installed 539 files; round-8 files archived first: 5 |
| A2 check --deep | PASS | exit 0; files: 4558  {'same': 4558}; generation generation installed: r8; final/ carries: r8; round 9: final/ carries 14 batches (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BK); installed 14 (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BK); round-8 state archive: |
| A3 install again | PASS | exit 0; installed 0 files |
| A4 what changed against round 8 | PASS | added 540, removed 0, changed 5: Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Bonus.xml, Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml, Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Movie.xml, Assets/res/Fonts/GameFont.tga, Assets/res/Fonts/GameFont_75.tga |
| A5 remove every round-9 batch = round-8 state | PASS | exit 0; removed 36 files of batches; 4277 of 4277 files identical; 5 archived round-8 files put back; save note printed |
| D1 remove round-8 batch KY while round 9 is installed | PASS | exit 1; remove REFUSED: round 9 is installed (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BK) - remove round 9 first: |
| D2 state unchanged after the refusal | PASS | 4817 of 4817 files identical |
| D3 remove BR alone: fonts = the round-8 textures, only BR goes | PASS | exit 0; fonts = round 8; removed 47, changed 3 (Horizons_CIV4ArtDefines_Building.xml, GameFont.tga, GameFont_75.tga), added 0 |
| D4 then the rest of round 9 = round-8 state | PASS | exit 0; 4277 of 4277 files identical |
| B1 install killed after 10 files; install again completes | PASS | kill exit 9; check exit 0; install again exit 0 |
| B2 removal killed after 3 files went; remove again = round-8 state | PASS | kill exit 9; check exit 0; remove again exit 0; 4277 of 4277 files identical |
| U1 uninstall from round 9 | PASS | exit 0; 0 originals restored differently []; 0 pack files / backups / archives left []; saves note printed |
