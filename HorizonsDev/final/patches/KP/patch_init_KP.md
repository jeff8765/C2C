# Payload of batch KP for `Assets\Config\init.xml` (round 12 Act I)

One insertion. Anchor: the core line `\t<events module="WoodlandCycle"/>` (exactly once). Insert AFTER it - and after
the `horizons-history` block of batch JK when that block is present (JK uses the same anchor; the order JK, KP keeps
both removals byte exact). Use the anchor line's own line end (the anchor ends with CRLF in the live file, the file
is otherwise LF - see `staging\JK\_work\INSTALL_JK.md` section 2).

```
	<!-- horizons-worldwright begin - map works, markers, repair, Sol process (round 12 Act I, batch KP) -->
	<events module="HzWorldwright"/>
	<!-- horizons-worldwright end -->
```
