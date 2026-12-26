"""Check that every engine method CityGovernor.py calls is exposed to Python by the installed engine's sources.

    python check_bindings.py

Scans every .def("name", ...) in HorizonsDev/engine/c2c/Sources/*.cpp. Exit code 1 when a name is missing.
"""
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "engine", "c2c", "Sources")

# names that are Python builtins / string methods, other mod modules, or the governor's own helpers
NOT_ENGINE = set("""append get join replace rfind write close index format_exc print_exc sendMessage
sdObjectGetVal sdObjectSetVal sdObjectExists sdObjectInit satisfied techOk numbers baseYield baseCommerce
clear encode sort values sdObjectGetDict sdObjectSetDict sdObjectWipe
attachPanelAt addDDSGFCAt setImageButtonAt setTextAt deleteWidget
exitCityTab isFullCityScreenOnEmptyBuildQueue clearSelectedCities""".split())
# (clearSelectedCities: CyInterface, defined by the exe; CvMainInterface's Esc handler calls it the same way)
# (exitCityTab: CvMainInterface; isFullCityScreenOnEmptyBuildQueue: BUG option getter, Config/BUG City Screen.xml)
# the last line: CyGInterfaceScreen methods (defined by the exe, not the DLL), called with the same argument lists as
# CvMainInterface.updateCityAdmin uses for its own recommendation rows


def main():
    code = io.open(os.path.join(HERE, "CityGovernor.py"), encoding="utf-8").read()
    used = set(re.findall(r"\.(\w+)\(", code)) | set(re.findall(r"_opt\(\w+\.(\w+)", code))
    used.add("cities")   # iterated with "for city in pPlayer.cities()"
    defs = {}
    for f in glob.glob(os.path.join(SRC, "*.cpp")):
        for name in re.findall(r'\.def\(\s*"(\w+)"', io.open(f, encoding="latin-1").read()):
            defs.setdefault(name, os.path.basename(f))
    missing = 0
    for m in sorted(used):
        if m in NOT_ENGINE or m.startswith("_"):
            continue
        if m in defs:
            print("OK    %-32s %s" % (m, defs[m]))
        else:
            print("MISS  %s" % m)
            missing += 1
    print("%d missing" % missing)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
