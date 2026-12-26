# Batch DT: a registry of extra tabs and Book facts in the History screen (payload of `tools\apply_core_patch_dt.py`)

`HzHistory.py` is batch JK's pack file (round 12). Round 13 needs a "World" page and the climate's clauses in the Book
(DECISIONS_R13 14). Instead of a World page written into JK's file, five fenced insertions add a REGISTRY that any
module can use: `registerTab(code, widgetName, label, draw(screen), input(screen, widgetName) -> bool)` and
`registerFacts(fn(iPlayer) -> [(turn, clause)])`. HzDeepTime.py registers its World tab (code 2) and its facts when
BUG creates it; without HzDeepTime (or without this patch) the screen is exactly as before. A clause is told as
given (kind "told", default weight) in the paragraph of its span.

Anchors were checked against `staging\JK\Assets\Python\Contrib\HzHistory.py` (= the live file, 2026-12-05): each
occurs exactly once at a line start. Proof: `staging\DT\_work\patch_history_check.py` applies this payload to a copy,
compiles it (Python 3 here; the py24 compile run covers the copy too) and draws the World tab with stub screens in
`test_dt.py`.

```file
Assets/Python/Contrib/HzHistory.py
```

```anchor
class HistoryScreen:
```

```insert-before
# horizons-deeptime begin - a registry of extra tabs and Book facts (round 13: Contrib\HzDeepTime.py registers the World tab)
EXTRA_TABS = []			# [(code, widget name, label, draw(screen), input(screen, widget name) -> bool)]
FACT_SOURCES = []		# [callable(iPlayer) -> [(turn, clause)]]
def registerTab(code, name, label, draw, handle):
	for t in EXTRA_TABS:
		if t[0] == code:
			EXTRA_TABS.remove(t)
			break
	EXTRA_TABS.append((code, name, label, draw, handle))
def registerFacts(fn):
	if fn not in FACT_SOURCES:
		FACT_SOURCES.append(fn)
def _hzExtraFacts(iPlayer, allf):
	for fn in FACT_SOURCES:
		try:
			for t, s in fn(iPlayer):
				allf.append((int(t), "told", {"text": s}))
		except:
			_log("a registered Book source")
def _hzDrawExtra(scr):
	for t in EXTRA_TABS:
		if scr.tab == t[0]:
			try:
				t[3](scr)
			except:
				_log("a registered tab")
			return True
	return False
def _hzExtraInput(scr, name):
	for t in EXTRA_TABS:
		if name == t[1]:
			scr.tab = t[0]
			scr.drawTabs()
			scr.drawPage()
			return True
	for t in EXTRA_TABS:
		if scr.tab == t[0]:
			try:
				if t[4](scr, name):
					return True
			except:
				_log("a registered tab's input")
	return False
# horizons-deeptime end
```

```file
Assets/Python/Contrib/HzHistory.py
```

```anchor
			x -= 12 * len(label) + 40
```

```insert-after
		# horizons-deeptime begin - the registered tabs, left of the Book
		for t in EXTRA_TABS:
			try:
				screen.deleteWidget(t[1])
			except:
				pass
			col = "<color=200,200,200>"
			if self.tab == t[0]:
				col = "<color=255,220,120>"
			screen.setText(t[1], "", f[2] + col + t[2] + "</color>", 1 << 1, x, 12, 0, FontTypes.TITLE_FONT, eWid, 0, 0)
			x -= 12 * len(t[2]) + 40
		# horizons-deeptime end
```

```file
Assets/Python/Contrib/HzHistory.py
```

```anchor
		if self.tab == 1:
```

```insert-before
		# horizons-deeptime begin - a registered tab draws its own page
		if _hzDrawExtra(self):
			return
		# horizons-deeptime end
```

```file
Assets/Python/Contrib/HzHistory.py
```

```anchor
			if name == "HzHistTabBook":
```

```insert-before
			# horizons-deeptime begin - a registered tab and its page's widgets
			if _hzExtraInput(self, name):
				return 1
			# horizons-deeptime end
```

```file
Assets/Python/Contrib/HzHistory.py
```

```anchor
	allf.sort(key=_factKey)
```

```insert-before
	# horizons-deeptime begin - facts of the registered sources (the world's climate)
	_hzExtraFacts(iPlayer, allf)
	# horizons-deeptime end
```

```file
Assets/Python/Contrib/HzHistory.py
```

```anchor
	out.sort()
```

```insert-before
	# horizons-deeptime begin - the registered facts, told as given
	for t, k, d in _by(sf, "told"):
		add("told", d["text"])
	# horizons-deeptime end
```
