# Batch JK: the one line in BUG's module list (payload, round 12 Act III)

Same format as `patch_mainui_JK.md`, but the target is XML, so the fences are XML comments:
`<!-- horizons-history begin ... -->` / `<!-- horizons-history end -->` (no double hyphen inside a comment). With
this line BUG creates `HzHistory.HzHistory(eventManager)` at start (`BugConfig.EventsHandler`, the pattern of
`<events module="WoodlandCycle"/>`): the module adds its event handlers and the shortcut Alt+Ctrl+H itself, so
`CvEventManager.py` is not edited (DECISIONS_R12 4).

The anchor is the core WoodlandCycle line, not round 2's `<init module="HorizonsBench"/>`: that line is a pack line of
its own (backup `init.xml.pre-horizons2.bak`) and an anchor must survive the removal of other batches.

```file
Assets/Config/init.xml
```

```anchor
	<events module="WoodlandCycle"/>
```

```insert-after
	<!-- horizons-history begin - the History screen (round 12 Act III, batch JK): event handlers and Alt+Ctrl+H -->
	<events module="HzHistory"/>
	<!-- horizons-history end -->
```
