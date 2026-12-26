"""Heartbeat for the round-11 coordinator: prints the idle time of every subagent transcript of this session.

usage: python watchdog.py <minutes> [stall_minutes]
Exits after <minutes>, or earlier when at least one transcript has been silent for stall_minutes (default 14)
while another is still being written (= a possible silent stall), or when all are silent (= all done or all
stopped). The coordinator reads the printed table; this script changes nothing.
"""
import glob, os, sys, time, json

ROOT = r"C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos"


def newest_session():
    best = None
    for d in glob.glob(os.path.join(ROOT, "*", "subagents")):
        files = glob.glob(os.path.join(d, "agent-*.jsonl"))
        if not files:
            continue
        m = max(os.path.getmtime(f) for f in files)
        if best is None or m > best[0]:
            best = (m, d)
    return best[1] if best else None


def table(d, names=None):
    rows = []
    now = time.time()
    for f in sorted(glob.glob(os.path.join(d, "agent-*.jsonl"))):
        base = os.path.basename(f)[len("agent-"):-len(".jsonl")]
        if names and not any(n in base for n in names):
            continue
        rows.append((base, (now - os.path.getmtime(f)) / 60.0, os.path.getsize(f)))
    return rows


def last_text(f):
    try:
        with open(f, "rb") as fh:
            fh.seek(max(0, os.path.getsize(f) - 60000))
            lines = fh.read().decode("utf-8", "replace").splitlines()
        for ln in reversed(lines):
            try:
                j = json.loads(ln)
            except Exception:
                continue
            msg = j.get("message") or {}
            if j.get("type") == "assistant":
                for c in msg.get("content", []) if isinstance(msg.get("content"), list) else []:
                    if c.get("type") == "text" and c.get("text", "").strip():
                        return c["text"].strip().replace("\n", " ")[:160]
                    if c.get("type") == "tool_use":
                        return "[tool %s]" % c.get("name")
        return ""
    except Exception as e:
        return "?? %s" % e


def main():
    minutes = float(sys.argv[1]) if len(sys.argv) > 1 else 45
    stall = float(sys.argv[2]) if len(sys.argv) > 2 else 14
    names = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    d = newest_session()
    t0 = time.time()
    reason = "time"
    while time.time() - t0 < minutes * 60:
        rows = table(d, names)
        idle = [r for r in rows if r[1] >= stall]
        busy = [r for r in rows if r[1] < stall]
        if rows and not busy:
            reason = "all silent"
            break
        if (time.time() - t0) > stall * 60 and idle and busy and "--strict" in sys.argv:
            reason = "possible stall"
            break
        time.sleep(30)
    print("watchdog exit:", reason, "session", d)
    for base, age, size in table(d, names):
        f = os.path.join(d, "agent-%s.jsonl" % base)
        print("%-44s idle %6.1f min  %8d bytes  %s" % (base, age, size, last_text(f)))


if __name__ == "__main__":
    main()
