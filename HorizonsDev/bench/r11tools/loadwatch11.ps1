# loadwatch11.ps1 <run> [-Max SECONDS] [-Every SECONDS]          (r11-timing, 2026-11-29; content\r11\TIMING_R11.md)
# The PC's CPU load beside ONE bench run: every ~Every s one 2-s sample of '\Processor(_Total)\% Processor Time' and
# '\Process(*)\% Processor Time'.  Line per sample in runs\load_<run>.txt:
#   <HH:mm:ss> total <% of the whole PC> civ4 <% of the whole PC> (<% of one core>) others <total - civ4 - Idle-free> top <name:% ...>
# "others" = the sum of every process except Idle, _Total and Civ4BeyondSword, in % of the whole PC (16 logical
# processors here).  Only process NAMES are written.  Ends when the game process has gone for 20 s after it was seen,
# or after Max seconds.
param([Parameter(Mandatory = $true)][string]$Run, [int]$Max = 7200, [int]$Every = 10)
$R = $PSScriptRoot
$out = "$R\runs\load_$Run.txt"
$n = [Environment]::ProcessorCount
"# loadwatch11 $Run start $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') logical processors $n" | Set-Content -Encoding ascii $out
$t0 = Get-Date
$seen = $false
$goneAt = $null
while (((Get-Date) - $t0).TotalSeconds -lt $Max) {
    $ts = Get-Date -Format 'HH:mm:ss'
    try {
        $c = Get-Counter '\Processor(_Total)\% Processor Time', '\Process(*)\% Processor Time' -SampleInterval 2 -MaxSamples 1 -ErrorAction SilentlyContinue
        $tot = ($c.CounterSamples | Where-Object { $_.Path -like '*\processor(_total)\*' }).CookedValue
        $procs = $c.CounterSamples | Where-Object { $_.Path -like '*\process(*' -and $_.InstanceName -ne '_total' -and $_.InstanceName -ne 'idle' }
        $civ = ($procs | Where-Object { $_.InstanceName -like 'civ4beyondsword*' } | Measure-Object -Property CookedValue -Sum).Sum
        if ($null -eq $civ) { $civ = 0 }
        $oth = $procs | Where-Object { $_.InstanceName -notlike 'civ4beyondsword*' }
        $othSum = ($oth | Measure-Object -Property CookedValue -Sum).Sum
        $grp = $oth | Group-Object InstanceName | ForEach-Object { [pscustomobject]@{ n = ($_.Name -replace '#\d+$', ''); v = ($_.Group | Measure-Object -Property CookedValue -Sum).Sum } } |
            Group-Object n | ForEach-Object { [pscustomobject]@{ n = $_.Name; v = ($_.Group | Measure-Object -Property v -Sum).Sum } } | Sort-Object v -Descending | Select-Object -First 4
        $top = ($grp | ForEach-Object { '{0}:{1:N1}' -f $_.n, ($_.v / $n) }) -join ' '
        '{0} total {1:N1} civ4 {2:N1} ({3:N0}) others {4:N1} top {5}' -f $ts, $tot, ($civ / $n), $civ, ($othSum / $n), $top | Add-Content -Encoding ascii $out
    } catch {
        "$ts # sample error $($_.Exception.Message)" | Add-Content -Encoding ascii $out
    }
    $g = Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue
    if ($g) { $seen = $true; $goneAt = $null }
    elseif ($seen) {
        if ($null -eq $goneAt) { $goneAt = Get-Date }
        elseif (((Get-Date) - $goneAt).TotalSeconds -ge 20) { break }
    }
    Start-Sleep -Seconds ([Math]::Max(1, $Every - 2))
}
"# loadwatch11 end $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content -Encoding ascii $out
