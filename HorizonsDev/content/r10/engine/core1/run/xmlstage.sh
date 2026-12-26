#!/bin/sh
# xmlstage.sh in|out: put run B's two XML files into the mod or take them out again (r10-bench, 2026-11-16).
#   in : back up CIV4GameOptionInfos.xml (once, with its time) to run\backup\, copy core1\xml\CIV4GameOptionInfos.xml over
#        it, copy Horizons_GE_CIV4GameText.xml into Assets\XML\GameText\Modules\Horizons\
#   out: restore the option file from the backup (with its time), delete the text file, print both sha1 values
MOD="C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
C1="$MOD/HorizonsDev/content/r10/engine/core1"
OPT="$MOD/Assets/XML/GameInfo/CIV4GameOptionInfos.xml"
TXT="$MOD/Assets/XML/GameText/Modules/Horizons/Horizons_GE_CIV4GameText.xml"
BAK="$C1/run/backup/CIV4GameOptionInfos.xml.live"
if tasklist | grep -qi civ4beyond; then echo "the game is running - nothing changed"; exit 1; fi
mkdir -p "$C1/run/backup"
case "$1" in
in)
  [ -f "$BAK" ] || cp -p "$OPT" "$BAK"
  cp "$C1/xml/CIV4GameOptionInfos.xml" "$OPT"
  cp "$C1/xml/Horizons_GE_CIV4GameText.xml" "$TXT"
  echo "staged: option file $(sha1sum "$OPT" | cut -c1-12), text file $(sha1sum "$TXT" | cut -c1-12)";;
out)
  cp -p "$BAK" "$OPT"
  rm -f "$TXT"
  echo "restored: option file $(sha1sum "$OPT" | cut -c1-12) (live backup $(sha1sum "$BAK" | cut -c1-12)), text file present: $([ -f "$TXT" ] && echo yes || echo no)";;
*) echo "usage: xmlstage.sh in|out"; exit 2;;
esac
