import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/engine/savetools")
import c2csave, save_rows
path = sys.argv[1]
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
seen = set()
for cls in ("CvPlayer::write", "CvCity::write"):
	for start, end in save_rows.objects(raw, cls):
		for name, t, off, n in save_rows.elements(raw, start, end, names):
			if ("apital" in name or "Palace" in name) and name not in seen:
				seen.add(name)
				print(cls, name, t, n)
		break
