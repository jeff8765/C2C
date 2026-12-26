# Round 9 "Firmament": one bench run per key (bench owner r9-bench).  Start it in the background and watch it with
#   python waitrun.py <run name> --max 500
# The run names and what each run tests are listed in HorizonsDev\bench\FIRMAMENT_TESTS.md.  Every run starts only
# when bench.py status is clean and no Civ4BeyondSword.exe runs (checked by the caller before each start).
param([Parameter(Mandatory = $true)][string]$Run)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$S = "$B\scenarios"
$R = $PSScriptRoot
if (-not (Test-Path -LiteralPath "$R\runs")) { New-Item -ItemType Directory -Force -Path "$R\runs" | Out-Null }
# copies of the player's save for Stage 4: bench\r9saves, handed to the game by its 8.3 short path; never the original
$SRC = '82A6A09CFA19C84E'       # sha256 (first 16) of "jeffr March 21, AD-0895" (turn 3310)
$ORIG = "$env:USERPROFILE\OneDrive\Documents\My Games\Beyond the Sword\Saves\single\jeffr March 21, AD-0895.CivBeyondSwordSave"
if (-not (Test-Path -LiteralPath "$B\r9saves")) { New-Item -ItemType Directory -Force -Path "$B\r9saves" | Out-Null }
$V = (New-Object -ComObject Scripting.FileSystemObject).GetFolder("$B\r9saves").ShortPath
function Fresh([string]$n) {
    $p = "$V\p_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $ORIG -Destination $p -Force
    $h = (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.Substring(0, 16)
    if ($h -ne $SRC) { throw "the copy $p is not the player's save ($h)" }
    return $p
}
Set-Location $B
switch ($Run) {
    # ==== Stage 1 (test stage of round 9; engine rebuilt7g)
    # baseline: the round-8 game without the stage, a plain new Sol Duel game (resmgr.log / xml.log baseline, as r8 DIAG1)
    'B0' { python -u bench.py run r9b_load turns=3 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL *> "$R\runs\r9b_load.out" }
    # 1.1 load, counts, types, texts, art, resources, improvements, workers, BA, BK (needs bench\out\r9s1_ref\kinds_expected.tsv)
    'S1C' { python -u bench.py run r9s1_check turns=5 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_check.py" "ctl:scn_ref=$B\out\r9s1_ref" *> "$R\runs\r9s1_check.out" }
    'S1C2' { python -u bench.py run r9s1_check2 turns=5 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_check.py" "ctl:scn_ref=$B\out\r9s1_ref" *> "$R\runs\r9s1_check2.out" }
    # 1.2 every round-9 building (the round-7 sweep with round 9's lists) + charters, queue, goods, partners, ships, properties, BR6
    'S1B' { python -u bench.py run r9s1_bld turns=10 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_buildings.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9s1_bld.out" }
    'S1B2' { python -u bench.py run r9s1_bld2 turns=10 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_buildings.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9s1_bld2.out" }
    'S1B3' { python -u bench.py run r9s1_bld3 turns=10 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_buildings.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9s1_bld3.out" }
    # 1.3 the catalogue's help dump (hook dump + firmament_dump.py), files in bench\out\r9_dump
    'DUMP9' { New-Item -ItemType Directory -Force -Path "$B\out\r9_dump" | Out-Null; python -u bench.py run dump9 turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:dump=$B\out\r9_dump\help_dump_r9.tsv" "ctl:scenario=$S\firmament_dump.py" "ctl:scn_more=$B\out\r9_dump\help_dump_more_r9.tsv" *> "$R\runs\dump9.out" }
    # ==== Stage 2: the megacity before and after, era ceilings, Academy line, Venus Spin Works
    'S2M' { python -u bench.py run r9s2_mega turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9s2_mega.out" }
    'S2M2' { python -u bench.py run r9s2_mega2 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9s2_mega2.out" }
    'S2M3' { python -u bench.py run r9s2_mega3 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9s2_mega3.out" }
    'S2E1' { python -u bench.py run r9s2_era1 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=era1 *> "$R\runs\r9s2_era1.out" }
    'S2E2' { python -u bench.py run r9s2_era2 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=era2 *> "$R\runs\r9s2_era2.out" }
    'S2E3' { python -u bench.py run r9s2_era3 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=era3 *> "$R\runs\r9s2_era3.out" }
    'S2E4' { python -u bench.py run r9s2_era4 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=era4 *> "$R\runs\r9s2_era4.out" }
    'S2C' { python -u bench.py run r9s2_cis turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=cis *> "$R\runs\r9s2_cis.out" }
    'S2S' { python -u bench.py run r9s2_sol turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=sol *> "$R\runs\r9s2_sol.out" }
    'S2R1' { python -u bench.py run r9s2_r3era1 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=r3era1 *> "$R\runs\r9s2_r3era1.out" }
    'S2R2' { python -u bench.py run r9s2_r3era2 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=r3era2 *> "$R\runs\r9s2_r3era2.out" }
    'S2R3' { python -u bench.py run r9s2_r3era3 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=r3era3 *> "$R\runs\r9s2_r3era3.out" }
    'S2R4' { python -u bench.py run r9s2_r3era4 turns=4 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_mega.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_mode=r3era4 *> "$R\runs\r9s2_r3era4.out" }
    # ==== Stage 3: new Sol maps (Duel / Standard, seeds 1-3), the survey on a new map, glyph widths, workers, BR buildings, goods over routes
    'S3D1' { python -u bench.py run r9s3_d1 turns=14 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=1 syncrandseed=1 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=1 ctl:scn_turns=12 *> "$R\runs\r9s3_d1.out" }
    'S3D2' { python -u bench.py run r9s3_d2 turns=8 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=2 syncrandseed=2 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=0 ctl:scn_turns=6 *> "$R\runs\r9s3_d2.out" }
    'S3D3' { python -u bench.py run r9s3_d3 turns=8 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=3 syncrandseed=3 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=0 ctl:scn_turns=6 *> "$R\runs\r9s3_d3.out" }
    'S3S1' { python -u bench.py run r9s3_s1 turns=8 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD maprandseed=1 syncrandseed=1 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=0 ctl:scn_turns=6 *> "$R\runs\r9s3_s1.out" }
    'S3S2' { python -u bench.py run r9s3_s2 turns=8 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD maprandseed=2 syncrandseed=2 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=0 ctl:scn_turns=6 *> "$R\runs\r9s3_s2.out" }
    'S3S3' { python -u bench.py run r9s3_s3 turns=8 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD maprandseed=3 syncrandseed=3 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=0 ctl:scn_turns=6 *> "$R\runs\r9s3_s3.out" }
    'S3D1B' { python -u bench.py run r9s3_d1b turns=14 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=1 syncrandseed=1 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=1 ctl:scn_turns=12 *> "$R\runs\r9s3_d1b.out" }
    'S3D1C' { python -u bench.py run r9s3_d1c turns=14 timeout=5400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=1 syncrandseed=1 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_work=1 ctl:scn_turns=12 *> "$R\runs\r9s3_d1c.out" }
    # Stage 3 baselines, the round-8 game WITHOUT the stage, the same seeds: map resources and glyph widths only
    'S3BD1' { python -u bench.py run r9b3_d1 turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=1 syncrandseed=1 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_base=1 *> "$R\runs\r9b3_d1.out" }
    'S3BD2' { python -u bench.py run r9b3_d2 turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=2 syncrandseed=2 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_base=1 *> "$R\runs\r9b3_d2.out" }
    'S3BD3' { python -u bench.py run r9b3_d3 turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=3 syncrandseed=3 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_base=1 *> "$R\runs\r9b3_d3.out" }
    'S3BS1' { python -u bench.py run r9b3_s1 turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD maprandseed=1 syncrandseed=1 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_base=1 *> "$R\runs\r9b3_s1.out" }
    'S3BS2' { python -u bench.py run r9b3_s2 turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD maprandseed=2 syncrandseed=2 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_base=1 *> "$R\runs\r9b3_s2.out" }
    'S3BS3' { python -u bench.py run r9b3_s3 turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD maprandseed=3 syncrandseed=3 "ctl:scenario=$S\firmament_map.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_base=1 *> "$R\runs\r9b3_s3.out" }
    # after the removal: the same plain new game again (the round-8 baseline game starts as before)
    'B1' { python -u bench.py run r9b_after turns=3 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL *> "$R\runs\r9b_after.out" }
    'B2' { python -u bench.py run r9b_after2 turns=3 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL *> "$R\runs\r9b_after2.out" }
    # ==== Stage 4: the player's save (fresh copies; player 0 on AI autoplay unless said otherwise)
    'S4FP8' { python -u ab.py r9s4_fp8 (Fresh 'fp8') ctl:fingerprint=2 "stop=^FP t\d+ player=0 " maxwait=3600 *> "$R\runs\r9s4_fp8.out" }
    'S4FP9' { python -u ab.py r9s4_fp9 (Fresh 'fp9') ctl:fingerprint=2 "stop=^FP t\d+ player=0 " maxwait=3600 *> "$R\runs\r9s4_fp9.out" }
    'S4T8A' { python -u ab.py r9s4_t8a (Fresh 't8a') maxwait=3600 *> "$R\runs\r9s4_t8a.out" }
    'S4T9A' { python -u ab.py r9s4_t9a (Fresh 't9a') maxwait=3600 *> "$R\runs\r9s4_t9a.out" }
    'S4T8B' { python -u ab.py r9s4_t8b (Fresh 't8b') maxwait=3600 *> "$R\runs\r9s4_t8b.out" }
    'S4T9B' { python -u ab.py r9s4_t9b (Fresh 't9b') maxwait=3600 *> "$R\runs\r9s4_t9b.out" }
    'S4POP8' { python -u ab.py r9s4_pop8 (Fresh 'pop8') ctl:killhuman=0 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=popups ctl:scn_wait=15 "ctl:scn_savefile=$V\pop8.CivBeyondSwordSave" "stop=^R8 SAVE DONE" maxwait=5400 *> "$R\runs\r9s4_pop8.out" }
    'S4POP9' { python -u ab.py r9s4_pop9 (Fresh 'pop9') ctl:killhuman=0 "ctl:scenario=$S\crescendo_save.py" ctl:scn_mode=popups ctl:scn_wait=15 "ctl:scn_savefile=$V\pop9.CivBeyondSwordSave" "stop=^R8 SAVE DONE" maxwait=5400 *> "$R\runs\r9s4_pop9.out" }
    'S4R71' { python -u ab.py r9s4_r71 (Fresh 'r71') turns=13 ctl:killhuman=auto "ctl:scenario=$S\firmament_save.py" ctl:scn_mode=survey ctl:scn_r7=1 ctl:scn_goods=1 ctl:scn_turns=10 ctl:scn_every=5 "ctl:scn_lists=$S\r9_lists.tsv" "stop=^R9 SAVE DONE" maxwait=14400 *> "$R\runs\r9s4_r71.out" }
    'S4R72S' { python -u ab.py r9s4_r72s (Fresh 'r72s') turns=8 ctl:killhuman=auto "ctl:scenario=$S\firmament_save.py" ctl:scn_mode=survey ctl:scn_r7=2 ctl:scn_turns=6 ctl:scn_savek=3 "ctl:scn_savefile=$V\r72s_out.CivBeyondSwordSave" "ctl:scn_lists=$S\r9_lists.tsv" "stop=^R9 SAVE DONE" maxwait=10800 *> "$R\runs\r9s4_r72s.out" }
    'S4P5' { Copy-Item -LiteralPath "$V\r72s_out.CivBeyondSwordSave" -Destination "$V\p5_in.CivBeyondSwordSave" -Force; python -u ab.py r9s4_p5 "$V\p5_in.CivBeyondSwordSave" "ctl:scenario=$S\firmament_save.py" ctl:scn_mode=reload "ctl:scn_ref=$B\out\r9s4_r72s\br_after.tsv" "ctl:scn_lists=$S\r9_lists.tsv" ctl:killhuman=0 "stop=^R9 SAVE DONE" maxwait=3600 *> "$R\runs\r9s4_p5.out" }
    'S4AUTO' { python -u ab.py r9s4_auto (Fresh 'auto') turns=55 ctl:killhuman=auto "ctl:scenario=$S\firmament_save.py" ctl:scn_mode=survey ctl:scn_r7=2 ctl:scn_turns=52 ctl:scn_every=10 "ctl:scn_lists=$S\r9_lists.tsv" "stop=^R9 SAVE DONE" maxwait=36000 *> "$R\runs\r9s4_auto.out" }
    # ==== Stage 5: an AI game, C2C_Sol Standard, Nanotech start, one habitat per civilization at turn 0, 100 turns; baseline (round 8) and round 9
    'S5B' { python -u bench.py run r9s5_base turns=104 timeout=21600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_TRANSHUMAN "ctl:scenario=$S\firmament_ai.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_turns=101 ctl:scn_every=10 ctl:scn_base=1 *> "$R\runs\r9s5_base.out" }
    'S5R9' { python -u bench.py run r9s5_r9 turns=104 timeout=21600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_TRANSHUMAN "ctl:scenario=$S\firmament_ai.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_turns=101 ctl:scn_every=10 ctl:scn_base=0 *> "$R\runs\r9s5_r9.out" }
    'PIC1' { python -u bench.py run r9_pictures turns=50 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\firmament_pictures.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9_pictures.out" }
    'PIC2' { python -u bench.py run r9_pictures2 turns=50 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\firmament_pictures.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9_pictures2.out" }
    'PIC3' { python -u bench.py run r9_pictures3 turns=50 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\firmament_pictures.py" "ctl:scn_lists=$S\r9_lists.tsv" *> "$R\runs\r9_pictures3.out" }
    'PIC4' { python -u bench.py run r9_pictures3 turns=50 timeout=1200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\firmament_pictures.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_only=CENTAUR_PLANETOID,JUPITER_FAMILY_COMET,SCATTERED_DISC_OBJECT *> "$R\runs\r9_pictures3.out" }
    # the BA fix (re-assembly 11:00) on a copy of the player's save: round 7's question answered 'no', round 9 asks the next turn
    'S4FIX' { python -u ab.py r9s4_fix (Fresh 'fix') turns=7 ctl:killhuman=auto "ctl:scenario=$S\firmament_save.py" ctl:scn_mode=survey ctl:scn_r7=2 ctl:scn_turns=4 "ctl:scn_lists=$S\r9_lists.tsv" "stop=^R9 SAVE DONE" maxwait=7200 *> "$R\runs\r9s4_fix.out" }
    'S5D' { python -u bench.py run r9s5_diag turns=46 timeout=7200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_TRANSHUMAN "ctl:scenario=$S\firmament_aidiag.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_turns=500 ctl:scn_every=10 ctl:scn_base=0 ctl:scn_diag=40 *> "$R\runs\r9s5_diag.out" }
    'S5BR' { python -u bench.py run r9s5_br turns=96 timeout=10800 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_TRANSHUMAN "ctl:scenario=$S\firmament_aibr.py" "ctl:scn_lists=$S\r9_lists.tsv" ctl:scn_turns=500 ctl:scn_every=10 ctl:scn_base=0 ctl:scn_br=90 *> "$R\runs\r9s5_br.out" }
    # load proof on the REAL install (2026-11-16 15:01): no test stage
    'LP1' { python -u bench.py run r9lp_check turns=5 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$S\firmament_check.py" "ctl:scn_ref=$B\out\r9s1_ref" *> "$R\runs\r9lp_check.out" }
    'LP2' { python -u ab.py r9lp_save (Fresh 'lp') turns=4 "stop=^P 0 begin \(turn 3\)" maxwait=5400 *> "$R\runs\r9lp_save.out" }
    'LP3' { python -u ab.py r9lp_save2 (Fresh 'lp2') turns=5 ctl:killhuman=auto "ctl:scenario=$S\firmament_save.py" ctl:scn_mode=survey ctl:scn_r7=2 ctl:scn_turns=2 "ctl:scn_lists=$S\r9_lists.tsv" "stop=^R9 SAVE DONE" maxwait=5400 *> "$R\runs\r9lp_save2.out" }
    'LPD' { New-Item -ItemType Directory -Force -Path "$B\out\r9_dump_installed" | Out-Null; python -u bench.py run dump9i turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:dump=$B\out\r9_dump_installed\help_dump_r9.tsv" "ctl:scenario=$S\firmament_dump.py" "ctl:scn_more=$B\out\r9_dump_installed\help_dump_more_r9.tsv" *> "$R\runs\dump9i.out" }
    default { throw "unknown run key $Run" }
}
