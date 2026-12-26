# Batch SL (patch 16.1 "Sun Room", r16-census, 2026-12-08): its one block in the mod's own files

Read by `apply_core_patch_sl.py` (staged in `content\r16\grow\layout\stageb\`, copied to `HZ\tools` at Stage B).
One fenced block for `Assets/Config/init.xml`, inserted directly BEFORE the core line
`\t<events module="WoodlandCycle"/>`, so before every horizons block (JK's history, KP's worldwright, DT's
deeptime, LV's voyages, SW's sunward all follow that line; JK's tool needs its block directly after it). BUG calls the handlers of an event in registration order
(BugEventManager.py 195-207, 299-305), so HzGrow's load handler runs before any other Horizons module reads its
plot-indexed records (INTERFACE_GROW.md section 3).

```xml
	<!-- horizons-sunroom begin - patch 16.1 "Sun Room": the one-time pass in a grown map (HzGrow; BEFORE the other Horizons modules) -->
	<events module="HzGrow"/>
	<!-- horizons-sunroom end -->
```
