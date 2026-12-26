K = 1
NT = 2
# W5 stage step (K and NT set by the preamble): real Cohorts up to the stage's threshold, then NT turns of autoplay
r = HzSunward._peek()
th = HzSunward.thresholds(r["n"])
t0 = time.clock()
d, f_, tot = layTo(th[K - 1])
say("STAGE %d: thresholds %s for n %d; laid %d by real Cohorts (%d refused) in %.1f s; fields now %d; %s" % (K, th, r["n"], d,
    f_, time.clock() - t0, tot, recS()))
say("capital markers now: %s" % markers(capital()))
say(beamLine())
say(research())
if not ST.get('closeAt'):
    ST['closeAt'] = HzSunward._xy(HzSunward.fieldLog[0][2])
autoplay(NT)
