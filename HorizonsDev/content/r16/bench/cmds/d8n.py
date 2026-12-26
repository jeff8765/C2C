TR = CyTranslator()
k = asc(TR.getText(HzSunward.D.RIVAL_KEY, ("X",)))[:25]
hum = [x for x in NEWS if x[1] == 0]
riv = [x for x in hum if x[2].find(k[:12]) >= 0 or x[2].find("field") >= 0]
say("RIVAL NEWS to the human: %d of %d human lines; key text starts %r; sample %s; turns %s" % (len(riv), len(hum), k, riv[:2], [x[0] for x in riv][:40]))
