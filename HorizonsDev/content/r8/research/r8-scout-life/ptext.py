"""Print English game text for keys. Usage: python ptext.py [-n N] KEY_or_TYPE ...
A TECH_X / BUILDING_X type prints TXT_KEY_<type>_PEDIA (falls back to known variants). Builds a cache on first run."""
import os, re, sys, glob, pickle
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "text_cache.pkl")
if os.path.exists(CACHE):
    T = pickle.load(open(CACHE, "rb"))
else:
    T = {}
    files = glob.glob(MOD + "/Assets/XML/GameText/**/*.xml", recursive=True) + glob.glob(MOD + "/Assets/Modules/**/*GameText*.xml", recursive=True) + glob.glob(MOD + "/Assets/Modules/**/*Text*.xml", recursive=True)
    for fn in set(files):
        try:
            txt = open(fn, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
        for m in re.finditer(r"<TEXT>(.*?)</TEXT>", txt, flags=re.S):
            b = m.group(1)
            tg = re.search(r"<Tag>(.*?)</Tag>", b)
            en = re.search(r"<English>(.*?)</English>", b, flags=re.S)
            if tg and en:
                T[tg.group(1).strip()] = en.group(1).strip()
    pickle.dump(T, open(CACHE, "wb"))
args = sys.argv[1:]
n = 700
if args and args[0] == "-n":
    n = int(args[1]); args = args[2:]
for a in args:
    keys = [a] if a.startswith("TXT_KEY") else ["TXT_KEY_%s_PEDIA" % a, "TXT_KEY_%s_PEDIA" % a.replace("TECH_", "TECH_"), "TXT_KEY_%s" % a]
    for k in keys:
        if k in T:
            s = re.sub(r"\s+", " ", T[k])
            print("## %s :: %s\n%s\n" % (a, k, s[:n]))
            break
    else:
        print("## %s :: (no text)\n" % a)
