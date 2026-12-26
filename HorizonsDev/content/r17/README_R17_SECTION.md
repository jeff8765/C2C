# Section "Round 17" for `HZ\README.md` (r17-tools, 2026-12-19; NOT yet in README.md)

Where it goes: after the block "Round 9 ..." in "## Rebuild after editing content", as a paragraph of the same
form. The remove line goes into "## Remove the pack", ABOVE the round-12 lines, because round 17 is the newest round
and comes out first. Fill in the install date once the coordinator has installed it. Text to paste:

---

In "## Remove the pack", before `python tools\integrate.py remove JK`:

    python tools\integrate.py remove FP FQ FH FL FM FR FI FT FU FO FS FG
                                                                             (round 17 - as a whole, first of all)

- **Round 17** goes as a whole, and first. A single round-17 batch is refused, and so is every batch of round 16 or
  older (patch 16.1 included) while round 17 is in. The remove deletes its 36 module and text files and 422 pictures.
  It also takes its 96 movie defines out of the shared `Horizons_CIV4ArtDefines_Movie.xml`. The game is then byte for
  byte as before round 17 (proved on a copy, `content\r17\INSTALL_R17.md` sections 5 and 7). **A save made while
  round 17 was installed does not load after its removal**: it holds round-17 buildings. Afterwards run
  `python tools\integrate.py check --deep --dll rebuilt21`.

In "## Rebuild after editing content", after the round-9 paragraph:

Round 17 "Mosaic" (installed <date>; 326 buildings and wonders for the 263 technologies that had fewer than two
worthwhile ones; player's guide `content\ROUND17_GUIDE.md`):
- The papers are in `content\r17\`:
  - `DECISIONS_R17.md`: the census and the rules;
  - `INSTALL_R17.md`: the unit, the tools, the sandbox proofs and the install record;
  - `R17_TOOLS.md`: the author tools;
  - `BENCH_R17.md`: the game tests;
  - `COUNTS_R17.md`: the numbers;
  - `SMOKE_R17.md`: the steps for a person's eyes;
  - `catalog\CATALOG_R17.md`: the catalogue page.
- The plan is `content\r17\research\thin_techs_r17.tsv`. The batches are FP FQ FH FL FM FR FI FT FU FO FS (by era,
  `content\r17\BATCHES_R17.tsv`) and FG (guide pages and hints). They are written under `content\r17\staging\<B>` and
  mirrored to `staging\<B>`.
- After editing a batch, run these:
  - `python -B content\r17\tools\gen_fg.py` (the guide pages);
  - `python -B content\r17\tools\_stageb\sync_staging_r17.py sync` (the mirror; it refuses while FG is stale);
  - `python -B content\r17\tools\_stageb\check_round_r17.py` (it must say WHOLE ROUND: CLEAN).
- Pictures:
  - `python art\build_art.py promote --r17`, which copies the painted masters of `art\out\r17_<b>` into `art\prod`;
  - `python -B content\r17\tools\_stageb\art_r17.py xref` / `masters` check them.
- Then `python -B tools\assemble.py --no-pack-models --dll rebuilt21 --r13-acts=I,II` and
  `python -B tools\integrate.py install --dll rebuilt21`.
- `tools\hz_r17.py` is round 17's registry for the shared tools. `python -B tools\test_stage.py install --r17-unit`
  stages the round for a bench run without installing it.
