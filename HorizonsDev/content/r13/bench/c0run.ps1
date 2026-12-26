# C0: one fresh Ice Age world (r13-bench). -N 1|2|3 -Seed n [-Regen]
param([int]$N, [int]$Seed, [switch]$Regen, [string]$Tag = "")
$W = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench"
$sv = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/bench/saves/C0_w$N.CivBeyondSwordSave"
$ex = "maprandseed=$Seed,syncrandseed=$Seed,GameOptions=000100001111100000000001101100000001000000000001000000110100100000000000000000110010000000000001,autorun=0,ctl:revpopup=0,ctl:scn_human=1,ctl:scn_handicap=HANDICAP_CHIEFTAIN,ctl:scn_civs=18,ctl:scn_mode=ice,ctl:scn_turns=3,ctl:scn_seed=$Seed,ctl:scn_save=$sv"
$turns = 8
if ($Regen) { $ex = $ex + ",ctl:scn_regen=1,ctl:scn_grant=6,ctl:scn_max=150"; $turns = 160 }
& "$W\go13.ps1" -Run "r13_C0w$N$Tag" -Kind RIVALS -Scenario "$W\scenarios\r13_C0_world.py" -Turns $turns -Timeout 3000 -Extra $ex
