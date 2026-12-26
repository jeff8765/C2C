# Round 8 bench owner: safety net for unattended runs (2026-11-15 11:45 the C: drive ran full, the driver of run
# r8b_units died on a failed print and left the player's settings swapped until "bench.py finish" ran by hand).
# Every 5 s:
#   * free space on C: below 400 MB while a run is going -> runs\batch.stop (no next run), the run's drivers are stopped
#     and "bench.py finish" puts the player's settings back at once;
#   * the bench state is dirty (a run is going) but no driver (ab.py / bench.py run) has been alive for 60 s -> finish.
# Touches no other process.  Log: runs\guard.log.  Ends after -MaxSeconds or when runs\guard.stop exists.
param([int]$MaxSeconds = 43200)
$R = $PSScriptRoot
$B = Split-Path $R
$log = "$R\runs\guard.log"
$stop = "$R\runs\guard.stop"
function L([string]$s) { try { "{0:HH:mm:ss} {1}" -f (Get-Date), $s | Add-Content -LiteralPath $log -ErrorAction Stop } catch {} }
function Dirty() {
    try { return ((Get-Content -LiteralPath "$B\state.json" -Raw -ErrorAction Stop) -match '"dirty":\s*true') } catch { return $false }
}
function Drivers() {
    return @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match '(ab\.py|bench\.py\s+run)\s' })
}
function Finish([string]$why) {
    L "ACTION: $why"
    New-Item -ItemType File -Force -Path "$R\runs\batch.stop" | Out-Null
    foreach ($d in Drivers) { & taskkill /PID $d.ProcessId /F 2>&1 | Out-Null; L "  driver $($d.ProcessId) stopped" }
    $out = & python "$B\bench.py" finish 2>&1 | Out-String
    L ("  bench.py finish: " + ($out.Trim() -replace '\s+', ' '))
}
$t0 = Get-Date
$noDriverSince = $null
L "guard started (pid $PID)"
while (((Get-Date) - $t0).TotalSeconds -lt $MaxSeconds -and -not (Test-Path -LiteralPath $stop)) {
    $free = (Get-PSDrive C).Free
    $dirty = Dirty
    if ($dirty) {
        if ($free -lt 400MB) {
            Finish ("free space on C: {0:n0} MB during a run" -f ($free / 1MB))
            Start-Sleep -Seconds 30
            continue
        }
        if ((Drivers).Count -eq 0) {
            if ($null -eq $noDriverSince) { $noDriverSince = Get-Date }
            elseif (((Get-Date) - $noDriverSince).TotalSeconds -gt 60) {
                Finish "the bench is dirty and no driver has been alive for 60 s"
                $noDriverSince = $null
            }
        } else { $noDriverSince = $null }
    } else { $noDriverSince = $null }
    Start-Sleep -Seconds 5
}
L "guard ended"
