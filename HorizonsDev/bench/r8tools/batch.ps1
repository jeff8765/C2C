# Round 8 bench owner: run several go.ps1 keys one after the other (never two games at once) and log each start / end
# to runs\batch.log.  Before each run the bench state must be clean (bench.py status: dirty False, no game running);
# otherwise the batch stops.  A file runs\batch.stop stops it after the current run.  At the end the engine that was in
# use when the batch started is put back (dllswap.py use <it>) - rebuilt7g since round 8 is installed.
#   powershell -File batch.ps1 -Keys V1,MK11,V2
param([Parameter(Mandatory = $true)][string[]]$Keys)
$Keys = @(($Keys -join ',') -split ',' | Where-Object { $_.Trim() } | ForEach-Object { $_.Trim() })
$R = $PSScriptRoot
$HZ = Split-Path (Split-Path $R)
$log = "$R\runs\batch.log"
$stop = "$R\runs\batch.stop"
function L([string]$s) {
    for ($i = 0; $i -lt 20; $i++) {
        try { "{0:HH:mm:ss} {1}" -f (Get-Date), $s | Add-Content -LiteralPath $log -ErrorAction Stop; return } catch { Start-Sleep -Milliseconds 300 }
    }
}
# a batch started while another one runs waits for it (one game at a time)
while (@(Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -match 'batch\.ps1' }).Count -gt 0) {
    Start-Sleep -Seconds 10
}
Remove-Item -LiteralPath $stop -ErrorAction SilentlyContinue
# the engine in use now is the one to put back at the end (since 2026-11-15 15:46: rebuilt7g, with round 8 installed)
$engine0 = ((& python "$HZ\engine\dllswap.py" status 2>&1 | Out-String) -split "`n" | Where-Object { $_ -match '^in use: (\S+)' } | ForEach-Object { $Matches[1] } | Select-Object -First 1)
if (-not $engine0 -or $engine0 -eq 'unknown') { $engine0 = 'rebuilt7g' }
L ("BATCH START " + ($Keys -join ',') + " (engine in use: $engine0)")
foreach ($k in $Keys) {
    if (Test-Path -LiteralPath $stop) { L "BATCH STOPPED by the stop file before $k"; break }
    $free = (Get-PSDrive C).Free
    if ($free -lt 3GB) {
        # 2026-11-15 11:45 the drive ran full during a run (driver died, settings left swapped): never start on a full disk
        L ("BATCH STOPPED before {0}: only {1:n0} MB free on C:" -f $k, ($free / 1MB))
        break
    }
    $st = & python "$HZ\bench\bench.py" status 2>&1 | Out-String
    if ($st -notmatch "'dirty': False" -or (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue)) {
        L "BATCH STOPPED before ${k}: bench not clean ($($st.Trim() -replace '\s+', ' '))"
        break
    }
    $busy = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -notmatch 'ab\.py|bench\.py|waitrun' }).Count
    L "RUN $k start (other python processes: $busy)"
    $t0 = Get-Date
    try { & "$R\go.ps1" -Run $k } catch { L "RUN $k threw: $($_.Exception.Message)" }
    L ("RUN {0} end after {1:n0} s" -f $k, ((Get-Date) - $t0).TotalSeconds)
}
& python "$HZ\engine\dllswap.py" use $engine0 2>&1 | ForEach-Object { L "dllswap: $_" }
L "BATCH END"
