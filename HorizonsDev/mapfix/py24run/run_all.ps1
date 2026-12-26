# Runs the dual-interpreter driver for original + patched scripts at both scales under the game's Python 2.4.1
# (32-bit PowerShell host) and under Python 3, then compares the result files.
$ErrorActionPreference = 'Continue'
$d = Split-Path -Parent $MyInvocation.MyCommand.Path
$ps32 = "$env:WINDIR\SysWOW64\WindowsPowerShell\v1.0\powershell.exe"
$env:PYTHONIOENCODING = "utf-8"
$jobs = @(
    @{ s = "C2C_Sol_patched.py";  tag = "patched";  scale = 1 },
    @{ s = "C2C_Sol_original.py"; tag = "original"; scale = 1 },
    @{ s = "C2C_Sol_patched.py";  tag = "patched";  scale = 4 },
    @{ s = "C2C_Sol_original.py"; tag = "original"; scale = 4 },
    @{ s = "C2C_Sol_patched_plus_initfractal.py"; tag = "patchedplusinit"; scale = 1 }
)
foreach ($j in $jobs) {
    $o24 = "out_py24_$($j.tag)_x$($j.scale).txt"
    $o3 = "out_py3_$($j.tag)_x$($j.scale).txt"
    "=== $($j.s) scale x$($j.scale) ==="
    & $ps32 -NoProfile -ExecutionPolicy Bypass -File "$d\run_py24.ps1" -Script $j.s -Out $o24 -Scale $j.scale -Extras 1
    "  py2.4 host exit code: $LASTEXITCODE"
    Push-Location $d
    python py24_driver.py $j.s $o3 terrains.txt $j.scale 1
    Pop-Location
    "  py3 exit code: $LASTEXITCODE"
}
"=== comparison ==="
Push-Location $d
python compare_outputs.py
Pop-Location
