# chk24.ps1 - Python 2.4 syntax check of content\r16\bench (32-bit PowerShell started from here)
$m = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
$o = "$m\HorizonsDev\content\r16\bench\runs\py24b.txt"
New-Item -ItemType Directory -Force "$m\HorizonsDev\content\r16\bench\runs" | Out-Null
& "$env:WINDIR\SysWOW64\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "$m\HorizonsDev\content\r16\staging\SW\_work\py_check\run_py24.ps1" -Script "$m\HorizonsDev\content\r16\bench\py24b.py" -Dir $m -Out $o | Select-Object -Last 1
Get-Content $o | Where-Object { $_ -notmatch '^OK ' }
