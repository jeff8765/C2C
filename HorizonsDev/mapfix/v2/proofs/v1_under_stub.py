# Python 3.  The ORIGINAL C2C_Sol.py (read from the mod folder, not modified) run through the same engine
# emulator: shows that the emulator reproduces the blocker found earlier (the fractal is never initialised).
#   python v1_under_stub.py   -> v1_under_stub.txt
import os
import sys

import host3

sys.path.insert(0, os.path.dirname(os.path.dirname(host3.HERE)))
from common import SOL  # noqa: E402  (path of the installed original)


def main():
    out = ["original script: %s" % SOL]
    ns = host3.namespace()
    ns["install_modules"](host3.load, host3.MGU_COPY)
    script = ns["load_script"](host3.load, SOL)
    for size in (0, 3):
        try:
            ns["generate_map"](script, size, 0, 1, 0, 2, 8, lambda stage: None)
            out.append("world size %d: generated without error (unexpected)" % size)
        except Exception as e:
            out.append("world size %d: %s: %s" % (size, type(e).__name__, e))
    with open(os.path.join(host3.HERE, "v1_under_stub.txt"), "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
