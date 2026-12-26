p='strata_gfx_tests_f8.py'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
rep('SET2 = "lmnopqrstuvwxy"','SET2 = cfg.get("scn_set2", "lmnopqrstuvwxy")\nSTEP = cfg.get("scn_step", "0") == "1"')
rep('''	for n in NAMES:
		p = plotAt(PP["sites"][n])
		prim, comps = PLAN[n]''','''	for n in NAMES:
		if STEP and n in PP.get("set2", ""):
			continue
		placeOne(n)


def placeOne(n):
	if 1:
		p = plotAt(PP["sites"][n])
		prim, comps = PLAN[n]''')
rep('''def queueNew():
	S = PP["sites"]
	interface("hideall")''','''def _stepLog(text):
	log(text)


def queueStep():
	# F8 (r10-bench): the set-2 sites one at a time, each placed while the camera looks at it, so that a crash names
	# the last site placed
	S = PP["sites"]
	interface("hideall")
	wait(4)
	look(S["i"][0], S["i"][1], ZD)
	wait(5)
	do(_stepLog, "E3 F8 step: set 1 drawn on screen, no crash")
	for n in PP["set2"]:
		look(S[n][0], S[n][1], ZC)
		wait(3)
		do(_stepLog, "E3 F8 step placing %s %s" % (n, str(PLAN[n])))
		do(placeOne, n)
		wait(6)
		shot("f8step_%s" % n, differ=False)
		do(_stepLog, "E3 F8 step drawn %s, no crash" % n)


def queueNew():
	S = PP["sites"]
	interface("hideall")''')
rep('''			queueNew()
			return''','''			if STEP:
				queueStep()
			queueNew()
			return''')
s='# COPY f8 by r10-bench (2026-11-17): scn_set2=<letters> (the set-2 sites), scn_step=1 (set-2 sites placed one at a time\n# on camera before the picture queue, to name the site whose drawing crashes the exe).\n'+s
open(p,'w',encoding='utf-8').write(s)
print('ok')
