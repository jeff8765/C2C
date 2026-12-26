"""Print the last few assistant texts / tool calls of one subagent's transcript (coordinator's look-in).
usage: python agent_tail.py <name fragment> [n]"""
import glob, json, os, sys
ROOT = r"C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos"
frag = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
fs = [f for f in glob.glob(os.path.join(ROOT, "*", "subagents", "agent-*.jsonl")) if frag in os.path.basename(f)]
f = max(fs, key=os.path.getmtime)
out = []
with open(f, "rb") as fh:
    fh.seek(max(0, os.path.getsize(f) - 400000))
    for ln in fh.read().decode("utf-8", "replace").splitlines():
        try:
            j = json.loads(ln)
        except Exception:
            continue
        msg = j.get("message") or {}
        if j.get("type") != "assistant" or not isinstance(msg.get("content"), list):
            continue
        for c in msg["content"]:
            if c.get("type") == "text" and c.get("text", "").strip():
                out.append("TEXT " + " ".join(c["text"].split())[:500])
            elif c.get("type") == "tool_use":
                inp = c.get("input", {})
                s = inp.get("description") or inp.get("command") or inp.get("file_path") or inp.get("pattern") or ""
                out.append("TOOL %s: %s" % (c.get("name"), " ".join(str(s).split())[:160]))
print(os.path.basename(f), "age min %.1f" % ((__import__("time").time() - os.path.getmtime(f)) / 60))
for o in out[-n:]:
    print(o)
