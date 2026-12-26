# Batch JK: the History screen's four insertions into the main interface (payload, round 12 Act III)

Format of round 11's `staging\LG\Python\patch_screens_LG.md` (read by an `apply_core_patch_*.py` of the LG kind:
`check | apply | revert --root R`). The `file` block names the target below the mod root; each `anchor` block is a
text that occurs exactly once, at the start of a line, in that file; the `insert-after` / `insert-before` block that
follows it is inserted right after / right before the anchor. Every inserted text is ONE block fenced by
`# horizons-history begin` / `# horizons-history end` (blank lines around the fence belong to the inserted text);
revert removes exactly the inserted text. Tabs as in the target file; the target is LF.

The blocks only CALL `Contrib\HzHistory.py` (a pack file of batch JK) inside `try` / `except` with a traceback, as the
city governor's blocks call `CityGovernor` (`HorizonsDev\governor\install_governor.py`). They coexist with the
governor's six `# CITYGOVERNOR-...` blocks in the same file: no anchor here is in or next to a governor block, no
governor anchor is in or changed by a block here, and each installer strips only its own fences
(`_work\proof_blocks_jk.py`, both install orders).

```file
Assets/Python/Screens/CvMainInterface.py
```

## 1. Create the button (interfaceScreen, after the debug button of the top-left row)

`x` is then the debug button's place; the History button goes one step right of it, hidden. `HzHistory.mainButton`
moves it next to the last button that is shown.

```anchor
		btn = "DebugBtn0"
		artPath = CyArtFileMgr().getInterfaceArtInfo("INTERFACE_DEBUG_SCREEN_BUTTON").getPath()
		x += dx
		screen.setImageButton(btn, artPath, x, y, iSize, iSize, eWidGen, -1, -1)
		screen.setStyle(btn, "Button_HUDSmall_Style")
		screen.hide(btn)
```

```insert-after
		# horizons-history begin - the History button (round 12 Act III, batch JK), one step right of the debug button
		try:
			import HzHistory
			HzHistory.createButton(screen, x, y, iSize, dx)
		except:
			import traceback
			traceback.print_exc()
		# horizons-history end
```

## 2. Show / hide it (end of evalIFT)

One call at the end of `evalIFT` instead of a line in each of its four branches: shown exactly when the build-list
button is shown (`IFT == INTERFACE_SHOW` and not the city screen), hidden otherwise.

```anchor
	def showParallelMapsScreenButton(self):
```

```insert-before
		# horizons-history begin - the History button is shown exactly when the build-list button is (batch JK)
		try:
			import HzHistory
			HzHistory.mainButton(screen, IFT, bCityScreen, getattr(self, "bDebugModePython", False))
		except:
			import traceback
			traceback.print_exc()
		# horizons-history end

```

## 3. Hover (handleInput, the mouse-over branch, after the debug button's tooltip)

```anchor
			elif NAME == "DebugBtn":
				self.updateTooltip(screen, "Debug screen")
```

```insert-after
			# horizons-history begin - hover of the History button (batch JK)
			elif NAME == "HzHistoryBtn":
				try:
					import HzHistory
					HzHistory.hover(self, screen)
				except:
					import traceback
					traceback.print_exc()
			# horizons-history end
```

## 4. Click (handleInput, the click branch, after the debug button)

```anchor
			elif NAME == "DebugBtn":
				UP.showDebugScreen()
```

```insert-after
			# horizons-history begin - click on the History button opens the screen (batch JK)
			elif NAME == "HzHistoryBtn":
				try:
					import HzHistory
					HzHistory.click()
				except:
					import traceback
					traceback.print_exc()
			# horizons-history end
```
