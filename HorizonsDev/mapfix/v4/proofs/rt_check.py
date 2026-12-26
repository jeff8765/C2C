# The run time's path through HzDeepTimeRules (prepare from header + strings, every state of decision 10, the diffs
# between them, sixteen Act II margin combinations). Runs under Python 3 (rt_case.py) and inside python24.dll; both
# write one checksum line per result to OUTFILE, and the two files must be identical.
def _ck(seq):
	s1 = 1
	s2 = 0
	for v in seq:
		s1 = (s1 + int(v) + 7) % 65521
		s2 = (s2 + s1) % 65521
	return s2 * 65536 + s1

def _flat(S):
	k = list(S.keys())
	k.sort()
	out = []
	for i in k:
		out.append(i)
		out.extend(list(S[i]))
	return out

def _run(CASE, R, OUTFILE):
	strings = CASE["strings"]
	head = R.unpackHeader(strings.get(0, ""))
	stored = {}
	for i in strings.keys():
		v = R.unpackPlot(strings[i])
		if v is not None:
			stored[i] = v
	live = {"W": CASE["W"], "H": CASE["H"], "wrapX": 0, "wrapY": 0, "pt": CASE["pt"], "ter": CASE["ter"], "feat": CASE["feat"]}
	b = R.baseline(live, stored)
	b["zone"] = R.earthZone(b, CASE["tn"])
	b["river"] = CASE["river"]
	ctx = R.prepare(b, CASE["tn"], CASE["fn"], CASE["featOk"], None, CASE["oceanMin"], head, stored)
	lines = ["stored %d header %s lines %r" % (len(stored), head is not None, ctx["lines"])]
	prev = None
	for st in R.STATES:
		S = R.state(ctx, st[1], st[2], st[3])
		lines.append("%s %d %d" % (st[0], len(S), _ck(_flat(S))))
		if prev is not None:
			D = R.diff(ctx, prev, S)
			f = []
			for e in D:
				f.extend([e[0], e[1], e[2], e[3], e[4], e[5], len(e[6])])
			lines.append("diff->%s %d %d" % (st[0], len(D), _ck(f)))
		prev = S
	for r in (-2, -1, 1, 2):
		for d in (-1, 0, 1, 2):
			S = R.world(ctx, 0, 0, 1, r, d)
			lines.append("world rows %d dry %d: %d %d" % (r, d, len(S), _ck(_flat(S))))
	fh = open(OUTFILE, "w")
	fh.write("\n".join(lines) + "\n")
	fh.close()

_run(CASE, R, OUTFILE)
