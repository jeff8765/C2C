# Round 11 "Grandeur": one bench run per key (bench owner r11-bench, 2026-11-28).  Start it in the background and
# watch it in the foreground with
#   python waitrun.py <run name> --max 520          (repeat until "driver finished"; never wait for a background notice)
# Run names and what each run tests: HorizonsDev\bench\GRANDEUR_TESTS.md.  Every run starts only when no
# Civ4BeyondSword.exe runs (checked here AND by bench.py) and bench.py status is clean.
# Memory / load times: memwatch11.py watches the bench's OWN game (runs\mem_<run>.txt, SUMMARY lines at the end).
param([Parameter(Mandatory = $true)][string]$Run)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$S = "$B\scenarios"
$R = $PSScriptRoot
if (-not (Test-Path -LiteralPath "$R\runs")) { New-Item -ItemType Directory -Force -Path "$R\runs" | Out-Null }
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { "a game is running - nothing started" | Set-Content "$R\runs\$Run.refused"; throw "a game is running - nothing started" }
# copies of the player's game (SAVE_FRONTIER.md: turn 1500, sha1 301A042B48D1...) in the scratchpad (a path without
# spaces); never the original
$ORIG = "$env:USERPROFILE\OneDrive\Documents\My Games\Beyond the Sword\Saves\single\auto\AutoSave_August 7, BC-8592.CivBeyondSwordSave"
$SRC = '301A042B48D110247B36CBB3716ECCB31ED20A4D'
$V = 'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\cb4473c3-3690-4ff2-91bc-4f570f7faf1c\scratchpad\r11bench\saves'
if (-not (Test-Path -LiteralPath $V)) { New-Item -ItemType Directory -Force -Path $V | Out-Null }
function Fresh([string]$n) {
    $p = "$V\p_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $ORIG -Destination $p -Force
    $h = (Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash
    if ($h -ne $SRC) { throw "the copy $p is not the player's save ($h)" }
    return $p
}
function Watch([string]$name, [int]$max) {
    Start-Process -FilePath python -ArgumentList @('-u', "`"$R\memwatch11.py`"", $name, '--max', "$max", '--every', '2') -WindowStyle Hidden | Out-Null
    # coordinator's rule (phase B): the game window stays behind the player's windows, except in the B6 picture session
    if ($name -notlike 'r11b6*') { Start-Process -FilePath python -ArgumentList @('-u', "`"$R\bgguard.py`"", $name, '--max', "$max") -WindowStyle Hidden | Out-Null }
    Start-Sleep -Seconds 1
}
Set-Location $B
# the player's options string comes from the player's ini (the bench changes only the keys it names); Giant Sol
$GIANT = @('quickstart=1', 'Map=C2C_Sol', 'WorldSize=WORLDSIZE_GIANT', 'SeaLevel=SEALEVEL_VERY_LOW', 'GameSpeed=GAMESPEED_SNAIL')
switch ($Run) {
    # ==== Phase A3: baseline of the game as installed today (rounds 1-10, language ladder v1), no stage
    # A3S1 (run 19:13) had NO WorldSize: its throw-away game was a GIANT new game (the player's ini) - kept as a data point
    'A3S1' { $n = 'r11a3_save1'; Watch $n 1500; python -u bench.py run $n turns=3 timeout=1400 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'a3s1')" ctl:autoplay=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    'A3S2' { $n = 'r11a3_save2'; Watch $n 1500; python -u bench.py run $n turns=3 timeout=1400 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'a3s2')" ctl:autoplay=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    'A3N1' { $n = 'r11a3_giant1'; Watch $n 2400; python -u bench.py run $n turns=3 timeout=2300 @GIANT autorun=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    'A3N2' { $n = 'r11a3_giant2'; Watch $n 2400; python -u bench.py run $n turns=3 timeout=2300 @GIANT autorun=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    # ==== Phase B1 (stage on): the same four runs, names r11b1_*
    'B1S1' { $n = 'r11b1_save1'; Watch $n 1800; python -u bench.py run $n turns=3 timeout=1700 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b1s1')" ctl:autoplay=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    'B1S2' { $n = 'r11b1_save2'; Watch $n 1800; python -u bench.py run $n turns=3 timeout=1700 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b1s2')" ctl:autoplay=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    'B1N1' { $n = 'r11b1_giant1'; Watch $n 2400; python -u bench.py run $n turns=3 timeout=2300 @GIANT autorun=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    'B1N2' { $n = 'r11b1_giant2'; Watch $n 2400; python -u bench.py run $n turns=3 timeout=2300 @GIANT autorun=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    # ==== Phase A2: dry runs of the scenarios on the game WITHOUT the stage (round-11 Types missing: FAIL lines expected,
    #      exceptions not) - proves the code paths and the engine calls
    'DRYDATA' { $n = 'r11dry_data'; Watch $n 2500; python -u bench.py run $n turns=3 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_data.py" *> "$R\runs\$n.out" }
    'BASEDATA' { $n = 'r11base_data'; Watch $n 2500; python -u bench.py run $n turns=3 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_data.py" *> "$R\runs\$n.out" }
    'DRYLG' { $n = 'r11dry_lg'; Watch $n 2500; python -u bench.py run $n turns=30 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=newgame "ctl:scn_savefile=$V\dry_lg_newgame.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'DRYSTORY' { $n = 'r11dry_story'; Watch $n 2500; python -u bench.py run $n turns=3 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_stories.py" *> "$R\runs\$n.out" }
    'DRYAI' { $n = 'r11dry_ai'; Watch $n 2500; python -u bench.py run $n turns=14 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_ai.py" ctl:scn_turns=10 ctl:scn_every=5 *> "$R\runs\$n.out" }
    'DRYSAVE' { $n = 'r11dry_save'; Watch $n 2500; python -u bench.py run $n turns=8 timeout=2400 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'drysave')" "ctl:scenario=$S\grandeur_save.py" ctl:scn_mode=play ctl:scn_turns=3 "ctl:scn_savefile=$V\dry_save_out.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'DRYPIC' { $n = 'r11dry_pic'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 "ctl:revpopup=0" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=screens ctl:scn_frontwait=2 ctl:scn_toastwait=1 *> "$R\runs\$n.out" }
    # ==== Phase B (stage on)
    'B1P' { $n = 'r11b1_play'; Watch $n 3600; python -u bench.py run $n turns=16 timeout=3500 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b1p')" "ctl:scenario=$S\grandeur_save.py" ctl:scn_mode=play ctl:scn_turns=10 "ctl:scn_savefile=$V\b1_after10.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'B1R' { $n = 'r11b1_reload'; Watch $n 2400; python -u bench.py run $n turns=6 timeout=2300 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$V\b1_after10.CivBeyondSwordSave" "ctl:scenario=$S\grandeur_save.py" ctl:scn_mode=reload ctl:scn_turns=2 *> "$R\runs\$n.out" }
    'B2D' { $n = 'r11b2_data'; Watch $n 3700; python -u bench.py run $n turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_data.py" *> "$R\runs\$n.out" }
    'B2T' { $n = 'r11b2_trad'; Watch $n 2500; python -u bench.py run $n turns=3 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_data.py" ctl:scn_parts=UM,TRAD *> "$R\runs\$n.out" }
    'B3N' { $n = 'r11b3_lg'; Watch $n 2500; python -u bench.py run $n turns=30 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=newgame "ctl:scn_savefile=$V\b3_newgame.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'B3R' { $n = 'r11b3_reload'; Watch $n 2500; python -u bench.py run $n turns=8 timeout=2400 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$V\b3_newgame.CivBeyondSwordSave" "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=reload *> "$R\runs\$n.out" }
    'B3SY' { $n = 'r11b3_sy'; Watch $n 5400; python -u bench.py run $n turns=40 timeout=5300 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b3sy')" "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=save ctl:scn_choice=yes ctl:scn_turns=24 "ctl:scn_savefile=$V\b3_sy_out.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'B3SN' { $n = 'r11b3_sn'; Watch $n 5400; python -u bench.py run $n turns=40 timeout=5300 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b3sn')" "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=save ctl:scn_choice=no ctl:scn_turns=20 *> "$R\runs\$n.out" }
    'B3SA' { $n = 'r11b3_sa'; Watch $n 5400; python -u bench.py run $n turns=40 timeout=5300 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b3sa')" "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=save ctl:scn_choice=auto ctl:scn_turns=20 *> "$R\runs\$n.out" }
    'B3SR' { $n = 'r11b3_sr'; Watch $n 5400; python -u bench.py run $n turns=30 timeout=5300 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$V\b3_sy_out.CivBeyondSwordSave" "ctl:scenario=$S\grandeur_lg.py" ctl:scn_mode=savereload ctl:scn_turns=18 *> "$R\runs\$n.out" }
    'B4' { $n = 'r11b4_story'; Watch $n 2500; python -u bench.py run $n turns=3 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_stories.py" *> "$R\runs\$n.out" }
    'B5N' { $n = 'r11b5_new'; Watch $n 9000; python -u bench.py run $n turns=155 timeout=8900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD autorun=1 "ctl:scenario=$S\grandeur_ai.py" ctl:scn_turns=150 ctl:scn_every=25 *> "$R\runs\$n.out" }
    'B5L' { $n = 'r11b5_late'; Watch $n 9000; python -u bench.py run $n turns=65 timeout=8900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL autorun=1 "ctl:scenario=$S\grandeur_ai.py" ctl:scn_turns=60 ctl:scn_every=10 *> "$R\runs\$n.out" }
    'B5L30' { $n = 'r11b5_late30'; Watch $n 5000; python -u bench.py run $n turns=35 timeout=4900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL autorun=1 "ctl:scenario=$S\grandeur_ai.py" ctl:scn_turns=30 ctl:scn_every=10 *> "$R\runs\$n.out" }
    'B5L30BASE' { $n = 'r11b5_late30base'; Watch $n 5000; python -u bench.py run $n turns=35 timeout=4900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL autorun=1 "ctl:scenario=$S\grandeur_ai.py" ctl:scn_turns=30 ctl:scn_every=10 *> "$R\runs\$n.out" }
    'DRYCITY' { $n = 'r11dry_city'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=city ctl:scn_frontwait=2 ctl:scn_toastwait=1 *> "$R\runs\$n.out" }
    'DRYRECALC' { $n = 'r11dry_recalc'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:loadfile=$(Fresh 'dryrecalc')" ctl:autoplay=0 "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=recalc ctl:scn_frontwait=5 ctl:scn_after=10 "ctl:scn_savefile=C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r11saves\dry_recalc.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'B6R' { $n = 'r11b6_recalc'; Watch $n 2400; python -u bench.py run $n turns=50 timeout=2300 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:loadfile=$(Fresh 'b6r')" ctl:autoplay=0 "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=recalc ctl:scn_after=60 "ctl:scn_savefile=C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r11saves\b6_recalculated.CivBeyondSwordSave" *> "$R\runs\$n.out" }
    'B6S' { $n = 'r11b6_screens'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=screens *> "$R\runs\$n.out" }
    'B6S1366' { $n = 'r11b6_s1366'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1366 screenheight=768 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=screens *> "$R\runs\$n.out" }
    'B6S1920' { $n = 'r11b6_s1920'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1920 screenheight=1080 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=screens *> "$R\runs\$n.out" }
    'B6C' { $n = 'r11b6_city'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=PIC WN:" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=city *> "$R\runs\$n.out" }
    'B6C2' { $n = 'r11b6_city2'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=PIC WN:" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=city *> "$R\runs\$n.out" }
    'B6C3' { $n = 'r11b6_city3'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=PIC WN:" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=city *> "$R\runs\$n.out" }
    'B6CLOW' { $n = 'r11b6_citylow'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1024 screenheight=768 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=PIC WN:" "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=city *> "$R\runs\$n.out" }
    'B7S' { $n = 'r11b7_stage'; Watch $n 3600; python -u bench.py run $n turns=16 timeout=3500 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r11saves\b6_recalculated.CivBeyondSwordSave" "ctl:scenario=$S\grandeur_save.py" ctl:scn_mode=play ctl:scn_turns=10 *> "$R\runs\$n.out" }
    'B7B' { $n = 'r11b7_base'; Watch $n 3600; python -u bench.py run $n turns=16 timeout=3500 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'b7b')" "ctl:scenario=$S\grandeur_save.py" ctl:scn_mode=play ctl:scn_turns=10 *> "$R\runs\$n.out" }
    default { throw "unknown run key $Run" }
}
