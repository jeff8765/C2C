| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-8 state | PASS | 4277 of 4277 files identical |
| A1 install round 9 | PASS | exit 0; installed 584 files; round-8 files archived first: 6 |
| A2 check --deep | PASS | exit 0; files: 4602  {'same': 4602}; generation generation installed: r8; final/ carries: r8; round 9: final/ carries 15 batches (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK); installed 15 (BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK); round-8 state ar |
| A2b the Python patches, once each | PASS | CvRandomEventInterface.py: 1 firmament block(s), blocks in order crescendo firmament tapestry atlas; HzTapestry.py: 2 firmament and 3 crescendo insertion(s); HzFirmament.py present |
| A3 install again | PASS | exit 0; installed 0 files; Python files after the second install byte-identical to the first |
| A4 what changed against round 8 | PASS | added 585, removed 0, changed 7: Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Bonus.xml, Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Building.xml, Assets/Modules/Horizons/Horizons_CIV4ArtDefines_Movie.xml, Assets/Python/Contrib/HzTapestry.py, Assets/Python/EntryPoints/CvRandomEventInterface.py, Assets/res/Fonts/GameFont.tga, Assets/res/Fonts/GameFont_75.tga |
| A5 remove every round-9 batch = round-8 state | PASS | exit 0; removed 39 files of batches; 4277 of 4277 files identical; 6 archived round-8 files put back; save note printed |
