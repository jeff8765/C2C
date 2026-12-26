# W2 dump, second form: containers expanded, one-index getters called over their kind's range (non-zero entries only),
# every index printed as a Type name (the stage inserts units / buildings, so raw indices shift by one)
import re
KINDS = [("UnitCombat", "UnitCombat"), ("Specialist", "Specialist"), ("Bonus", "Bonus"), ("Improvement", "Improvement"),
    ("Terrain", "Terrain"), ("Feature", "Feature"), ("Civic", "Civic"), ("Religion", "Religion"),
    ("Corporation", "Corporation"), ("Promotion", "Promotion"), ("Tech", "Tech"), ("Building", "Building"), ("Unit", "Unit"),
    ("Hurry", "Hurry"), ("Victory", "Victory"), ("Era", "Era"), ("Route", "Route"), ("Property", "Property"), ("Build", "Build")]
ENUMK = {"UnitTypes": "Unit", "BuildingTypes": "Building", "TechTypes": "Tech", "BonusTypes": "Bonus",
    "ImprovementTypes": "Improvement", "FeatureTypes": "Feature", "TerrainTypes": "Terrain", "PromotionTypes": "Promotion",
    "SpecialistTypes": "Specialist", "CivicTypes": "Civic", "ReligionTypes": "Religion", "CorporationTypes": "Corporation",
    "UnitCombatTypes": "UnitCombat", "BuildTypes": "Build", "EraTypes": "Era", "VictoryTypes": "Victory",
    "SpecialBuildingTypes": "SpecialBuilding", "SpecialUnitTypes": "SpecialUnit", "ProjectTypes": "Project",
    "PropertyTypes": "Property", "MapCategoryTypes": "MapCategory"}


def numOf(k):
    try:
        return getattr(GC, "getNum%sInfos" % k)()
    except:
        return -1


def kname(k, i):
    try:
        return getattr(GC, "get%sInfo" % k)(int(i)).getType()
    except:
        return "%s#%s" % (k, i)


def enumNames(s):
    def rep(mo):
        k = ENUMK.get(mo.group(1))
        if k is None or int(mo.group(2)) < 0:
            return mo.group(0)
        return kname(k, mo.group(2))
    return re.sub(r"CvPythonExtensions\.(\w+Types)\((-?\d+)\)", rep, s)


def kindOf(name):
    for kw, k in KINDS:
        if name.find(kw) >= 0:
            return k
    return None


def val(v, k):
    """a value as text; containers expanded, ints of a known kind named"""
    r = repr(v)
    if r.find(" object at 0x") < 0:
        return enumNames(asc(r))
    try:
        if hasattr(v, "getNumProperties"):
            return "{%s}" % ",".join(["%s:%d" % (kname("Property", v.getProperty(i)), v.getValue(i)) for i in range(v.getNumProperties())])
        if hasattr(v, "getNumSources"):
            return "sources %d" % v.getNumSources()
        items = list(v)
    except:
        return "OBJ?"
    out = []
    for it in items:
        if isinstance(it, tuple) and len(it) == 2:
            a = it[0]
            if k and isinstance(a, int):
                a = kname(k, a)
            out.append("%s:%s" % (enumNames(asc(repr(a))), enumNames(asc(repr(it[1])))))
        elif k and isinstance(it, int):
            out.append(kname(k, it))
        else:
            out.append(enumNames(asc(repr(it))))
    out.sort()
    return "[%s]" % ",".join(out)


def dump2(info):
    rows = []
    for name in dir(info):
        if not (name.startswith("get") or name.startswith("is") or name.startswith("has")) or name in GETTER_SKIP:
            continue
        f = getattr(info, name)
        k = kindOf(name[3:])
        try:
            v = f()
            rows.append("%s()\t%s" % (name, val(v, k)[:600]))
            continue
        except TypeError:
            pass
        except:
            rows.append("%s()\tEXC" % name)
            continue
        if name.find("Commerce") >= 0:
            rng, k2 = 4, None
        elif name.find("Yield") >= 0:
            rng, k2 = 3, None
        elif name.find("Domain") >= 0:
            rng, k2 = int(DomainTypes.NUM_DOMAIN_TYPES), None
        elif name.find("Flavor") >= 0:
            rng, k2 = GC.getNumFlavorTypes(), None
        elif k is not None and numOf(k) > 0:
            rng, k2 = numOf(k), k
        else:
            rows.append("%s(i)\tnot called" % name)
            continue
        vals = []
        try:
            for i in range(rng):
                x = f(i)
                if x:
                    vals.append("%s=%s" % (k2 and kname(k2, i) or i, val(x, None)))
        except TypeError:
            rows.append("%s(i)\tnot called (TypeError)" % name)
            continue
        except:
            vals.append("EXC")
        rows.append("%s(i)\t%s" % (name, " ".join(vals)[:1200]))
    rows.sort()
    return rows


it = T("TECH_KARDASHEV_ASCENSION")
ib = T("BUILDING_DYSON_SWARM_COORDINATOR")
wfile("dump2_tech.tsv", dump2(GC.getTechInfo(it)))
wfile("dump2_coord.tsv", dump2(GC.getBuildingInfo(ib)))
for ut in ("UNIT_HZ_SWARM_RIGGER", "UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", "UNIT_HZ_BELT_PROSPECTOR"):
    ui = GC.getUnitInfo(T(ut))
    rows = dump2(ui)
    b = [GC.getBuildInfo(ui.getBuild(j)).getType() for j in range(ui.getNumBuilds())]
    b.sort()
    rows.append("BUILDS\t%s" % " ".join(b))
    wfile("dump2_%s.tsv" % ut, rows)
cc = GC.getUnitInfo(T("UNIT_HZ_SW_COLLECTOR_COHORT"))
if T("UNIT_HZ_SW_COLLECTOR_COHORT") >= 0:
    say("COHORT capture %s" % enumNames(repr(cc.getUnitCaptureType())))
    wfile("dump2_COHORT.tsv", dump2(cc))
say("dump2 written: tech %d rows, coordinator %d rows" % (len(open(os.path.join(outdir, "dump2_tech.tsv")).readlines()),
    len(open(os.path.join(outdir, "dump2_coord.tsv")).readlines())))
