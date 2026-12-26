# gopic.ps1 -Run <name> -W <width> -H <height> [-Timeout S]   (r14-bench, 2026-12-06, decision 23: the ONE foreground picture
# session). A NEW Duel C2C_Sol game, player 0 HUMAN (autorun=0), the game window brought to the front once the scenario
# says PIC READY (ctl:front / frontwhen, display woken). NO bgguard (it would keep the window behind). The scenario
# r15_pics.py is an interactive driver (command files in bench\out\<run>\cmd). Driver output: bench\r11tools\runs\<run>.out
param([Parameter(Mandatory = $true)][string]$Run, [int]$W = 1024, [int]$H = 768, [int]$Timeout = 5400, [string]$Size = "WORLDSIZE_DUEL")
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$WB = ("$HZ\content\r15\bench" -replace '\\', '/')
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { throw "a game is running - nothing started" }
if (Test-Path -LiteralPath "$B\out\$Run") { throw "run name $Run used already" }
Set-Location $B
python -u bench.py run $Run turns=2000 timeout=$Timeout quickstart=1 Map=C2C_Sol WorldSize=$Size autorun=0 screenwidth=$W screenheight=$H "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=PIC READY" "ctl:scenario=$WB/scenarios/r15_pics.py" "ctl:scn_lib=$WB/scenarios/r15_lib.py" *> "$B\r11tools\runs\$Run.out"
Copy-Item -LiteralPath "$B\r11tools\runs\$Run.out" -Destination "$HZ\content\r15\bench\runs\$Run.out" -Force
