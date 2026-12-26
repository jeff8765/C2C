M1 = (7, 76)
M2 = (9, 78)
A3 = (58, 1)
say('F keys %s' % ids()['F'].keys())
for sB in ('BUILD_HZ_SW_OPEN_QUARRY', 'BUILD_HZ_SW_LAY_FIELD'):
    bi = GC.getBuildInfo(T(sB))
    say('BUILD HELP %s: %s' % (sB, asc(bi.getHelp())[:600]))
say('PEDIA CUT_A: %s' % asc(GC.getFeatureInfo(FT('CUT_A')).getCivilopedia())[:500])
say('GameTextMgr: %s' % [n for n in dir(CyGameTextMgr()) if n.find('Plot') >= 0 or n.find('Feature') >= 0 or n.find('Build') >= 0])
ST["M1"] = M1
ST["M2"] = M2
ST["A3"] = A3
def qlog(iTurn):
    try:
        r = HzSunward._peek()
        pr = r["p"].get(0, {})
        wappend("quarry.log", "TURN %d m %s fd %s inc %d | %s" % (iTurn, pr.get("m"), pr.get("fd"),
            HzSunward.massIncome(r, 0, iTurn, HzSunward.speedPercent()),
            " ".join(["%s:%s/%d" % (xy, tn(P(xy[0], xy[1]).getFeatureType(), "Feature")[11:], P(xy[0], xy[1]).getFeatureVariety()) for xy in (ST["M1"], ST["M2"], ST["A3"])])))
    except:
        fail("qlog")


if qlog not in TURN:
    TURN.append(qlog)
