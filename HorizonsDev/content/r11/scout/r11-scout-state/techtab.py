"""Round 11 scout (r11-scout-state): live tech table from the INSTALLED XML (core + every module tech file),
comment-blanked, display names from the live GameText (<Tag>/<English>), plus the pedia text for synonym search.
Outputs (next to this script): techs_live.tsv, pedia_live.tsv, texts_live.tsv (all short English strings)."""
import re, os, glob
MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
here = os.path.dirname(os.path.abspath(__file__))

def strip(s):
    return re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s, flags=re.S)

eng = {}
for f in glob.glob(MOD + "/Assets/**/*.xml", recursive=True):
    fn = os.path.basename(f).lower()
    if "text" not in fn and "pedia" not in fn:
        continue
    s = strip(open(f, encoding="utf-8", errors="replace").read())
    for m in re.finditer(r"<Tag>\s*(.*?)\s*</Tag>\s*<English>(.*?)</English>", s, flags=re.S):
        v = m.group(2)
        v2 = re.search(r"<Text>(.*?)</Text>", v, flags=re.S)
        if v2:
            v = v2.group(1)
        eng[m.group(1)] = re.sub(r"\s+", " ", v).strip()

techs, order = {}, []
for f in glob.glob(MOD + "/Assets/**/*TechInfos*.xml", recursive=True):
    s = strip(open(f, encoding="utf-8", errors="replace").read())
    for m in re.finditer(r"<TechInfo>(.*?)</TechInfo>", s, flags=re.S):
        b = m.group(1)
        tm = re.search(r"<Type>(.*?)</Type>", b)
        if not tm:
            continue
        t = tm.group(1)
        g = lambda tag: (re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S) or [None, ""])[1].strip()
        def lst(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S)
            return re.findall(r"(TECH_[A-Z0-9_]+)", mm.group(1)) if mm else []
        d = techs.get(t, {})
        if t not in techs:
            order.append(t)
        for k, v in (("era", g("Era").replace("C2C_ERA_", "")), ("x", g("iGridX")), ("y", g("iGridY")),
                     ("cost", g("iCost")), ("dis", g("bDisable")), ("desc", g("Description")),
                     ("pedia", g("Civilopedia"))):
            if v:
                d[k] = v
        o, a = lst("OrPreReqs"), lst("AndPreReqs")
        if o or "orp" not in d:
            d["orp"] = o
        if a or "andp" not in d:
            d["andp"] = a
        d.setdefault("src", []).append(os.path.relpath(f, MOD + "/Assets").replace("\\", "/"))
        techs[t] = d
nm = lambda t: eng.get(techs.get(t, {}).get("desc", ""), t)
req = {t: [] for t in techs}
for t, d in techs.items():
    for p in d["orp"] + d["andp"]:
        if p in req:
            req[p].append(t)
with open(here + "/techs_live.tsv", "w", encoding="utf-8") as out, open(here + "/pedia_live.tsv", "w", encoding="utf-8") as pe:
    out.write("type\tname\tera\tx\ty\tdis\tor\tand\trequired_by\tsrc\n")
    for t in order:
        d = techs[t]
        dis = "1" if d.get("dis", "0") in ("1", "true") else "0"
        n = lambda L: "; ".join(nm(p) for p in L)
        out.write("\t".join([t, nm(t), d.get("era", ""), d.get("x", ""), d.get("y", ""), dis, n(d["orp"]),
                             n(d["andp"]), n(req[t]), ",".join(d["src"])]) + "\n")
        pe.write("\t".join([t, nm(t), d.get("x", ""), dis, eng.get(d.get("pedia", ""), "")[:3000]]) + "\n")
with open(here + "/texts_live.tsv", "w", encoding="utf-8") as tx:
    for k, v in eng.items():
        if len(v) < 80:
            tx.write(k + "\t" + v + "\n")
print(len(techs), "techs;", sum(1 for d in techs.values() if d.get("dis", "0") in ("1", "true")), "disabled;", len(eng), "texts")
