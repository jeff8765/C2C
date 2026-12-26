# Build the live tech table (core + Horizons module), comment-blanked, with English names and dependents.
# Output: techs_live.tsv next to this script.
import re, os, glob, sys
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "techs_live.tsv")

def strip_comments(s):
    return re.sub(r"<!--.*?-->", "", s, flags=re.S)

def read(p):
    with open(p, "rb") as f:
        b = f.read()
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except Exception:
            pass

files = [MOD + "/Assets/XML/Technologies/CIV4TechInfos.xml", MOD + "/Assets/Modules/Horizons/Horizons_TX_CIV4TechInfos.xml"]
techs = {}
order = []
for p in files:
    s = strip_comments(read(p))
    for m in re.finditer(r"<TechInfo>(.*?)</TechInfo>", s, flags=re.S):
        b = m.group(1)
        def g(tag):
            mm = re.search(r"<%s>(.*?)</%s>" % (tag, tag), b, flags=re.S)
            return mm.group(1).strip() if mm else ""
        t = g("Type")
        orp = re.search(r"<OrPreReqs>(.*?)</OrPreReqs>", b, flags=re.S)
        andp = re.search(r"<AndPreReqs>(.*?)</AndPreReqs>", b, flags=re.S)
        orl = re.findall(r"<PrereqTech>(.*?)</PrereqTech>", orp.group(1)) if orp else []
        andl = re.findall(r"<PrereqTech>(.*?)</PrereqTech>", andp.group(1)) if andp else []
        rec = dict(type=t, desc=g("Description"), era=g("Era").replace("C2C_ERA_", ""), x=g("iGridX"), y=g("iGridY"),
                   dis=g("bDisable") or "0", cost=g("iCost"), orl=orl, andl=andl, src=os.path.basename(p))
        if t in techs:
            print("dup", t)
        techs[t] = rec
        order.append(t)

# English texts
keys = set(r["desc"] for r in techs.values())
txt = {}
for p in glob.glob(MOD + "/Assets/XML/GameText/**/*.xml", recursive=True):
    s = strip_comments(read(p))
    for m in re.finditer(r"<TEXT>\s*<Tag>(.*?)</Tag>(.*?)</TEXT>", s, flags=re.S):
        k = m.group(1).strip()
        if k in keys and k not in txt:
            e = re.search(r"<English>(.*?)</English>", m.group(2), flags=re.S)
            if e:
                v = e.group(1)
                v2 = re.search(r"<Text>(.*?)</Text>", v, flags=re.S)
                if v2:
                    v = v2.group(1)
                txt[k] = v.strip()

deps = {}
for t, r in techs.items():
    for q in r["orl"]:
        deps.setdefault(q, []).append(t + "(o)")
    for q in r["andl"]:
        deps.setdefault(q, []).append(t + "(a)")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("type\tname\tera\tx\ty\tdis\tcost\tor\tand\trequired_by\tsrc\n")
    for t in sorted(order, key=lambda t: (int(techs[t]["x"] or 0), int(techs[t]["y"] or 0))):
        r = techs[t]
        f.write("\t".join([t, txt.get(r["desc"], "?" + r["desc"]), r["era"], r["x"], r["y"], r["dis"], r["cost"],
                           " ".join(r["orl"]), " ".join(r["andl"]), " ".join(deps.get(t, [])), r["src"]]) + "\n")
print(len(techs), "techs;", sum(1 for r in techs.values() if r["dis"] == "1"), "disabled; missing names:",
      sum(1 for r in techs.values() if r["desc"] not in txt))
