"""q.py [-t|-p|-c|-n|-x] words...
 -t  : tech names containing any word (enabled only; prints x, era, OR, AND, required_by)
 -tx : exact tech display names (one per argument)
 -p  : techs whose PEDIA contains the word (enabled only; prints name x and a 100-char snippet)
 -c  : content (buildings/units/civics/...) whose name or type contains the word (not dead), with tech
 -n  : exact-name collision check of each argument against every short English text + names registry r9 + r8 plan
"""
import sys, os, csv, re
here = os.path.dirname(os.path.abspath(__file__))
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
mode, args = sys.argv[1], sys.argv[2:]
T = list(csv.reader(open(here + "/techs_live.tsv", encoding="utf-8"), delimiter="\t"))[1:]
def trow(r):
    return "%s [%s] x%s y%s %s | OR: %s | AND: %s | REQ_BY: %s" % (r[1], r[0], r[3], r[4], r[2][:5], r[6], r[7], r[8])
if mode == "-t":
    for w in args:
        hits = [r for r in T if r[5] == "0" and (w.lower() in r[1].lower() or w.upper() in r[0])]
        print("== %s (%d)" % (w, len(hits)))
        for r in hits[:30]:
            print("  " + trow(r))
elif mode == "-tx":
    for w in args:
        hits = [r for r in T if r[1].lower() == w.lower() or r[0] == w]
        if not hits:
            print("!! not found", w)
        for r in hits:
            print(("DISABLED " if r[5] == "1" else "") + trow(r))
elif mode == "-p":
    P = list(csv.reader(open(here + "/pedia_live.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    for w in args:
        hits = [r for r in P if len(r) > 4 and r[3] == "0" and re.search(w, r[4], flags=re.I)]
        print("== %s (%d)" % (w, len(hits)))
        for r in hits[:25]:
            m = re.search(w, r[4], flags=re.I)
            print("  %s x%s: ...%s..." % (r[1], r[2], r[4][max(0, m.start() - 50):m.end() + 50]))
elif mode == "-c":
    C = list(csv.reader(open(here + "/content_live.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))[1:]
    for w in args:
        hits = [r for r in C if r[6] == "" and (w.lower() in r[2].lower() or w.upper() in r[1])]
        print("== %s (%d)" % (w, len(hits)))
        for r in hits[:30]:
            print("  %-11s %-40s %-38s %s %s" % (r[0], r[1][:40], r[2][:38], r[3], r[4]))
elif mode == "-n":
    names = {}
    for l in open(here + "/texts_live.tsv", encoding="utf-8"):
        if "\t" in l:
            k, v = l.rstrip("\n").split("\t", 1)
            names.setdefault(v.lower(), []).append(k)
    for r in csv.reader(open(MOD + "/HorizonsDev/content/r9/names_existing_r9.tsv", encoding="utf-8"), delimiter="\t"):
        if len(r) > 2:
            names.setdefault(r[2].lower(), []).append(r[0] + ":" + r[1])
    for r in csv.reader(open(MOD + "/HorizonsDev/content/r8/TECH_PLAN_R8.tsv", encoding="utf-8"), delimiter="\t"):
        if len(r) > 2:
            names.setdefault(r[2].lower(), []).append("r8plan:" + r[1])
    types = set(r[0] for r in T)
    for w in args:
        hit = names.get(w.lower())
        print("%-34s %s" % (w, ("COLLIDES " + ",".join(hit[:4])) if hit else "free"))
