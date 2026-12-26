# r20 A/B series over several engines (audit-ai, 2026-12-13): for each "engine:run" pair, switch the DLL with
# engine\dllswap.py use <engine> (game closed between runs) and run run_soaks.ps1 for that one run, tagged by the engine.
#   powershell -NoProfile -ExecutionPolicy Bypass -File run_ab.ps1 -Pairs "rebuilt20-rc3a:U_A,rebuilt20-rc3b:U_A"
param([Parameter(Mandatory = $true)][string]$Pairs, [string]$Log = "C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\audit\ai\_work\r20\series_ab.log")
$E = "C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\engine"
$S = "C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\audit\ai\_work\r20\run_soaks.ps1"
foreach ($p in $Pairs.Split(",")) {
    $eng, $run = $p.Split(":")
    $tag = $eng.Replace("rebuilt", "")
    Push-Location $E
    $sw = python dllswap.py use $eng 2>&1 | Select-Object -Last 1
    Pop-Location
    "=== engine $eng ($sw) run $run tag $tag $(Get-Date -Format s)" | Out-File -Append -Encoding utf8 $Log
    powershell -NoProfile -ExecutionPolicy Bypass -File $S -Tag $tag -Runs $run 2>&1 | Out-File -Append -Encoding utf8 $Log
}
"=== ab done $(Get-Date -Format s)" | Out-File -Append -Encoding utf8 $Log
