# gobg.ps1 -Run <name> [-W 1024] [-H 768] [-Timeout S]   (r14-bench, 2026-12-06, patch 15.1 proof): gopic.ps1's interactive
# driver r15_pics.py in the BACKGROUND - a NEW Small C2C_Sol game, player 0 human (autorun=0), no front, no wake;
# bgguard + memwatch keep the game window behind the player's. Driver output: bench\r11tools\runs\<run>.out
param([Parameter(Mandatory = $true)][string]$Run, [int]$W = 1024, [int]$H = 768, [int]$Timeout = 1500)
$HZ = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$B = "$HZ\bench"
$R11 = "$B\r11tools"
$WB = ("$HZ\content\r15\bench" -replace '\\', '/')
if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { throw "a game is running - nothing started" }
if (Test-Path -LiteralPath "$B\out\$Run") { throw "run name $Run used already" }
Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\memwatch11.py`"", $Run, '--max', "$($Timeout + 100)", '--every', '2', '--boost', '0') -WindowStyle Hidden | Out-Null
Start-Process -FilePath python -ArgumentList @('-u', "`"$R11\bgguard.py`"", $Run, '--max', "$($Timeout + 100)") -WindowStyle Hidden | Out-Null
Set-Location $B
python -u bench.py run $Run turns=2000 timeout=$Timeout quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_SMALL autorun=0 screenwidth=$W screenheight=$H "ctl:revpopup=0" "ctl:scenario=$WB/scenarios/r15_pics.py" "ctl:scn_lib=$WB/scenarios/r15_lib.py" *> "$R11\runs\$Run.out"
Copy-Item -LiteralPath "$R11\runs\$Run.out" -Destination "$HZ\content\r15\bench\runs\$Run.out" -Force
