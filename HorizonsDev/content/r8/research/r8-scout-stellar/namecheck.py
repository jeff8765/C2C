"""namecheck.py : exact (case-insensitive) and near (substring either way) matches of my candidate names / types
against names_existing_r8.tsv (all kinds) and all scout candidate tables."""
import csv, glob, re
R8 = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r8"
MINE = """Gossamer Structures
Reversible Computing
Interplanetary Power Beaming
Solar Foundries
Swarm Orchestration
Waste-Heat Engineering
Stellar Husbandry
Interstellar Precursors
Induced Torpor
Worldship Societies
Interstellar Deceleration
Embryo Colonization
Interstellar Laser Links
Self-Replicating Probes
Artificial Magnetospheres
Volatile Import
Atmospheric Oxygenation
Guided Succession
Earth Restoration
Atmospheric Sequestration
Planetary Orbit Raising
Mediated Deliberation
Weighted Representation
Verification Regimes
Interplanetary Arbitration
Post-Scarcity Economics
Stellar Commons
Perpetual Peace
Deep-Time Semiotics
Big History
Living Heritage
Millennial Institutions
Astrolinguistics
Ancestral Reconstruction
Space Archaeology
Value Alignment
Habitat Biosecurity
Orbital Debris Remediation
Replicator Safeguards
Interplanetary Quarantine
Superflare Hardening
Supervolcano Mitigation
Existential Security""".split("\n")
def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())
rows = []
for r in csv.reader(open(R8 + "/names_existing_r8.tsv", encoding="utf-8"), delimiter="\t"):
    if len(r) >= 3 and r[0] != "kind":
        rows.append((r[0], r[1], r[2]))
for f in glob.glob(R8 + "/scout/candidates_*.tsv"):
    if "stellar" in f:
        continue
    for r in csv.reader(open(f, encoding="utf-8"), delimiter="\t"):
        if len(r) > 3 and r[1].startswith("TECH_HZ"):
            rows.append(("scout", r[1], r[2]))
types = set(norm(r[1]) for r in rows)
for m in MINE:
    t = "TECH_HZ_" + re.sub(r"[^A-Z0-9]+", "_", m.upper()).strip("_")
    nm = norm(m)
    exact = [r for r in rows if norm(r[2]) == nm]
    near = [r for r in rows if len(norm(r[2])) > 5 and (nm in norm(r[2]) or norm(r[2]) in nm) and norm(r[2]) != nm]
    tclash = norm(t) in types
    flag = "CLASH" if exact or tclash else ("near" if near else "ok")
    print("%-5s %-32s %-40s %s" % (flag, m, t, "; ".join("%s:%s" % (r[0], r[2]) for r in (exact + near)[:6])))
