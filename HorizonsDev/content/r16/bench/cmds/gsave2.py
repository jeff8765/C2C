_p = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "saves", SAVENAME + ".CivBeyondSwordSave")
_t0 = time.clock()
GC.getGame().saveGame(_p)
say("SAVED %s in %.1f s exists %s size %d" % (_p, time.clock() - _t0, os.path.isfile(_p), os.path.isfile(_p) and os.path.getsize(_p) or 0))

