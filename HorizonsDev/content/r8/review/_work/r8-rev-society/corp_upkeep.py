"""Per-city corporation upkeep as CvCity::calculateCorporationMaintenanceTimes100 (CvCity.cpp 7840-7891) computes it:
(100 x sum(HeadquarterCommerces) + iMaintenance x n_bonus_copies x world%/100) x (17 + pop) / 18 x handicap% / 100.
Also checks prereq-bonus sharing (= competition) between all live and staged corporations, and what each yields."""
import glob, os, re

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"

def blank(t):
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), t, flags=re.S)

files = [os.path.join(MOD, r"Assets\XML\GameInfo\CIV4CorporationInfo.xml")]
files += glob.glob(os.path.join(MOD, r"Assets\Modules\**\*_CIV4CorporationInfo.xml"), recursive=True)
files += glob.glob(os.path.join(MOD, r"HorizonsDev\staging\*\Modules\Horizons\*_CIV4CorporationInfo.xml"))
corps = []
for fp in files:
    t = blank(open(fp, encoding="utf-8", errors="replace").read())
    for m in re.finditer(r"<CorporationInfo>(.*?)</CorporationInfo>", t, re.S):
        b = m.group(1)
        ty = re.search(r"<Type>(.*?)</Type>", b).group(1)
        pb = re.search(r"<PrereqBonuses>(.*?)</PrereqBonuses>", b, re.S)
        bon = re.findall(r"<BonusType>(.*?)</BonusType>", pb.group(1)) if pb else []
        hq = re.search(r"<HeadquarterCommerces>(.*?)</HeadquarterCommerces>", b, re.S)
        hqc = [int(x) for x in re.findall(r">(-?\d+)<", hq.group(1))] if hq else []
        mt = re.search(r"<iMaintenance>(-?\d+)</iMaintenance>", b)
        cp = re.search(r"<CommercesProduced>(.*?)</CommercesProduced>", b, re.S)
        yp = re.search(r"<YieldsProduced>(.*?)</YieldsProduced>", b, re.S)
        corps.append(dict(type=ty, bon=bon, hq=sum(hqc), maint=int(mt.group(1)) if mt else 0,
                          cp=[int(x) for x in re.findall(r">(-?\d+)<", cp.group(1))] if cp else [],
                          yp=[int(x) for x in re.findall(r">(-?\d+)<", yp.group(1))] if yp else [],
                          src=os.path.basename(fp)))

# world size corporation maintenance percent
wt = blank(open(os.path.join(MOD, r"Assets\XML\GameInfo\CIV4WorldInfo.xml"), encoding="utf-8", errors="replace").read())
worlds = {}
for m in re.finditer(r"<WorldInfo>(.*?)</WorldInfo>", wt, re.S):
    b = m.group(1)
    w = re.search(r"<iCorporationMaintenancePercent>(-?\d+)<", b)
    worlds[re.search(r"<Type>(.*?)</Type>", b).group(1)] = int(w.group(1)) if w else None
ht = blank(open(os.path.join(MOD, r"Assets\XML\GameInfo\CIV4HandicapInfo.xml"), encoding="utf-8", errors="replace").read())
hands = {}
for m in re.finditer(r"<HandicapInfo>(.*?)</HandicapInfo>", ht, re.S):
    b = m.group(1)
    w = re.search(r"<iCorporationMaintenancePercent>(-?\d+)<", b)
    hands[re.search(r"<Type>(.*?)</Type>", b).group(1)] = int(w.group(1)) if w else None
print("world %:", worlds)
print("handicap %:", hands)

def upkeep(c, pop, world=100, hand=100):
    m = 100 * c["hq"] + c["maint"] * len(c["bon"]) * world // 100
    m = m * (17 + pop) // 18
    return m * hand // 100 / 100.0

print("\n%-40s %-14s %4s %5s %8s %8s %8s   yields/commerces per bonus copy (hundredths)" % ("corporation", "file", "HQc", "maint", "pop10", "pop40", "pop340"))
for c in corps:
    print("%-40s %-14s %4d %5d %8.1f %8.1f %8.1f   C%s Y%s" % (c["type"][:40], c["src"][:14], c["hq"], c["maint"],
          upkeep(c, 10), upkeep(c, 40), upkeep(c, 340), c["cp"], c["yp"]))

print("\nshared prereq bonuses (= competing pairs):")
n = 0
for i, a in enumerate(corps):
    for b in corps[i + 1:]:
        s = set(a["bon"]) & set(b["bon"])
        if s and ("HZ" in a["type"] or "HZ" in b["type"]):
            print("  ", a["type"], b["type"], sorted(s)); n += 1
print("pairs involving a new corporation:", n)
