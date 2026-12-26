# r16-look, 16.1 bench: wait for a load run, then grow log, HzGrow state, module waits, live PythonErr
param([Parameter(Mandatory = $true)][string]$Run)
$R = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16"
$L = "C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Logs"
Set-Location $R
$o = "..\..\bench\out\$Run"
$t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt 400) { $bl = Get-Content "$o\bench.log" -ErrorAction SilentlyContinue; if ($bl -match "BENCH READY|FATAL") { break }; Start-Sleep 5 }
Get-Content "$o\bench.log" | Select-String "START LOAD|LOADED|READY|FATAL" | % { $_.Line.Substring(0, [Math]::Min(120, $_.Line.Length)) }
if (Test-Path "$L\HorizonsGrow.log") { "GROWLOG:"; Get-Content "$L\HorizonsGrow.log" } else { "GROWLOG: none (no line written)" }
"STATETAG = '$Run'" | Set-Content -Encoding ascii bench\cmds\st.py
python look\bench\send.py $Run bench\cmds\st.py 30 | Out-Null
python look\bench\send.py $Run bench\cmds\gstate.py 60 | Select-Object -Skip 1 -First 6
python look\bench\send.py $Run bench\cmds\gw.py 60 | Select-Object -Skip 1
"PYTHONERR (live): $((Get-Item "$L\PythonErr.log").Length) bytes"
Get-Content "$L\PythonErr.log"

