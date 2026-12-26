# r16-look, 16.1 bench P9: one load on plain rebuilt18 + round 16 - check, 3 turns, check, errors, messages, close
param([Parameter(Mandatory = $true)][string]$Run)
$R = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16"
$Lg = "C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Logs"
Set-Location $R
$o = "..\..\bench\out\$Run"
$t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt 2400) { $bl = Get-Content "$o\bench.log" -ErrorAction SilentlyContinue; if ($bl -match "BENCH READY|FATAL|Unreadable") { break }; if (-not (Get-Process Civ4BeyondSword -ErrorAction SilentlyContinue) -and ((Get-Date) - $t0).TotalSeconds -gt 120) { "GAME GONE"; break }; Start-Sleep 6 }
Get-Content "$o\bench.log" -ErrorAction SilentlyContinue | Select-String "START LOAD|LOADED|READY|FATAL" | % { $_.Line.Substring(0, [Math]::Min(110, $_.Line.Length)) }
python ..\..\bench\wincap.py grab "grow\dumps161\${Run}_load.png" pw2 2>&1 | Out-Null
"P9TAG = '$Run load'" | Set-Content -Encoding ascii bench\cmds\p9t.py
python look\bench\send.py $Run bench\cmds\p9t.py 30 | Out-Null
python look\bench\send.py $Run bench\cmds\p9chk.py 120 | Select-Object -Skip 1 | % { $_.Substring(0, [Math]::Min(260, $_.Length)) }
"PythonErr at load: $((Get-Item "$Lg\PythonErr.log").Length) bytes"
python look\bench\send.py $Run bench\cmds\a4.py 30 | Out-Null
$t0 = Get-Date
$tt = (Get-Content "$o\bench.log" | Select-String "START LOAD turn=(\d+)").Matches[0].Groups[1].Value
$want = [int]$tt + 4
while (((Get-Date) - $t0).TotalSeconds -lt 900) { if ((Get-Content "$o\bench.log") -match "begin \(turn $want\)") { break }; Start-Sleep 6 }
Start-Sleep 5
"P9TAG = '$Run +4'" | Set-Content -Encoding ascii bench\cmds\p9t.py
python look\bench\send.py $Run bench\cmds\p9t.py 30 | Out-Null
python look\bench\send.py $Run bench\cmds\p9chk.py 120 | Select-Object -Skip 1 | % { $_.Substring(0, [Math]::Min(260, $_.Length)) }
"PythonErr after 4 turns: $((Get-Item "$Lg\PythonErr.log").Length) bytes"
Get-Content "$Lg\PythonErr.log" | Select-Object -First 8
Select-String -Path "$Lg\PythonDbg.log" -Pattern "HzSunward|HzDeepTime|HzWorldwright|HzGrow" | Select-Object -Last 6 | % { $_.Line.Substring(0, [Math]::Min(220, $_.Line.Length)) }
powershell -NoProfile -ExecutionPolicy Bypass -File bench\closerun.ps1 -Run $Run
