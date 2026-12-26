$S = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\bench\c0run.ps1"
& $S -N 1 -Seed 7001 -Tag b
Start-Sleep 15
& $S -N 2 -Seed 7002
Start-Sleep 15
& $S -N 3 -Seed 7003 -Regen
