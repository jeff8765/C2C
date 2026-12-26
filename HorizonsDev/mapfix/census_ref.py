# Census of the mod's own hand-built reference space maps (read-only), for body size classes.
import os, subprocess, sys
from common import MOD, HERE
maps = [
    os.path.join(MOD, "PrivateMaps", "Multimaps", "MM_06_OUTER_SOLAR_SYSTEM.CivBeyondSwordWBSave"),
    os.path.join(MOD, "PublicMaps", "SM - Standard_Solar_System_v10.CivBeyondSwordWBSave"),
    os.path.join(MOD, "PublicMaps", "SM - Snofru Duel16_V2.CivBeyondSwordWBSave"),
]
for m in maps:
    out = subprocess.run([sys.executable, os.path.join(HERE, "wb_census.py"), m, "--space-only"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = out.stdout.split("\n")
    print("\n".join(lines[:3]))
    for i, l in enumerate(lines):
        if any(l.startswith(t + " ") for t in ("TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON", "TERRAIN_JUPITER", "TERRAIN_SATURN", "TERRAIN_TITAN", "TERRAIN_IO", "TERRAIN_MERCURY", "TERRAIN_SUN ", "TERRAIN_ENCELADUS", "TERRAIN_EUROPA", "TERRAIN_GANYMEDE", "TERRAIN_CALLISTO")):
            print("   ", l[:120])
            if i + 1 < len(lines) and lines[i + 1].startswith("    "):
                print("       ", lines[i + 1].strip()[:150])
    if out.stderr.strip():
        print("stderr:", out.stderr[:300])
