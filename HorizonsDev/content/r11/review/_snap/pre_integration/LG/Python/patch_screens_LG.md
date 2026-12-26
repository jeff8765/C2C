# Batch LG: the two screen insertions for 21 civic categories (payload of `_work\apply_core_patch_lg.py`)

Read by `staging\LG\_work\apply_core_patch_lg.py` (check | apply | revert --root R). Each `file` block names the
target below the mod root, each `anchor` block a text that occurs exactly once at the start of a line in that file,
and the `insert-after` block that follows it is inserted right after the anchor. Every inserted text is ONE block
fenced by `# horizons-grandeur begin` / `# horizons-grandeur end`; revert removes exactly it.

Both are pure insertions after the line that sets the column step, so the screens' own lines (and round 7's TX blocks
in the same files) stay as they are. With rows that fit, neither changes anything.

## 1. Foreign Advisor, Info tab (DECISIONS_R11 6.6; civics\CIVICS_NOTES_R11.md "Screens for 21 categories")

Row width is (N + 5) x dx + 32 (N civic categories; dx = icon + 8). With 21 categories it no longer fits below 1920
pixels. The column step is capped so that the row fits the scroll panel (xRes - 14 wide), and the civic icons shrink
with it (column step / civic icon, in pixels): 1920 unchanged (72 / 56), 1680 -> 62 / 48 and 1600 -> 59 / 48 (icons
unchanged), 1440 -> 53 / 45, 1366 -> 50 / 40 (icons unchanged), 1280 -> 47 / 39. The leader picture keeps its size. `dx1`, `dx2` and `iOff` are computed from `dx` after the insertion, as before.

```file
Assets/Python/Screens/Advisors/CvForeignAdvisor.py
```

```anchor
		dx = iSize0 + 8
```

```insert-after
		# horizons-grandeur begin - 21 civic categories: the column step and the civic icons shrink so that the row
		# fits the panel ((N + 5) x dx + 32 <= xRes - 14); a row that fits keeps them (Contrib\HzGrandeur.py, batch LG)
		try:
			dx = min(dx, max(24, (xRes - 46) // (iCivicOptions + 5)))
			iSize1 = min(iSize1, dx - 8)
		except:
			pass
		# horizons-grandeur end
```

## 2. Civics screen, icon display (`drawCivics0`)

A category row is (civics x (iSize + 12) + 28) wide and starts at x 0 when it does not fit, so at 1440 and 1280 pixels
a 21-civic row runs off the right edge. The step is capped to the panel for the LONGEST row, so all rows keep one
step and stay aligned; the icons shrink with it (1440: 66 / 54, 1280: 58 / 46). The list display (the player's
choice, `UserSettings\CivicScreen.txt` Type 1, `drawCivics1`) is not touched. The selection frame of
`selectCivic` keeps the screen's own size (2 pixels larger than the icon at most).

```file
Assets/Python/Screens/Advisors/CvCivicsScreen.py
```

```anchor
		dx = iSize + 12
```

```insert-after
		# horizons-grandeur begin - 21 civics in a category: when the longest row would run off the panel, every row
		# gets the narrower step that fits it, and the icons shrink with it (Contrib\HzGrandeur.py, batch LG)
		try:
			iLongest = 0
			for civics in CivicData.civicLists:
				if len(civics) > iLongest:
					iLongest = len(civics)
			if iLongest and iLongest * dx + 28 > wScroll:
				dx = max(24, (wScroll - 28) // iLongest)
				iSize = min(iSize, dx - 12)
		except:
			pass
		# horizons-grandeur end
```
