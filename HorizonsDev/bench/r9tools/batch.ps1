# Round 9 bench: several go.ps1 keys one after the other (r9-bench).  Before each run: no game process, bench.py state
# clean, C: above 5 GB, and the player's Saves folder holds the same number of files as at the start - otherwise the
# batch stops (runs\batch.log says why).
param([Parameter(Mandatory = $true)][string[]]$Keys)
$Keys = @($Keys | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
$R = $PSScriptRoot
$B = Split-Path $R
$log = "$R\runs\batch.log"
$saves = "$env:USERPROFILE\OneDrive\Documents\My Games\Beyond the Sword\Saves"
function SaveCount { (Get-ChildItem -LiteralPath $saves -Recurse -File -ErrorAction SilentlyContinue | Measure-Object).Count }
$n0 = SaveCount
"{0:HH:mm:ss} batch {1}: Saves folder {2} files" -f (Get-Date), ($Keys -join ','), $n0 | Add-Content $log
foreach ($k in $Keys) {
    if (Get-Process Civ4BeyondSword -ErrorAction SilentlyContinue) { "{0:HH:mm:ss} STOP: a game process runs before {1}" -f (Get-Date), $k | Add-Content $log; break }
    $env:PYTHONIOENCODING = 'utf-8'
    $st = python "$B\bench.py" status | Select-String "state "
    if ($st -notmatch "'dirty': False") { "{0:HH:mm:ss} STOP: bench dirty before {1}: {2}" -f (Get-Date), $k, $st | Add-Content $log; break }
    if ((Get-PSDrive C).Free -lt 5GB) { "{0:HH:mm:ss} STOP: C: below 5 GB before {1}" -f (Get-Date), $k | Add-Content $log; break }
    "{0:HH:mm:ss} start {1}" -f (Get-Date), $k | Add-Content $log
    & "$R\go.ps1" $k
    $n = SaveCount
    "{0:HH:mm:ss} end {1}; Saves folder {2} files" -f (Get-Date), $k, $n | Add-Content $log
    if ($n -ne $n0) { "{0:HH:mm:ss} STOP: the Saves folder count changed {1} -> {2}" -f (Get-Date), $n0, $n | Add-Content $log; break }
}
"{0:HH:mm:ss} batch done" -f (Get-Date) | Add-Content $log
