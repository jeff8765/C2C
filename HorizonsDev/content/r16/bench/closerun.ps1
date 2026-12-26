# close a bench run of r16-look: then_finish, wait for the exe to end, report the bench state
param([Parameter(Mandatory = $true)][string]$Run)
$R = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16"
Set-Location $R
python look\bench\send.py $Run bench\cmds\fin6.py 30 | Out-Null
$t0 = Get-Date
while ((Get-Process Civ4BeyondSword -ErrorAction SilentlyContinue) -and ((Get-Date) - $t0).TotalSeconds -lt 150) { Start-Sleep 3 }
Start-Sleep 20
$n = (Get-Process Civ4BeyondSword -ErrorAction SilentlyContinue | Measure-Object).Count
$st = (Get-Content ..\..\bench\state.json -Raw | Select-String -Pattern '"dirty": *\w+').Matches.Value
$pe = (Get-Item "..\..\bench\out\$Run\logs\PythonErr.log" -ErrorAction SilentlyContinue).Length
"closed $Run : games $n, state $st, PythonErr $pe"
