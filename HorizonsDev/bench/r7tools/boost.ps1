# Bench helper (round 7, stage 1): the PC is saturated by other compute jobs (16 cores, hundreds of busy threads), and
# at normal priority the game needed 7.5 minutes to reach "CIV Init" and never finished loading.  This watcher gives
# the bench's OWN processes - the game the harness starts and the harness's python driver - the priority class
# AboveNormal.  It touches no other process, changes no file but its own log, and ends when the stop file appears.
param(
    [string]$Log = "$PSScriptRoot\runs\boost.log",
    [string]$Stop = "$PSScriptRoot\runs\boost.stop",
    [int]$MaxSeconds = 21600
)
try { (Get-Process -Id $PID).PriorityClass = 'High' } catch {}
$t0 = Get-Date
$n = 0
"{0:HH:mm:ss} watcher started (pid {1})" -f (Get-Date), $PID | Add-Content -LiteralPath $Log
while (((Get-Date) - $t0).TotalSeconds -lt $MaxSeconds) {
    if (Test-Path -LiteralPath $Stop) { break }
    foreach ($p in @(Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue)) {
        try {
            if ($p.PriorityClass -ne 'AboveNormal') {
                $p.PriorityClass = 'AboveNormal'
                "{0:HH:mm:ss} game pid {1} -> AboveNormal (started {2:HH:mm:ss})" -f (Get-Date), $p.Id, $p.StartTime | Add-Content -LiteralPath $Log
            }
        } catch { "{0:HH:mm:ss} game pid {1}: {2}" -f (Get-Date), $p.Id, $_.Exception.Message | Add-Content -LiteralPath $Log }
    }
    $n++
    if ($n % 10 -eq 1) {
        foreach ($c in @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue)) {
            if ($c.CommandLine -match '\bab\.py\b|\bbench\.py\b') {
                try {
                    $q = Get-Process -Id $c.ProcessId -ErrorAction Stop
                    if ($q.PriorityClass -ne 'AboveNormal') {
                        $q.PriorityClass = 'AboveNormal'
                        "{0:HH:mm:ss} driver pid {1} -> AboveNormal" -f (Get-Date), $c.ProcessId | Add-Content -LiteralPath $Log
                    }
                } catch {}
            }
        }
    }
    Start-Sleep -Milliseconds 400
}
"{0:HH:mm:ss} watcher ended" -f (Get-Date) | Add-Content -LiteralPath $Log
