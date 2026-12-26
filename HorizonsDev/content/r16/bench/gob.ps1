# gob.ps1 - round 16 bench launcher (r16-look as the round's bench, 2026-12-08; paper content\r16\BENCH_R16.md).
#   -Run <name> [-Size WORLDSIZE_SMALL] [-W 1600 -H 900] [-Front 0|1] [-Speed GAMESPEED_NORMAL] [-Auto 0|1] [-Timeout S]
#   [-Extra 'k=v,ctl:a=b'] [-Save <file>]
# A NEW C2C_Sol game (or a saved game with -Save, copied fresh), the interactive driver r16_bench.py (command files in
# bench\out\<run>\cmd, answered in NNN.out; send with look\bench\send.py). -Auto 0: player 0 HUMAN, the game waits at
# its first turn (turns advance only when a command sets AI autoplay). -Front 1: the window comes to the front once the
# driver says BENCH READY (foreground picture session); -Front 0: bgguard keeps it behind the player's windows.
# Refuses while any Civ4BeyondSword.exe runs. Driver output: content\r16\bench\runs\<run>.out
param([Parameter(Mandatory = $true)][string]$Run, [string]$Size = "WORLDSIZE_SMALL", [int]$W = 1600, [int]$H = 900,
      [int]$Front = 0, [string]$Speed = "", [int]$Auto = 0, [int]$Timeout = 3600, [string]$Extra = '', [string]$Save = '')
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$R11 = "$B\r11tools"
$RB = "$HZ\content\r16\bench"
$LB = ("$HZ\content\r16\look\bench" -replace '\\', '/')
$SB = ("$RB" -replace '\\', '/')
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { "a game is running - nothing started" | Set-Content "$RB\runs\$Run.refused"; throw "a game is running - nothing started" }
if (Test-Path -LiteralPath "$B\out\$Run") { throw "run name $Run used already" }
New-Item -ItemType Directory -Force "$RB\runs" | Out-Null
Set-Location $B
$args2 = @("-u", "bench.py", "run", $Run, "turns=5000", "timeout=$Timeout", "quickstart=1", "autorun=$Auto", "screenwidth=$W",
    "screenheight=$H", "ctl:revpopup=0", "ctl:scenario=$SB/r16_bench.py", "ctl:scn_lib=$LB/r16_lib.py", "ctl:livelog=1")
if ($Save -ne '') {
    $p = "$RB\saves\run_$Run.CivBeyondSwordSave"
    New-Item -ItemType Directory -Force "$RB\saves" | Out-Null
    Copy-Item -LiteralPath $Save -Destination $p -Force
    if ((Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash -ne (Get-FileHash -Algorithm SHA1 -LiteralPath $Save).Hash) { throw "copy differs" }
    $args2 += @("WorldSize=WORLDSIZE_DUEL", "ctl:loadfile=$p")
} else {
    $args2 += @("Map=C2C_Sol", "WorldSize=$Size")
}
if ($Speed -ne '') { $args2 += "GameSpeed=$Speed" }
if ($Front -eq 1) { $args2 += @("ctl:wake=1", "ctl:front=1", "ctl:frontwhen=BENCH READY") }
else { Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\bgguard.py`"", $Run, '--max', "$($Timeout + 100)") -WindowStyle Hidden | Out-Null }
Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\memwatch11.py`"", $Run, '--max', "$($Timeout + 100)", '--every', '2', '--boost', '0') -WindowStyle Hidden | Out-Null
if ($Extra -ne '') { $args2 += $Extra.Split(',') }
& python @args2 *> "$RB\runs\$Run.out"
