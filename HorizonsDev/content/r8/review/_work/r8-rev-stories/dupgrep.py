"""Read-only: search every GameText of the live mod and of all staged batches for story keywords (comments blanked)."""
import os, re, sys

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
KEYS = sys.argv[1].split("|")
ROOTS = [os.path.join(MOD, "Assets"), os.path.join(MOD, "HorizonsDev", "staging")]
SKIP = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else set()

for root in ROOTS:
    for dp, dn, fn in os.walk(root):
        if os.sep + "_work" in dp or "review_parts" in dp:
            continue
        for f in fn:
            if not f.lower().endswith(".xml"):
                continue
            p = os.path.join(dp, f)
            if any((os.sep + s + os.sep) in p for s in SKIP):
                continue
            try:
                raw = open(p, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            raw = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), raw, flags=re.S)
            for m in re.finditer(r"<Tag>(.*?)</Tag>\s*<English>(.*?)</English>", raw, re.S):
                for k in KEYS:
                    if re.search(k, m.group(2), re.I):
                        i = re.search(k, m.group(2), re.I).start()
                        print("%-14s %-60s %s ... %s" % (k[:14], m.group(1)[:60], os.path.relpath(p, MOD)[:70],
                                                       m.group(2)[max(0, i - 60):i + 80].replace("\n", " ")))
