# go13.ps1 -Run <name> -Kind STAGE|NEW|RELOAD|RIVALS [-Scenario <file>] [-Extra 'ctl:a=1,ctl:b=2'] [-Save <file>] [-Turns N]
#                                                                  (r13-bench, 2026-12-05; paper content\r13\BENCH_R13.md)
# go12.ps1's recipe for round 13: refuses when a Civ4BeyondSword.exe runs; a FRESH copy of the player's save copy
# (content\r13\research\save_copy_r13\newest, sha1 checked) per save run; memwatch11 --boost 0, bgguard (game window kept
# behind the player's windows) and loadwatch11 beside every run; driver output to bench\r11tools\runs\<run>.out (copied
# to content\r13\bench\runs\).
#   STAGE   the save copy, every seat on AI autoplay (player 0 kept on autoplay by the scenario), -Turns turns at most
#   NEW     a NEW small C2C_Sol game, every seat AI (autorun=1); the scenario ends the run itself
#   RELOAD  a saved game given with -Save (copied fresh), every seat AI; the scenario ends the run itself
#   RIVALS  a NEW Giant C2C_Sol game at Snail, every seat AI, options in -Extra (ini keys / ctl keys), -Turns turns
param([Parameter(Mandatory = $true)][string]$Run, [Parameter(Mandatory = $true)][string]$Kind, [string]$Scenario = '',
      [string]$Extra = '', [string]$Save = '', [int]$Turns = 10, [int]$Timeout = 1700)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$R11 = "$B\r11tools"
$W = "$HZ\content\r13\bench"
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { "a game is running - nothing started" | Set-Content "$W\runs\$Run.refused"; throw "a game is running - nothing started" }
if (Test-Path -LiteralPath "$B\out\$Run") { throw "run name $Run used already" }
$SRC = 'A86DADA15BA7A5230BDA321EC64092104002228D'
function Fresh([string]$n) {
    $from = "$HZ\content\r13\research\save_copy_r13\newest.CivBeyondSwordSave"
    $want = $SRC
    if ($Save -ne '') { $from = $Save; $want = (Get-FileHash -Algorithm SHA1 -LiteralPath $Save).Hash }
    $p = "$W\saves\run_$n.CivBeyondSwordSave"
    Copy-Item -LiteralPath $from -Destination $p -Force
    $h = (Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash
    if ($h -ne $want) { throw "the copy $p is not $from ($h)" }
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
switch ($Kind) {
    'STAGE' {
        $p = Fresh $n
        Watch $n ($Timeout + 100)
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$p" "ctl:scenario=$Scenario" ctl:livelog=1 ctl:gaps=1 @ex *> "$R11\runs\$n.out"
    }
    'NEW' {
        Watch $n ($Timeout + 100)
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_SMALL autorun=1 "ctl:scenario=$Scenario" @ex *> "$R11\runs\$n.out"
    }
    'RELOAD' {
        $p = Fresh $n
        Watch $n ($Timeout + 100)
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:loadfile=$p" "ctl:scenario=$Scenario" @ex *> "$R11\runs\$n.out"
    }
    'RIVALS' {
        Watch $n ($Timeout + 100)
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_GIANT GameSpeed=GAMESPEED_SNAIL autorun=1 "ctl:scenario=$Scenario" ctl:livelog=1 @ex *> "$R11\runs\$n.out"
    }
    'PIC' {
        # PICTURE SESSION (Stage P, the player's approval 2026-12-06): go12's PIC recipe - no bgguard; the window is
        # brought in front once ctl:frontwhen's line is in bench.log and the foreground given back by bench.py finish;
        # display woken; input13.py beside the run (guarded hover / keys into the bench's own window only, no clicks).
        # -Save: a copy of that save is loaded (human seat, no autoplay); without -Save a NEW game (ini keys in -Extra)
        Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\memwatch11.py`"", $n, '--max', "$($Timeout + 100)", '--every', '2', '--boost', '0') -WindowStyle Hidden | Out-Null
        Start-Process -FilePath python -ArgumentList @('-u', "`"$W\input13.py`"", $n, '--max', "$($Timeout + 100)") -WindowStyle Hidden | Out-Null
        $ld = @()
        if ($Save -ne '') { $p = Fresh $n; $ld = @("ctl:loadfile=$p", 'WorldSize=WORLDSIZE_DUEL') }
        python -u bench.py run $n turns=$Turns timeout=$Timeout quickstart=1 autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO onStart done" @ld ctl:autoplay=0 ctl:killhuman=0 "ctl:scenario=$Scenario" ctl:livelog=1 @ex *> "$R11\runs\$n.out"
    }
    default { throw "unknown kind $Kind" }
}
Copy-Item -LiteralPath "$R11\runs\$n.out" -Destination "$W\runs\$n.out" -Force
