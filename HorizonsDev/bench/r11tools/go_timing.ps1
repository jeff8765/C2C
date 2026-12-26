# Round 11 turn timing WITH / WITHOUT round 11 (r11-timing, 2026-11-29; record: content\r11\TIMING_R11.md).
# go.ps1's recipe (refuses when a Civ4BeyondSword.exe runs; save copies checked by sha1; memwatch11 + bgguard beside
# every run) with: memwatch11 --boost 0 (NORMAL priority, no boost), loadwatch11.ps1 (CPU load of other programs), and
# the neutral scenario scenarios\timing_r11.py.  Start it in the background:
#   go_timing.ps1 -Run <name> -Kind P -Save recal|orig     the player's save, 12 turns under AI autoplay
#   go_timing.ps1 -Run <name> -Kind G                      new C2C_Sol Giant game, Snail, the player's options, 60 s
#                                                          hold ("settled"), then 40 turns under AI autoplay
#   go_timing.ps1 -Run <name> -Kind L                      B5's Industrial-start Standard game, 30 turns
#   go_timing.ps1 -Run <name> -Kind RECALC                 FOREGROUND session (no bgguard): a copy of the player's save,
#                                                          the recalculation question pictured; ONE guarded click
#                                                          (click11.py) by the operator, then bench\out\<run>\recalc_go.txt;
#                                                          saved to bench\r11saves\t_recalculated (a NEW name)
param([Parameter(Mandatory = $true)][string]$Run, [Parameter(Mandatory = $true)][string]$Kind, [string]$Save = 'recal')
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$S = "$B\scenarios"
$R = $PSScriptRoot
if (-not (Test-Path -LiteralPath "$R\runs")) { New-Item -ItemType Directory -Force -Path "$R\runs" | Out-Null }
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { "a game is running - nothing started" | Set-Content "$R\runs\$Run.refused"; throw "a game is running - nothing started" }
$ORIG = "$env:USERPROFILE\OneDrive\Documents\My Games\Beyond the Sword\Saves\single\auto\AutoSave_August 7, BC-8592.CivBeyondSwordSave"
$SRC = '301A042B48D110247B36CBB3716ECCB31ED20A4D'
$V = 'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\cb4473c3-3690-4ff2-91bc-4f570f7faf1c\scratchpad\r11bench\saves'
$RECAL = "$B\r11saves\t_recalculated.CivBeyondSwordSave"
$RECAL83 = 'C:\PROGRA~2\Steam\STEAMA~1\common\SIDMEI~1\BEYOND~1\Mods\CAVEMA~1\HORIZO~1\bench\r11saves\t_recalculated.CivBeyondSwordSave'
if (-not (Test-Path -LiteralPath $V)) { New-Item -ItemType Directory -Force -Path $V | Out-Null }
function Fresh([string]$n) {
    $p = "$V\p_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $ORIG -Destination $p -Force
    $h = (Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash
    if ($h -ne $SRC) { throw "the copy $p is not the player's save ($h)" }
    return $p
}
function Recal([string]$n) {
    if (-not (Test-Path -LiteralPath $RECAL)) { throw "no recalculated save $RECAL" }
    $p = "$V\t_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $RECAL -Destination $p -Force
    $h0 = (Get-FileHash -Algorithm SHA1 -LiteralPath $RECAL).Hash
    $h = (Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash
    if ($h -ne $h0) { throw "the copy $p is not $RECAL" }
    "copy of t_recalculated sha1 $h" | Set-Content "$R\runs\save_$n.txt"
    return $p
}
function Watch([string]$name, [int]$max, [bool]$guard) {
    Start-Process -FilePath python -ArgumentList @('-u', "`"$R\memwatch11.py`"", $name, '--max', "$max", '--every', '2', '--boost', '0') -WindowStyle Hidden | Out-Null
    if ($guard) { Start-Process -FilePath python -ArgumentList @('-u', "`"$R\bgguard.py`"", $name, '--max', "$max") -WindowStyle Hidden | Out-Null }
    Start-Process -FilePath powershell.exe -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$R\loadwatch11.ps1`"", '-Run', $name, '-Max', "$max", '-Every', '10') -WindowStyle Hidden | Out-Null
    Start-Sleep -Seconds 1
}
Set-Location $B
$GIANT = @('quickstart=1', 'Map=C2C_Sol', 'WorldSize=WORLDSIZE_GIANT', 'SeaLevel=SEALEVEL_VERY_LOW', 'GameSpeed=GAMESPEED_SNAIL')
$n = $Run
switch ($Kind) {
    'P' {
        if ($Save -eq 'orig') { $p = Fresh $n } else { $p = Recal $n }
        Watch $n 3300 $true
        python -u bench.py run $n turns=18 timeout=3000 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$p" "ctl:scenario=$S\timing_r11.py" ctl:scn_turns=12 ctl:scn_keepauto=1 *> "$R\runs\$n.out"
    }
    'G' {
        Watch $n 5700 $true
        python -u bench.py run $n turns=45 timeout=5400 @GIANT autorun=0 "ctl:revpopup=0" "ctl:scenario=$S\timing_r11.py" ctl:scn_hold=60 ctl:scn_play=1 ctl:scn_turns=40 *> "$R\runs\$n.out"
    }
    'L' {
        Watch $n 5200 $true
        python -u bench.py run $n turns=35 timeout=4900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL autorun=1 "ctl:scenario=$S\timing_r11.py" ctl:scn_turns=30 *> "$R\runs\$n.out"
    }
    'RECALC' {
        $p = Fresh $n
        Watch $n 2400 $false
        python -u bench.py run $n turns=50 timeout=2300 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:loadfile=$p" ctl:autoplay=0 "ctl:scenario=$S\grandeur_pictures.py" ctl:scn_mode=recalc ctl:scn_after=60 "ctl:scn_savefile=$RECAL83" *> "$R\runs\$n.out"
    }
    default { throw "unknown kind $Kind" }
}
