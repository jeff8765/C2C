"""Read-only dump + checks of story batches Z? (round 8). Usage: python dump_stories.py ZD [ZE ...]"""
import sys, os, re, csv
import xml.etree.ElementTree as ET

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
NS = "{x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml}"
ERAS = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION",
        "NANOTECH", "TRANSHUMAN", "STELLAR"]
LIFE = ERAS[:10] + ["GALACTIC"]
GOLD_ENV = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}


def strip(t):
    return t.split("}")[-1]


def plan():
    d = {}
    with open(os.path.join(HZ, "content", "r8", "TECH_PLAN_R8.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            d[row["type"]] = row
    return d


def texts(b):
    p = os.path.join(HZ, "staging", b, "XML", "GameText", "Modules", "Horizons", "Horizons_%s_CIV4GameText.xml" % b)
    raw = open(p, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"<Tag>(.*?)</Tag>\s*<English>(.*?)</English>", raw, re.S):
        out[m.group(1)] = m.group(2)
    return out, raw


def el(e):
    return {strip(c.tag): c for c in e}


def main():
    P = plan()
    probs = []
    for b in sys.argv[1:]:
        base = os.path.join(HZ, "staging", b, "Modules", "Horizons")
        trig = ET.parse(os.path.join(base, "Horizons_%s_CIV4EventTriggerInfos.xml" % b)).getroot()
        evs = ET.parse(os.path.join(base, "Horizons_%s_CIV4EventInfos.xml" % b)).getroot()
        T, raw = texts(b)
        # text checks
        for k, v in T.items():
            bad = [c for c in v if ord(c) > 126]
            if bad:
                probs.append("%s nonascii %r" % (k, bad))
            for pat in ("%", "&", "<", ">", "--"):
                vv = re.sub(r"%s\d_[a-z_]+|%d\d?", "", v)  # placeholders
                vv = re.sub(r"\[[A-Z_:0-9]+\]", "", vv)
                if pat in vv:
                    probs.append("%s has %r: %s" % (k, pat, v[:80]))
        evmap = {}
        for e in evs.iter(NS + "EventInfo"):
            evmap[e.find(NS + "Type").text] = e
        for t in trig.iter(NS + "EventTriggerInfo"):
            ty = t.find(NS + "Type").text
            f = {strip(c.tag): c for c in t}
            tech = [x.text for x in t.find(NS + "AndPreReqs")]
            obs = [x.text for x in t.find(NS + "ObsoleteTechs")] if t.find(NS + "ObsoleteTechs") is not None else []
            nn = int(re.match(r"EVENTTRIGGER_HZ_Z[A-Z]_E(\d\d)_", ty).group(1))
            row = P.get(tech[0])
            era = ERAS.index(row["era"]) if row else -1
            exp_obs = [] if era >= 9 else (["TECH_%s_LIFESTYLE" % LIFE[era + 2]] if era >= 0 else ["?"])
            flags = []
            if era != nn:
                flags.append("ERA MISMATCH plan=%s(%d) type=%d" % (row and row["era"], era, nn))
            if obs != exp_obs:
                flags.append("OBS %s expected %s" % (obs, exp_obs))
            for tag, want in (("iWeight", "-1"), ("iPercentGamesActive", "100"), ("bPickCity", "1"),
                              ("PythonCanDo", "hzCrescendoStoryTurn")):
                if tag not in f or f[tag].text != want:
                    flags.append("%s=%s" % (tag, f[tag].text if tag in f else None))
            if "bRecurring" in f and f["bRecurring"].text != "0":
                flags.append("RECURRING")
            if "bGlobal" in f and f["bGlobal"].text != "0":
                flags.append("GLOBAL")
            for k in f:
                if k in ("BuildingsRequired", "OrPreReqs", "PrereqEvents", "Civic", "bTeam"):
                    flags.append("tag " + k)
            extra = []
            if "iNumPlotsRequired" in f:
                extra.append("plots=%s %s bOwn=%s" % (f["iNumPlotsRequired"].text,
                             [x.text for x in f["TerrainsRequired"]] if "TerrainsRequired" in f else None,
                             f["bOwnPlot"].text if "bOwnPlot" in f else None))
            print("=" * 110)
            print("%s  tech=%s era=%s(%d) obs=%s pop=%s %s %s" % (ty, tech, row and row["era"], era, obs,
                  f.get("iMinPopulation").text if "iMinPopulation" in f else None, " ".join(extra), " ".join(flags)))
            if flags:
                probs.append(ty + " " + " ".join(flags))
            print("  NEWS:", T.get("TXT_KEY_" + ty[len("EVENT"):].replace("TRIGGER_HZ", "TRIGGER_HZ"), T.get("TXT_KEY_" + ty)))
            tt = t.find(NS + "TriggerTexts")
            for x in tt:
                k = x.find(NS + "Text").text
                print("  POPUP:", T.get(k, "MISSING " + k))
            evlist = [x.text for x in t.find(NS + "Events")]
            free = 0
            for en in evlist:
                e = evmap.get(en)
                if e is None:
                    probs.append("missing event " + en)
                    continue
                fe = {strip(c.tag): c for c in e}
                eff = []
                cost = False
                for k, c in fe.items():
                    if k in ("Type", "Description", "Button", "iAIValue"):
                        continue
                    if k == "FreeSpecialistCounts":
                        eff.append("spec " + ",".join(x.find(NS + "SpecialistType").text + "x" + x.find(NS + "iFreeSpecialistCount").text for x in c))
                    elif len(c):
                        eff.append(k + "[...]")
                    else:
                        eff.append("%s=%s" % (k, c.text))
                    if k in ("iTechPercent", "iFood", "iFoodPercent", "BuildingExtraHappies", "BuildingExtraHealths",
                             "BuildingExtraYields", "BuildingExtraCommerces", "Tech", "Building", "AdditionalEvents",
                             "PythonCallback"):
                        probs.append("%s forbidden tag %s" % (en, k))
                if "iGold" in fe and int(fe["iGold"].text) < 0:
                    cost = True
                    if "iRandomGold" in fe and int(fe["iRandomGold"].text) > 0:
                        probs.append(en + " random gold sign")
                if "iGold" in fe and "bGameSpeedScale" not in fe:
                    probs.append(en + " gold w/o speed scale")
                if "iGold" in fe and int(fe["iGold"].text) > 0:
                    tot = int(fe["iGold"].text) + int(fe["iRandomGold"].text if "iRandomGold" in fe else 0)
                    if tot > GOLD_ENV[nn] * 1.0:
                        probs.append("%s gold %d > env %d" % (en, tot, GOLD_ENV[nn]))
                if "iGold" in fe and int(fe["iGold"].text) < 0 and -int(fe["iGold"].text) > GOLD_ENV[nn] / 2:
                    probs.append("%s gold cost %s > half env" % (en, fe["iGold"].text))
                if "iCulture" in fe and int(fe["iCulture"].text) > 0:
                    cost = True
                if "PythonCanDo" in fe:
                    cost = True
                if "iPopulationChange" in fe and int(fe["iPopulationChange"].text) < 0:
                    cost = True
                if fe.get("bPickCity") is None or fe["bPickCity"].text != "1":
                    probs.append(en + " no bPickCity")
                if not cost:
                    free += 1
                print("  [%s] %s  ::  %s" % (en[-1], T.get(fe["Description"].text, "MISSING"), "; ".join(eff)))
            if free == 0:
                probs.append(ty + " NO FREE CHOICE")
    print()
    print("PROBLEMS:", len(probs))
    for p in probs:
        print("  ", p)


main()
