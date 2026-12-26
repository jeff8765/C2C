# loop6.ps1 <run> [-Max 520] [-Step w6step.py]: send the step command again and again for at most Max seconds
# (foreground wait loops stay under 9 minutes); a TURN answer waits for its cost.log line, a PIC answer for the shots.
param([Parameter(Mandatory = $true)][string]$Run, [int]$Max = 520, [string]$Step = "w6step.py", [string]$Pic = "w6gpic.py", [int]$Until = 88)
$R16 = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16"
$o = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\bench\out\$Run"
Set-Location $R16
$t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt $Max) {
    if (-not (Get-Process Civ4BeyondSword -ErrorAction SilentlyContinue)) { "GAME GONE"; break }
    $a = (python look\bench\send.py $Run "bench\cmds\$Step" 90) -join " "
    if ($a -match "READY (\d+)") {
        python bench\popfix.py3 $Run 20
        $a = (python look\bench\send.py $Run "bench\cmds\$Pic" 90) -join " "
    }
    if ($a -match "PIC (\d+)") {
        "PIC $($Matches[1]) : $a"
        python look\bench\send.py $Run wait 200 | Select-Object -Last 1
        if ($Matches[1] -eq "5") { "ALL STAGES"; break }
    } elseif ($a -match "TURN (\d+) fields (\d+)") {
        $tn = [int]$Matches[1]; $nf = [int]$Matches[2]
        $t1 = Get-Date
        while (((Get-Date) - $t1).TotalSeconds -lt 120) {
            $l = Get-Content "$o\cost.log" -ErrorAction SilentlyContinue
            if ($l -match "^T $tn ") { break }
            Start-Sleep 2
        }
    } else { "ANSWER: $a"; break }
}
"loop ended after $([int]((Get-Date) - $t0).TotalSeconds) s"
