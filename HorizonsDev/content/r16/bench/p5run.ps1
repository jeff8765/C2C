# r16-look, 16.1 bench P5: one new game - memory at start, the corner check, 10 turns, errors, optional save, close
param([Parameter(Mandatory = $true)][string]$Run, [string]$Save = "")
$R = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16"
$Lg = "C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Logs"
Set-Location $R
$o = "..\..\bench\out\$Run"
$t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt 2400) { $bl = Get-Content "$o\bench.log" -ErrorAction SilentlyContinue; if ($bl -match "BENCH READY|FATAL") { break }; Start-Sleep 6 }
Get-Content "$o\bench.log" -ErrorAction SilentlyContinue | Select-String "START NEW|READY|FATAL" | % { $_.Line.Substring(0, [Math]::Min(110, $_.Line.Length)) }
"memory at start: " + (Get-Content "..\..\bench\r11tools\runs\mem_$Run.txt" -Tail 1)
"PythonErr at start: $((Get-Item "$Lg\PythonErr.log").Length) bytes"
"P5TAG = '$Run start'" | Set-Content -Encoding ascii bench\cmds\p5t.py
python look\bench\send.py $Run bench\cmds\p5t.py 30 | Out-Null
python look\bench\send.py $Run bench\cmds\p5chk.py 300 | Select-Object -Skip 1
python look\bench\send.py $Run bench\cmds\a10.py 30 | Select-Object -Skip 1
$t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt 1500) { if ((Get-Content "$o\bench.log") -match "^T 9 |begin \(turn 10\)") { break }; Start-Sleep 6 }
Start-Sleep 10
Get-Content "$o\bench.log" | Select-String "^T " | % Line
"P5TAG = '$Run t10'" | Set-Content -Encoding ascii bench\cmds\p5t.py
python look\bench\send.py $Run bench\cmds\p5t.py 30 | Out-Null
python look\bench\send.py $Run bench\cmds\p5chk.py 300 | Select-Object -Skip 1
"memory after 10 turns: " + (Get-Content "..\..\bench\r11tools\runs\mem_$Run.txt" -Tail 1)
"memory peak: " + ((Get-Content "..\..\bench\r11tools\runs\mem_$Run.txt" | % { if ($_ -match "private (\d+) virtual (\d+)") { [int]$matches[2] } } | Measure-Object -Maximum).Maximum) + " MB virtual"
"PythonErr after 10 turns: $((Get-Item "$Lg\PythonErr.log").Length) bytes"
Get-Content "$Lg\PythonErr.log" -TotalCount 6
if ($Save) {
    "SAVENAME = '$Save'" | Set-Content -Encoding ascii bench\cmds\sn.py
    python look\bench\send.py $Run bench\cmds\sn.py 30 | Out-Null
    python look\bench\send.py $Run bench\cmds\gsave2.py 120 | Select-Object -Skip 1
}
powershell -NoProfile -ExecutionPolicy Bypass -File bench\closerun.ps1 -Run $Run
