# r20 A/B soak series (audit-ai, 2026-12-13). Runs bench runs one after another with the engine now in use.
#   powershell -NoProfile -ExecutionPolicy Bypass -File run_soaks.ps1 -Tag 19b -Runs P_A,P_B,U_A,U_B
# P = progress run (no grant, 200 turns); U = uptake run (era <= 4 granted at turn 30, to turn 130).
# A / B = seed pairs. Map C2C_Pangaea, Standard, Normal speed, Monarch (set by the scenario through seat 0).
param([Parameter(Mandatory = $true)][string]$Tag, [string]$Runs = "P_A,P_B,U_A,U_B")
$j = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
$W = "C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/audit/ai/_work/r20"
Set-Location -LiteralPath $j
$seeds = @{ "A" = @("20261111", "424242"); "B" = @("777", "888"); "C" = @("31415", "27182"); "D" = @("4242", "1313") }
foreach ($r in $Runs.Split(",")) {
    $kind, $s = $r.Split("_")
    $name = "r20${kind}${s}_$Tag"
    $common = @("autorun=1", "quickstart=1", "Map=C2C_Pangaea", "WorldSize=WORLDSIZE_STANDARD", "GameSpeed=GAMESPEED_NORMAL",
        "maprandseed=$($seeds[$s][0])", "syncrandseed=$($seeds[$s][1])", "ctl:scenario=$W/scenarios/r20_soak.py",
        "ctl:scn_ref=$W/ref_buildings.tsv", "ctl:scn_handicap=HANDICAP_MONARCH")
    if ($kind -eq "P") {
        $extra = @("turns=205", "timeout=5400", "ctl:scn_max=200", "ctl:scn_every=20", "ctl:scn_could=50")
    } else {
        $extra = @("turns=135", "timeout=7200", "ctl:scn_max=130", "ctl:scn_every=10", "ctl:scn_could=25", "ctl:scn_grant=30", "ctl:scn_era=4")
    }
    "=== $name start $(Get-Date -Format s)"
    python bench\bench.py run $name @common @extra 2>&1 | Select-Object -Last 2
    "=== $name end $(Get-Date -Format s)"
    $st = Get-Content bench\state.json -Raw
    if ($st -match '"dirty": true') { python bench\bench.py finish 2>&1 | Select-Object -Last 2 }
}
"=== series done $(Get-Date -Format s)"
