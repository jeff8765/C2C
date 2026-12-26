# phase_timing.ps1 -Phase a1|b|a2 [-Save recal|orig] [-Only P1,P2,G,L]     (r11-timing, 2026-11-29)
# One phase of the round-11 timing (content\r11\TIMING_R11.md): the runs r11t_<phase>_p1, _p2, _g, _l in this order,
# each through go_timing.ps1 (same options in every phase), 30 s apart.  Stops the sequence (and runs bench.py finish)
# when a run did not end with the bench's "settings restored" report or a game process is still there.
# Progress lines in runs\phase_<phase>.txt.
param([Parameter(Mandatory = $true)][string]$Phase, [string]$Save = 'recal', [string]$Only = 'P1,P2,G,L')
$R = $PSScriptRoot
$B = Split-Path $R -Parent
$log = "$R\runs\phase_$Phase.txt"
function Note([string]$s) { "$(Get-Date -Format 'HH:mm:ss') $s" | Add-Content -Encoding ascii $log }
Note "phase $Phase start (save $Save, runs $Only)"
foreach ($k in $Only.Split(',')) {
    $run = "r11t_${Phase}_$($k.ToLower())"
    $kind = $k.Substring(0, 1)
    if (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue) { Note "STOP: a game process exists before $run"; break }
    Note "$run ($kind) start"
    try { & "$R\go_timing.ps1" -Run $run -Kind $kind -Save $Save } catch { Note "$run launcher error: $($_.Exception.Message)" }
    $out = "$R\runs\$run.out"
    $txt = if (Test-Path -LiteralPath $out) { Get-Content -LiteralPath $out -Raw } else { '' }
    $st = ([regex]::Match($txt, '(DONE|TIMEOUT|GAME EXITED|FATAL|FRONT FAILED) after \d+ s')).Value
    Note "$run end: $st"
    if ($txt -notmatch 'settings restored' -or (Get-Process -Name Civ4BeyondSword -ErrorAction SilentlyContinue)) {
        Note "STOP: $run did not end cleanly - bench.py finish"
        Push-Location $B; python bench.py finish *>> $log; Pop-Location
        break
    }
    if ($txt -match 'PLAYER SAVE') { Note "STOP: $run reported a PLAYER SAVE line"; break }
    if ($st -notlike 'DONE*') { Note "WARNING: $run ended $st" }
    Start-Sleep -Seconds 30
}
Note "phase $Phase end"
