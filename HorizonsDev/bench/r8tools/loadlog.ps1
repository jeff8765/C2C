# Round 8 bench owner: every 30 s one line in runs\load.log - total CPU load of the PC, the CPU used by OTHER python
# processes (the painters' renders; the bench's own ab.py / bench.py / waitrun / waitbatch are left out) and by the
# game, so that each timing can say whether renders were running.  Reads process lists only.  Ends after -MaxSeconds or
# when runs\loadlog.stop exists.
param([int]$MaxSeconds = 28800)
$R = $PSScriptRoot
$log = "$R\runs\load.log"
$stop = "$R\runs\loadlog.stop"
$ncpu = [Environment]::ProcessorCount
$prev = @{}
$t0 = Get-Date
"{0:HH:mm:ss} loadlog started (pid {1}, {2} logical CPUs)" -f (Get-Date), $PID, $ncpu | Add-Content -LiteralPath $log
while (((Get-Date) - $t0).TotalSeconds -lt $MaxSeconds -and -not (Test-Path -LiteralPath $stop)) {
    $now = Get-Date
    $bench = @{}
    foreach ($c in @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue)) {
        if ($c.CommandLine -match 'ab\.py|bench\.py|waitrun|waitbatch|fpcmp') { $bench[[int]$c.ProcessId] = 1 }
    }
    $other = 0.0; $game = 0.0; $nOther = 0
    $cur = @{}
    foreach ($p in @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(python|Civ4BeyondSword)$' })) {
        $cpu = 0.0
        try { $cpu = $p.CPU } catch {}
        $cur[$p.Id] = $cpu
        $d = 0.0
        if ($prev.ContainsKey($p.Id)) { $d = $cpu - $prev[$p.Id] }
        if ($p.ProcessName -eq 'Civ4BeyondSword') { $game += $d }
        elseif (-not $bench.ContainsKey($p.Id)) { $other += $d; if ($d -gt 1) { $nOther++ } }
    }
    $prev = $cur
    $tot = -1
    try { $tot = [math]::Round((Get-Counter '\Processor(_Total)\% Processor Time' -ErrorAction Stop).CounterSamples[0].CookedValue) } catch {}
    # the game's memory (a 32-bit process: about 4 GB of address space at most)
    $mem = ''
    foreach ($g in @(Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue)) {
        $mem = " | game memory: private {0:n0} MB, virtual {1:n0} MB, working set {2:n0} MB" -f ($g.PrivateMemorySize64 / 1MB), ($g.VirtualMemorySize64 / 1MB), ($g.WorkingSet64 / 1MB)
    }
    ("{0:HH:mm:ss} total {1}% | other python {2:n1} CPU-s in 30 s ({3} busy processes) | game {4:n1} CPU-s" -f $now, $tot, $other, $nOther, $game) + $mem | Add-Content -LiteralPath $log
    Start-Sleep -Seconds 30
}
"{0:HH:mm:ss} loadlog ended" -f (Get-Date) | Add-Content -LiteralPath $log
