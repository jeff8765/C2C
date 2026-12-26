# Python 3:  python compare_runs.py <result under python24.dll> <result under Python 3>
# The two files must be identical byte for byte, apart from the first line (which names the interpreter).
import sys

import host3


def body(path):
    with open(path, "rb") as f:
        data = f.read().replace(b"\r\n", b"\n")
    first, rest = data.split(b"\n", 1)
    return first.decode("ascii"), rest


if __name__ == "__main__":
    a_head, a = body(sys.argv[1])
    b_head, b = body(sys.argv[2])
    print("A:", a_head, "(%d bytes)" % len(a))
    print("B:", b_head, "(%d bytes)" % len(b))
    runs_a = host3.parse_runs(sys.argv[1])
    runs_b = host3.parse_runs(sys.argv[2])
    exc = [r for r in runs_a + runs_b if r["EXCEPTION"]]
    print("runs: %d / %d, exceptions: %d" % (len(runs_a), len(runs_b), len(exc)))
    if a == b and not exc and len(runs_a) > 0:
        print("IDENTICAL: every line of every run is the same under both interpreters")
        sys.exit(0)
    la = a.split(b"\n")
    lb = b.split(b"\n")
    shown = 0
    for i in range(max(len(la), len(lb))):
        x = i < len(la) and la[i] or b"<missing>"
        y = i < len(lb) and lb[i] or b"<missing>"
        if x != y:
            print("line %d differs:\n  A: %s\n  B: %s" % (i + 2, x[:200].decode("ascii", "replace"), y[:200].decode("ascii", "replace")))
            shown += 1
            if shown >= 10:
                break
    for r in exc[:3]:
        print(r["EXCEPTION"])
    print("DIFFERENT")
    sys.exit(1)
