#!/bin/sh
# p1.sh: Parity 2 run P1 - rebuilt7h det1 (15 turns, e1_detdump.py) with the option entry + text installed; the XML is
# taken out and rebuilt7g put back at once.  (r10-bench, 2026-11-17)
R="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r10/engine/core1/run"
sh "$R/xmlstage.sh" in || exit 1
sh "$R/n2run.sh" p1_7h_xml rebuilt7h e1_detdump.py turns=15
sh "$R/xmlstage.sh" out
echo "P1 END"
