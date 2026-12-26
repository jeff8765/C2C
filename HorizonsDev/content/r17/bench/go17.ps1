# go17.ps1 (copy of r14's go14.ps1, r17 paths) -Run <name> -Kind SAVE|NEW [-Scenario <file>] [-Extra 'ctl:a=1,ctl:b=2'] [-Turns N]
#                                                                  (r17-bench, 2026-12-19; paper content\r17\BENCH_R17.md)
# Refuses when a Civ4BeyondSword.exe runs; a FRESH copy of the player's save copy (content\r17\bench\save_copy\newest,
# sha1 checked) per save run; memwatch11 --boost 0, bgguard (game window kept behind the player's windows) and
# loadwatch11 beside every run; driver output to bench\r11tools\runs\<run>.out (copied to content\r17\bench\runs\).
#   SAVE    the save copy, every seat on AI autoplay (player 0 kept on autoplay by the scenario), -Turns = the hook's cap
#   NEW     a NEW small C2C_Sol game, every seat AI (autorun=1); the scenario ends the run itself
param([Parameter(Mandatory = $true)][string]$Run, [Parameter(Mandatory = $true)][string]$Kind, [string]$Scenario = '',
      [string]$Extra = '', [int]$Turns = 20, [int]$Timeout = 2300)
$HZ = "C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev"
# bench.py finds Civ4BeyondSword.exe from its OWN path (two folders up from the mod): it must run through the Steam
# junction path of the mod, as go14 / perf21 did
$B = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\bench"
$R11 = "$B\r11tools"
$W = "$HZ\content\r17\bench"
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { "a game is running - nothing started" | Set-Content "$W\runs\$Run.refused"; throw "a game is running - nothing started" }
if (Test-Path -LiteralPath "$B\out\$Run") { throw "run name $Run used already" }
$SRC = '32316A11462A9CDA91399799E81679570010D41F'
function Fresh([string]$n) {
    $from = "$W\save_copy\newest.CivBeyondSwordSave"
    $p = "$W\saves\run_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $from -Destination $p -Force
    $h = (Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash
    if ($h -ne $SRC) { throw "the copy $p is not $from ($h)" }
    "copy of $from sha1 $h" | Set-Content "$W\runs\save_$n.txt"
    return $p
}
function Watch([string]$name, [int]$max) {
    Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\memwatch11.py`"", $name, '--max', "$max", '--every', '2', '--boost', '0') -WindowStyle Hidden | Out-Null
    Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\bgguard.py`"", $name, '--max', "$max") -WindowStyle Hidden | Out-Null
    Start-Process -FilePath powershell.exe -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$R11\loadwatch11.ps1`"", '-Run', $name, '-Max', "$max", '-Every', '10') -WindowStyle Hidden | Out-Null
}
Set-Location $B
$n = $Run
$ex = @()
if ($Extra -ne '') { $ex = $Extra.Split(',') }
"$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') go17 $Run $Kind $Scenario $Extra turns $Turns" | Add-Content "$W\runs\go17.log"
switch ($Kind) {
    'SAVE' {
        $p = Fresh $n
        Watch $n ($Timeout + 100)
        Start-Sleep -Seconds 1
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$p" "ctl:scenario=$Scenario" ctl:livelog=1 ctl:gaps=1 @ex *> "$R11\runs\$n.out"
    }
    'NEW' {
        Watch $n ($Timeout + 100)
        Start-Sleep -Seconds 1
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_SMALL autorun=1 "ctl:scenario=$Scenario" @ex *> "$R11\runs\$n.out"
    }
    'SOAK' {
        # T4: a NEW Giant C2C_Sol game at the player's speed (Snail), every seat AI, the player's other ini settings
        Watch $n ($Timeout + 100)
        Start-Sleep -Seconds 1
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_GIANT GameSpeed=GAMESPEED_SNAIL autorun=1 "ctl:scenario=$Scenario" ctl:livelog=1 @ex *> "$R11\runs\$n.out"
    }
    default { throw "unknown kind $Kind" }
}
"$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') go17 $Run ended (bench.py exit $LASTEXITCODE)" | Add-Content "$W\runs\go17.log"
Copy-Item -LiteralPath "$R11\runs\$n.out" -Destination "$W\runs\$n.out" -Force
