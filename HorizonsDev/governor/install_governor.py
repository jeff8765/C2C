"""Install / remove the City Governor (run with the GAME CLOSED).

  python install_governor.py            install or update (copies CityGovernor.py, places four marked blocks)
  python install_governor.py --undo     remove the blocks and the module

Marked blocks:
  CvEventManager.py          top of onBeginPlayerTurn and top of onEndPlayerTurn (the engine runs city production
                             between the two events, so idle cities exist only at the end-of-turn event).
  Screens/CvMainInterface.py updateCityAdmin: the governor's rows go first in the "Recommendations" list of the city
                             management panel (the panel the game opens for a city with an empty queue);
                             handleInput: after a building was queued from that panel, its row is removed;
                             handleInput + redraw: the first order given to an idle city closes the build panel.
Errors are printed with a traceback (PythonErr.log), not swallowed.
A backup of each original file is kept as <file>.pre-governor.bak (written once, never overwritten).
Refuses to run while Civ4BeyondSword.exe is alive. Nothing is written unless every anchor is found exactly once.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", ".."))
PY = os.path.join(MOD, "Assets", "Python")
CONTRIB = os.path.join(PY, "Contrib")
EVENTS = os.path.join(PY, "CvEventManager.py")
MAINUI = os.path.join(PY, "Screens", "CvMainInterface.py")
MODULE_SRC = os.path.join(HERE, "CityGovernor.py")
MODULE_DST = os.path.join(CONTRIB, "CityGovernor.py")


def body(tabs, call):
    t = "\t" * tabs
    return (t + "try:\n"
            + t + "\timport CityGovernor\n"
            + t + "\t" + call + "\n"
            + t + "except:\n"
            + t + "\timport traceback\n"
            + t + "\ttraceback.print_exc()\n")


T2 = "\t" * 2
T6 = "\t" * 6
T7 = "\t" * 7
T8 = "\t" * 8

HOOKS = [
    # (file, begin marker, end marker, anchor, where the block goes relative to the anchor, block body)
    (EVENTS, T2 + "# CITYGOVERNOR-BEGIN (HorizonsDev/governor)", T2 + "# CITYGOVERNOR-END",
     T2 + "CyPlayer = GC.getPlayer(iPlayer)\n" + T2 + "# Building effects\n", "after",
     body(2, "CityGovernor.runPlayerTurn(iPlayer)")),
    (EVENTS, T2 + "# CITYGOVERNOR-ENDTURN-BEGIN (HorizonsDev/governor)", T2 + "# CITYGOVERNOR-ENDTURN-END",
     "\tdef onEndPlayerTurn(self, argsList):\n"
     + T2 + "# Called right before the turn is handed over to the next player.\n"
     + T2 + "iGameTurn, iPlayer = argsList\n", "after",
     body(2, "CityGovernor.runPlayerTurn(iPlayer)")),
    (MAINUI, T2 + "# CITYGOVERNOR-ADMIN-BEGIN (HorizonsDev/governor)", T2 + "# CITYGOVERNOR-ADMIN-END",
     T2 + "iBestUnit = city.AI_bestUnit()\n", "before",
     body(2, "n, y = CityGovernor.drawAdminRows(screen, city, PnlRight, n, y, w3, iSize, dy, uFont3, uFont2)")),
    (MAINUI, T7 + "# CITYGOVERNOR-CLICK-BEGIN (HorizonsDev/governor)", T7 + "# CITYGOVERNOR-CLICK-END",
     T8 + "self.bUpdateCityTab = self.iCityTab > CITYTAB_ADMIN\n"
     + T7 + "else:\n"
     + T8 + "screen.hide(NAME + str(iType))\n", "after",
     T7 + "if self.iCityTab == CITYTAB_ADMIN:\n" + body(8, "CityGovernor.onAdminBuildingClicked(screen, iType)")),
    # the first order given to an idle city closes the build panel: marked at the click ...
    (MAINUI, T6 + "# CITYGOVERNOR-CHOICE-BEGIN (HorizonsDev/governor)", T6 + "# CITYGOVERNOR-CHOICE-END",
     T6 + "# Push order\n"
     + T6 + "GAME.selectedCitiesGameNetMessage(iGaMsgType, iOrder, iType, 0, False, bAlt, bShift, bCtrl)\n", "before",
     body(6, "CityGovernor.onBuildChoice(self, CyCity, self.InputData.getModifierKeys()[2])")),
    # ... and carried out by redraw once the order has arrived in the city
    (MAINUI, T2 + "# CITYGOVERNOR-EXIT-BEGIN (HorizonsDev/governor)", T2 + "# CITYGOVERNOR-EXIT-END",
     "\tdef redraw(self):\n"
     + T2 + "screen = CyGInterfaceScreen(\"MainInterface\", CvScreenEnums.MAIN_INTERFACE)\n", "after",
     T2 + "if getattr(self, \"GovExitCity\", None) is not None:\n"
     + T2 + "\ttry:\n"
     + T2 + "\t\timport CityGovernor\n"
     + T2 + "\t\tCityGovernor.checkPopupExit(self, screen)\n"
     + T2 + "\texcept:\n"
     + T2 + "\t\tself.GovExitCity = None\n"
     + T2 + "\t\timport traceback\n"
     + T2 + "\t\ttraceback.print_exc()\n"),
]
FILES = [EVENTS, MAINUI]


def game_running():
    try:
        out = subprocess.check_output(["tasklist"]).decode("mbcs", "replace")
    except Exception:
        return False
    return "Civ4BeyondSword.exe" in out


def read(p):
    f = open(p, "rb")
    try:
        return f.read().decode("utf-8")
    finally:
        f.close()


def write(p, text):
    f = open(p, "wb")
    try:
        f.write(text.encode("utf-8"))
    finally:
        f.close()


def strip_hooks(path, src):
    for f, begin, end, _anchor, _where, _body in HOOKS:
        if f != path:
            continue
        while begin in src:
            start = src.index(begin)
            stop = src.index(end, start) + len(end) + 1
            src = src[:start] + src[stop:]
    return src


def install():
    new = {}
    for path in FILES:
        src = strip_hooks(path, read(path))
        for f, begin, end, anchor, where, block in HOOKS:
            if f != path:
                continue
            if src.count(anchor) != 1:
                print("anchor for %s found %d times in %s (need exactly 1); nothing changed"
                      % (begin.strip(), src.count(anchor), os.path.basename(path)))
                return 1
            block = begin + "\n" + block + end + "\n"
            if where == "after":
                src = src.replace(anchor, anchor + block, 1)
            else:
                src = src.replace(anchor, block + anchor, 1)
        new[path] = src
    for path in FILES:
        bak = path + ".pre-governor.bak"
        if not os.path.exists(bak):
            shutil.copy2(path, bak)
        if read(path) != new[path]:
            write(path, new[path])
    shutil.copy2(MODULE_SRC, MODULE_DST)
    print("installed: %s and %d marked blocks in %s" % (MODULE_DST, len(HOOKS), ", ".join([os.path.basename(p) for p in FILES])))
    return 0


def undo():
    for path in FILES:
        src = read(path)
        new = strip_hooks(path, src)
        if new != src:
            write(path, new)
            print("blocks removed from " + os.path.basename(path))
    if os.path.exists(MODULE_DST):
        os.remove(MODULE_DST)
        print("removed " + MODULE_DST)
    return 0


if __name__ == "__main__":
    if game_running():
        print("Civ4BeyondSword.exe is running: close the game first. Nothing changed.")
        sys.exit(2)
    sys.exit(undo() if "--undo" in sys.argv else install())
