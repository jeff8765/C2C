# Check which techs gate the ice-giant buildings / improvements and whether those techs are disabled.
import os
import json
from common import MOD, parse, child_text, infos

ASSETS = os.path.join(MOD, "Assets")
HERE = os.path.dirname(os.path.abspath(__file__))

tech = {}
for dp, dn, fn in os.walk(ASSETS):
    for f in fn:
        if f.lower().endswith(".xml") and "techinfos" in f.lower():
            p = os.path.join(dp, f)
            try:
                root = parse(p)
            except Exception as e:
                print("parse error", p, e)
                continue
            for t in infos(root, "TechInfo"):
                name = child_text(t, "Type")
                d = tech.setdefault(name, {})
                for tag in ("bDisable", "Era", "iCost", "iGridX", "iGridY"):
                    v = child_text(t, tag)
                    if v is not None:
                        d[tag] = v
                d.setdefault("files", []).append(os.path.basename(p))
print("techs loaded:", len(tech), " disabled:", sum(1 for d in tech.values() if d.get("bDisable") == "1"))

ice = json.load(open(os.path.join(HERE, "ice_buildings.json")))
print("\nBuilding -> tech status")
dead = []
for b, recs in ice.items():
    for r in recs:
        t = r["tech"]
        d = tech.get(t, {})
        st = "DISABLED" if d.get("bDisable") == "1" else ("ok" if d else "??? unknown tech")
        if st != "ok":
            dead.append(b)
        print("  %-48s %-36s %-22s x=%-4s %s" % (b, t, d.get("Era", "?").replace("C2C_ERA_", ""), d.get("iGridX", "?"), st))
print("\nbuildings on disabled/unknown techs:", dead)

for t in ("TECH_COLONY_ARCOLOGY", "TECH_KUIPER_BELT_EXPLORATION", "TECH_LUNAR_MEGASTRUCTURES", "TECH_FUSION_SPACECRAFT", "TECH_ARTIFICIAL_STARS",
          "TECH_JOVIAN_EXPLORATION", "TECH_DEEP_SPACE_COLONIES", "TECH_SOLAR_ORDNANCE", "TECH_PLANET_ENGINEERING", "TECH_MAGNETIC_SAILS",
          "TECH_PARATERRAFORMING", "TECH_ASTROGATION_CONSTELLATION", "TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS", "TECH_STAR_LIFTING"):
    d = tech.get(t, {})
    print("  %-40s era=%-12s x=%-4s disabled=%s" % (t, d.get("Era", "?").replace("C2C_ERA_", ""), d.get("iGridX", "?"), d.get("bDisable", "0")))
