"""Markdown era tables per category from era_table.txt (run era_table.py with the plan first)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ERAS = ["Prehistoric", "Ancient", "Classical", "Medieval", "Renaissance", "Industrial", "Atomic",
        "Information", "Nanotech", "Transhuman", "Stellar"]
cur = None
data = {}
order = []
for line in open(os.path.join(HERE, "era_table.txt"), encoding="utf-8"):
    m = re.match(r"== (CIVICOPTION_\S+)", line)
    if m:
        cur = m.group(1); data[cur] = {e: [] for e in ERAS}; order.append(cur); continue
    if line.startswith("== counts"):
        break
    if cur and line.strip():
        parts = re.split(r"\s{2,}", line.strip())
        era = parts[0]
        if era not in ERAS:
            continue
        # columns: era, [x], type, name, tech, src
        src = parts[-1]
        name = parts[-3]
        if parts[1].isdigit():
            x = parts[1]
        else:
            x = "new"
        label = name
        if src == "r7": label = name + " (r7)"
        if src == "*R8": label = "**" + name + "**"
        if "DISABLED" in line: continue
        data[cur][era].append(label + (" " + x if x.isdigit() else ""))
out = open(os.path.join(HERE, "era_tables.md"), "w", encoding="utf-8")
for o in order:
    out.write("**%s**\n\n| era | civics (grid column; r7 = round 7; **bold** = round 8 plan) |\n|---|---|\n" % o)
    for e in ERAS:
        out.write("| %s | %s |\n" % (e, "; ".join(data[o][e]) or "-"))
    out.write("\n")
out.close()
print("ok", len(order))
