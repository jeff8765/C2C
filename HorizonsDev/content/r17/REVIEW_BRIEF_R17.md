# Round 17 "Mosaic" - brief for a reviewer

`<mod>` = `C:\Users\jeffr\Downloads\Caveman2Cosmos`, `HZ` = `<mod>\HorizonsDev`, `R17` = `HZ\content\r17`. You
review the batches named in your task, one after the other, and you FIX what you find through each batch's
generator (`R17\staging\<B>\_work\gen_<b>.py` - never hand-edit generated XML; never rename a Type or an art id
unless a name clash forces it, and then fix the art request table too). Write
`R17\staging\<B>\_work\review_<B>.md` per batch as you go (what you checked, what you changed and why, what stays
open). Finish one batch completely before you start the next. You did not write these batches: read them as a
stranger would - and as a player deciding whether each thing is worth its hammers.

## Read first

`R17\AGENT_RULES_R17.md`; `R17\DECISIONS_R17.md` - ALL of it; `R17\AUTHOR_BRIEF_R17.md` (what the author was
asked); `R17\R17_TOOLS.md` section A (commands); `HZ\content\r11\PRIMER_R11.md` sections 3 ("Costs"), 4.0, 4.2, 5
and 8; `HZ\content\r11\REVIEW_BRIEF_R11.md` (the method - its steps apply here unless this page says otherwise;
where it names round-11 tools, use round 17's); the memory note `c2c-xml-validation-gotchas.md`; each batch's
`_work\notes_<B>.md`.

## Per batch

1. **Rebuild and re-check**: generator, names `--batch <B>`, `validate_r17.py`, `cost_r17.py check`,
   `value_r17.py`, the batch's verifier. Note the last lines before and after your work.
2. **Against the plan** (`R17\research\thin_techs_r17.tsv`): every plan row of the batch has at least `need`
   items homed on it (`PrereqTech` = the row's technology, further `TechTypes` earlier); each of them COUNTS by
   decision 1 - general (no religion / corporation / civic gate), worthwhile.
3. **Worth building** - the point of this round. Read every item's XML against a live neighbour of the same kind
   and column (print it). Per item: would a player build this in most cities (ordinary) or race for it (wonder)?
   Value tool: ordinary / NW between core median and p75, World Wonder between median and 1.6 x; none of the
   flags of decision 4.4; an effect the value model scores at zero is judged by hand against a live precedent of
   the same era and cut down if it has none. Workplaces carry production and the batch's share is at least a
   third (4.5). Gates can be met in an ordinary city (4.6); requirements name live chains; effects are alive in
   that era (a bonus before its `TechCityTrade` does nothing); life at least 12 columns (4.7). Early eras
   (Prehistoric, Ancient): the numbers are in the scale of the live core buildings of the same column.
4. **Theme** (4.2): the item belongs to its technology and is not a renamed copy of a live building; a wonder's
   real date lies in the technology's era (4.3); at least a quarter of the batch are wonders.
5. **Facts**: every date, place, name and number in the texts - fetch a page yourself, starting with what the
   author marked unsure. A claim you cannot confirm is rewritten so that the text no longer depends on it.
   Proposals and studies are named as such.
6. **Text rules** (PRIMER 5; ASCII, no percent sign, no ':' in a Description, museum-label tone for weapons,
   crime, disease and waste; living faiths and peoples with respect; no living private persons; no brands).
7. **Art requests**: every picture id has a `brief` that says what the thing LOOKS like in one line (shape,
   material, setting); two items of one batch differ in silhouette; fix thin briefs.

## Hand back

Final text, at most twelve lines: per batch one line (validator and value tool before -> after, what you changed,
what stays open), then anything the coordinator must decide. Do not send messages. Then end your turn.
