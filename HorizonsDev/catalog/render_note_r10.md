Rendered with `render_r10.py` (headless Edge) on 2026-11-17 and looked at: `render\strata_desktop.png` (1280 wide, light),
`render\strata_desktop_dark.png` (1280, dark theme), `render\strata_phone.png` (390 wide, light), `render\strata_tiles_phone.png`.
- Desktop: header with the round-10 switch and status line, six number tiles, the tile diagram beside the rules, ten game
  frames in two rows of five, the 45-row table (7 columns, no sideways scroll at 1280), solar table, marks table,
  measured tiles, pillage / option / engine, known gaps, the remove command. Fixed after the first look: the table had
  9 columns and was cut at the right (yields and marks merged into two columns); "complementarys"; ratios now with one
  decimal; the first cells of the stacked rows on a phone were pushed right by an empty label (now unlabeled cells);
  the marks table's first column was right-aligned.
- Dark theme: every colour follows the page's tokens (diagram, chips, table, captions readable).
- Phone (390): no sideways scroll; chips wrap; the diagram shrinks to the column; each table row stacks as label / value
  pairs with the improvement's button and name heading it; game frames one per row.
- Not looked at: hover and lightbox behaviour (a click on a game frame opens the shared lightbox, as on the other tabs).
- Second pass (17:xx, with the game's help text): the status line reads "Round 10 installed 17 November 2026 ... round 10
  included"; the tab's note says the game's text is under More; the Tiles view's 23 round-10 boxes show "In the game" with
  the game's lines (the resources a survey or reef can find are named, the Rectenna's Beamed Power line in the game's
  warning colour), then the numbers of the files. Desktop and phone looked at again; no layout change from the first pass.
