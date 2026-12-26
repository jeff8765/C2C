# Python 3:  python run_py3.py <jobs file> <output file> [script path] [stub data file]
# The jobs file holds a Python literal: a list of (size, option, seed, climate, sealevel, players, mode, dump).
import ast
import os
import sys
import time

import host3

if __name__ == "__main__":
    jobs_path = sys.argv[1]
    out = sys.argv[2]
    script = len(sys.argv) > 3 and sys.argv[3] or host3.SCRIPT_V2
    data = len(sys.argv) > 4 and sys.argv[4] or "stubdata.py"
    with open(jobs_path, "r") as f:
        jobs = ast.literal_eval(f.read())
    t0 = time.time()
    host3.run_jobs(os.path.abspath(script), jobs, os.path.abspath(out), data)
    runs = host3.parse_runs(out)
    bad = [r for r in runs if r["EXCEPTION"]]
    print("%d jobs, %d runs written, %d exceptions, %.1f s" % (len(jobs), len(runs), len(bad), time.time() - t0))
    for r in bad[:3]:
        print(r["EXCEPTION"])
    print("'/' executed with two ints, by source file (0 = Python 2 and Python 3 division cannot differ there):", host3.INT_DIVISIONS)
    print("needed lib2to3 to parse as Python 3:", dict((os.path.basename(k), v) for k, v in host3.CONVERTED.items()))
    with open(out, "r") as f:
        head = f.read().split("\n")[:3]
    for line in head:
        if line.startswith("EXCEPTION") or "stub methods" in line:
            print(line)
