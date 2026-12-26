"""Save every page-fetch helper report that reached the coordinator instead of the author who asked for it.

The helpers' final reports are delivered to the main session; the authors often never see them. This script reads
the coordinator's own session transcript, pulls out every "[Subagent hand-back]" message, drops exact repeats,
and writes one file per report into content\\r11\\research\\factfetch\\ plus an index with the first lines, so
that authors and reviewers can find the report about their subjects with a text search.
"""
import glob, hashlib, json, os, re

ROOT = r"C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "factfetch")
os.makedirs(OUT, exist_ok=True)


def texts(obj):
    """yield every string found in a message's content"""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for x in obj:
            for t in texts(x):
                yield t
    elif isinstance(obj, dict):
        for k in ("text", "content"):
            if k in obj:
                for t in texts(obj[k]):
                    yield t


main = max(glob.glob(os.path.join(ROOT, "*.jsonl")), key=os.path.getmtime)
seen = {}
order = []
with open(main, encoding="utf-8", errors="replace") as fh:
    for ln in fh:
        if "Subagent hand-back" not in ln:
            continue
        try:
            j = json.loads(ln)
        except Exception:
            continue
        msg = j.get("message") or {}
        if msg.get("role") != "user":
            continue
        for t in texts(msg.get("content")):
            for m in re.finditer(r'<agent-message from="([^"]+)">\s*\[Subagent hand-back\](.*?)</agent-message>', t, re.S):
                who, body = m.group(1), m.group(2)
                i = body.find("The report follows:")
                body = body[i + len("The report follows:"):] if i >= 0 else body
                body = "\n".join(x[2:] if x.startswith("  ") else x for x in body.strip("\n").split("\n"))
                h = hashlib.sha1(re.sub(r"\s+", " ", body).encode("utf-8")).hexdigest()[:10]
                if h in seen:
                    continue
                seen[h] = (who, body, j.get("timestamp", ""))
                order.append(h)

index = []
for n, h in enumerate(order, 1):
    who, body, ts = seen[h]
    name = "fetch_%03d_%s.md" % (n, who[:10])
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write("# page-fetch helper report %d (helper %s, received %s)\n\n" % (n, who, ts))
        fh.write("Model output from fetched reference pages; '(summary)' marks model summaries of cut-off pages.\n\n")
        fh.write(body + "\n")
    first = " ".join(body.split())[:230]
    index.append("%s | %s | %s" % (name, who, first))
with open(os.path.join(OUT, "INDEX.md"), "w", encoding="utf-8") as fh:
    fh.write("# Page-fetch helper reports held by the coordinator\n\nSearch this folder for your subject (a place, a person, a year).\n\n")
    fh.write("\n".join(index) + "\n")
print("transcript", os.path.basename(main), "reports", len(order), "->", OUT)
