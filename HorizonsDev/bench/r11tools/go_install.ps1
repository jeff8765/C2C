# Round 11 install proof (install engineer, 2026-11-29): the bench owner's go.ps1 recipe (same guard, same save copy
# check, same memwatch + bgguard for EVERY run - the game window stays behind the player's windows), with the four runs
# of the install proof.  Start it in the background, watch it with   python waitrun.py <run name> --max 520
param([Parameter(Mandatory = $true)][string]$Run)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$S = "$B\scenarios"
$R = $PSScriptRoot
if (-not (Test-Path -LiteralPath "$R\runs")) { New-Item -ItemType Directory -Force -Path "$R\runs" | Out-Null }
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { "a game is running - nothing started" | Set-Content "$R\runs\$Run.refused"; throw "a game is running - nothing started" }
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
    Start-Process -FilePath python -ArgumentList @('-u', "`"$R\bgguard.py`"", $name, '--max', "$max") -WindowStyle Hidden | Out-Null
    Start-Sleep -Seconds 1
}
Set-Location $B
$GIANT = @('quickstart=1', 'Map=C2C_Sol', 'WorldSize=WORLDSIZE_GIANT', 'SeaLevel=SEALEVEL_VERY_LOW', 'GameSpeed=GAMESPEED_SNAIL')
switch ($Run) {
    # the Foreign Advisor at 1920x1080 + ladder v2 + the six air units, new Duel game, player 0 human
    'IFA' { $n = 'r11i_fa'; Watch $n 1500; python -u bench.py run $n turns=50 timeout=1400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1920 screenheight=1080 "ctl:revpopup=0" "ctl:scenario=$S\install_r11.py" *> "$R\runs\$n.out" }
    # B2 data probes without the long sweep: LOAD (logs at start), DUMP (for compare_r11), OPT, UM, TRAD, JB
    'IDATA' { $n = 'r11i_data'; Watch $n 3700; python -u bench.py run $n turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=$S\grandeur_data.py" ctl:scn_parts=LOAD,DUMP,OPT,UM,TRAD,JB *> "$R\runs\$n.out" }
    # a new C2C_Sol Giant game: memory (B1N1's recipe)
    'IGIANT' { $n = 'r11i_giant'; Watch $n 2400; python -u bench.py run $n turns=3 timeout=2300 @GIANT autorun=0 "ctl:scenario=$S\grandeur_mem.py" ctl:scn_hold=60 *> "$R\runs\$n.out" }
    # a copy of the player's save: loads, LANG, 5 turns under AI autoplay (B1P's recipe with 5 turns, no save written)
    'IPLAY' { $n = 'r11i_play'; Watch $n 3600; python -u bench.py run $n turns=11 timeout=3500 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$(Fresh 'i_play')" "ctl:scenario=$S\grandeur_save.py" ctl:scn_mode=play ctl:scn_turns=5 *> "$R\runs\$n.out" }
    default { throw "unknown run key $Run" }
}
