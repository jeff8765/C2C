# Round 17 "Mosaic" - the catalogue page (r17-tools; FINAL, round 17 INSTALLED 20 December 2026)

Built on 2026-12-20 by `content\r11\catalog_wip\build_r17.py --installed "20 December 2026"` on top of round 16's page
(`content\r16\catalog\work`), with the bench's help dump. **Nothing is published**: the coordinator publishes.

**Where round 17 is read from.** The builder reads round 17 per batch (`<B>\Modules\Horizons`,
`<B>\XML\GameText\Modules\Horizons`); `HZ\final` holds the assembled game tree (`final\Assets\...`), not that layout, so
`--source` cannot point at it and the source stays the staging mirror `HZ\staging\<B>`. Checked just before the build:
`sync_staging_r17.py check` 12 batches, 0 differ; and all 36 round-17 module and text files of the mirror are byte for
byte the same as their copies in `HZ\final\Assets` (36 same, 0 differ, 0 missing) - the files the install copied.
Since the install, the game and `final` hold round 17's own 1,026 text keys; the builder now accepts a key found there
only with the very same text (1,026 same, 0 different) and still stops on any other clash. The pictures come from
`HZ\art\prod`. The game's core XML and texts are read only for names.

## The files to publish

The page is the fragment `content\r17\catalog\site\horizons-catalogue.html` (it starts with `<title>`; the picture
sheets are named by relative path). It is listed as `index.html`, the name it has in round 16's published set
(`content\r16\catalog\publish_list.json`); round 16's published `index.html` was the coordinator's copy of its fragment
with a `claude:search` line added (11,998,943 against 11,998,529 bytes). `content\r17\catalog\publish_list_r17.json` has
the same form as round 16's list: 98 entries `{"as", "path"}`.

**Against round 16's published set** (`content\r16\catalog\publish`):
- **CHANGED: 1** - the page.
- **NEW: 5** - `img/ic/7.webp` (icon atlas 7: the 326 round-17 buttons, 64-pixel cells from index 7168) and
  `img/sp/53.webp` to `img/sp/56.webp` (the 96 wonder paintings, 24 a sheet, 720 x 480).
- **Unchanged: 92** - every older picture file. The page names them by the same path; their bytes are round 16's
  published files (`content\r16\catalog\publish\img`). Nothing was removed.

Only the 6 CHANGED and NEW files need sending, if the coordinator republishes round 16's artifact in patch mode.

| served as | absolute path | bytes | sha1 (first 12) |
|---|---|---:|---|
| `index.html` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\horizons-catalogue.html` | 12,655,917 | a0d358f81331 |
| `img/ic/7.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\ic\7.webp` | 572,488 | 85866b93d02c |
| `img/sp/53.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\53.webp` | 560,348 | e629e10467fd |
| `img/sp/54.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\54.webp` | 652,360 | dd041c9aed6e |
| `img/sp/55.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\55.webp` | 548,176 | 2fcdd136ec7a |
| `img/sp/56.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\56.webp` | 519,564 | 999c53147aec |

The page: 12,655,917 bytes against round 16's 11,998,529. The five pictures are byte for byte those of the first
build of 2026-12-19.

There is also one self-contained file: `content\r17\catalog\horizons-catalogue.html`, 79,016,096 bytes (sha1
2d98c4e745a1; round 16's was 74,554,455). All 97 picture files are inlined in it as CSS variables. It has no web-font
link and no external reference at all; the builder stops if it finds one.

**The install switch** is set: `window.HZ_R17_INSTALLED = "20 December 2026";`. The status line of the page says "Round 17
installed 20 December 2026", and so does the Mosaic tab's status box ("Read from the files of the install. The help
text on the round's cards is the game's own, dumped on the bench.").

### All files the page names (98: the page + 97 pictures)

| # | served as | absolute path | bytes | sha1 (first 12) | against round 16 |
|---:|---|---|---:|---|---|
| 1 | `index.html` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\horizons-catalogue.html` | 12,655,917 | a0d358f81331 | CHANGED |
| 2 | `img/ic/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\0.webp` | 1,855,156 | 0244e835b7c3 | same |
| 3 | `img/ic/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\1.webp` | 1,787,438 | 221315fb4a7d | same |
| 4 | `img/ic/2.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\2.webp` | 1,796,386 | 25e3da75cb0c | same |
| 5 | `img/ic/3.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\3.webp` | 1,465,728 | a5dbd799e92c | same |
| 6 | `img/ic/4.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\4.webp` | 1,113,144 | 4c76be79057b | same |
| 7 | `img/ic/5.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\5.webp` | 49,910 | 1a663d58da05 | same |
| 8 | `img/ic/6.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ic\6.webp` | 20,514 | 9b76e7f4b4d8 | same |
| 9 | `img/ic/7.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\ic\7.webp` | 572,488 | 85866b93d02c | NEW |
| 10 | `img/sp/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\0.webp` | 546,730 | bd6e00db3e14 | same |
| 11 | `img/sp/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\1.webp` | 546,628 | b20219780329 | same |
| 12 | `img/sp/2.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\2.webp` | 537,398 | 2c1fae99e889 | same |
| 13 | `img/sp/3.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\3.webp` | 532,200 | 016451ee0406 | same |
| 14 | `img/sp/4.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\4.webp` | 541,282 | d93ef6e92698 | same |
| 15 | `img/sp/5.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\5.webp` | 524,224 | 87b10483fac2 | same |
| 16 | `img/sp/6.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\6.webp` | 565,338 | 5fbf60ac23a9 | same |
| 17 | `img/sp/7.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\7.webp` | 573,272 | 3d08a5bf3508 | same |
| 18 | `img/sp/8.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\8.webp` | 624,946 | 98ef816c7b6b | same |
| 19 | `img/sp/9.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\9.webp` | 716,148 | 47dc456584f1 | same |
| 20 | `img/sp/10.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\10.webp` | 652,988 | 0f177e1cfc32 | same |
| 21 | `img/sp/11.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\11.webp` | 620,042 | 8392b96cd8d5 | same |
| 22 | `img/sp/12.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\12.webp` | 634,358 | 0831b0ee5ba7 | same |
| 23 | `img/sp/13.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\13.webp` | 658,342 | dc7a5a1b55dc | same |
| 24 | `img/sp/14.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\14.webp` | 716,176 | 6d370e572ca2 | same |
| 25 | `img/sp/15.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\15.webp` | 671,050 | 8f6f13d29e73 | same |
| 26 | `img/sp/16.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\16.webp` | 626,234 | 493f942a0a62 | same |
| 27 | `img/sp/17.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\17.webp` | 679,172 | eaf39f4071a3 | same |
| 28 | `img/sp/18.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\18.webp` | 637,110 | 2cbb24b9f9ab | same |
| 29 | `img/sp/19.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\19.webp` | 565,450 | 2ed4cb3095c6 | same |
| 30 | `img/sp/20.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\20.webp` | 609,894 | 54455f2c28a9 | same |
| 31 | `img/sp/21.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\21.webp` | 557,288 | 158572a4cd30 | same |
| 32 | `img/sp/22.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\22.webp` | 551,018 | 69bc3007838a | same |
| 33 | `img/sp/23.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\23.webp` | 612,692 | 7425af4c8948 | same |
| 34 | `img/sp/24.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\24.webp` | 385,704 | eb01c5f3a6f0 | same |
| 35 | `img/sp/25.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\25.webp` | 577,596 | 66721e3ae4dd | same |
| 36 | `img/sp/26.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\26.webp` | 627,240 | c09af15c8d69 | same |
| 37 | `img/sp/27.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\27.webp` | 523,740 | 6726c421e2d0 | same |
| 38 | `img/sp/28.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\28.webp` | 524,216 | 720aeaae2a52 | same |
| 39 | `img/sp/29.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\29.webp` | 535,928 | 5c1448452ca0 | same |
| 40 | `img/sp/30.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\30.webp` | 547,276 | f9b6a499fcf8 | same |
| 41 | `img/sp/31.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\31.webp` | 534,170 | a338a56e7dab | same |
| 42 | `img/sp/32.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\32.webp` | 524,296 | a7f8f3371552 | same |
| 43 | `img/sp/33.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\33.webp` | 523,966 | 4884d696dbaa | same |
| 44 | `img/sp/34.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\34.webp` | 510,474 | 00ed631befb8 | same |
| 45 | `img/sp/35.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\35.webp` | 531,614 | f8c8a4186fe9 | same |
| 46 | `img/sp/36.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\36.webp` | 578,238 | 58a1ebfe03d0 | same |
| 47 | `img/sp/37.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\37.webp` | 501,836 | 60007bcda94d | same |
| 48 | `img/sp/38.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\38.webp` | 501,048 | 6829b89c5c9e | same |
| 49 | `img/sp/39.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\39.webp` | 550,314 | ed1612612c1b | same |
| 50 | `img/sp/40.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\40.webp` | 554,980 | 0ef6df141e22 | same |
| 51 | `img/sp/41.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\41.webp` | 556,266 | 6219af10e39f | same |
| 52 | `img/sp/42.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\42.webp` | 69,790 | ab4af19a8bfa | same |
| 53 | `img/sp/43.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\43.webp` | 554,190 | 92cf9318052e | same |
| 54 | `img/sp/44.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\44.webp` | 319,400 | 9642fc379158 | same |
| 55 | `img/sp/45.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\45.webp` | 438,554 | 79b057c11a85 | same |
| 56 | `img/ev/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\0.webp` | 429,592 | 7994dfed5192 | same |
| 57 | `img/ev/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\1.webp` | 608,674 | 64820d03cb9f | same |
| 58 | `img/ev/2.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\2.webp` | 527,306 | 89913f51f9ef | same |
| 59 | `img/ev/3.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\3.webp` | 479,658 | 803e54978be5 | same |
| 60 | `img/ev/4.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\4.webp` | 473,852 | 928b0bc47ef1 | same |
| 61 | `img/ev/5.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\5.webp` | 506,540 | d46a0f810421 | same |
| 62 | `img/ev/6.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\6.webp` | 437,616 | 0fd4c0d57c9e | same |
| 63 | `img/ev/7.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\7.webp` | 503,064 | 4ee1899fe7d5 | same |
| 64 | `img/ev/8.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\8.webp` | 191,338 | 8cf955aa3d25 | same |
| 65 | `img/ev/9.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\9.webp` | 7,154 | 696629d2648c | same |
| 66 | `img/ev/10.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\10.webp` | 403,044 | e95df47851fa | same |
| 67 | `img/ev/11.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\11.webp` | 107,670 | 1901e00448a8 | same |
| 68 | `img/ev/12.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\12.webp` | 264,318 | b2976d227833 | same |
| 69 | `img/ev/13.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\13.webp` | 402,964 | 1f3fc44c5228 | same |
| 70 | `img/ev/14.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\14.webp` | 56,808 | 7649c573364f | same |
| 71 | `img/pt/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\pt\0.webp` | 372,710 | 05fbb36a73f2 | same |
| 72 | `img/pt/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\pt\1.webp` | 338,582 | bcdd4a9fad15 | same |
| 73 | `img/fl/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\fl\0.webp` | 41,208 | 198b73553d0a | same |
| 74 | `img/gl/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\gl\0.webp` | 20,024 | 914e9d9b1bd0 | same |
| 75 | `img/gl/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\gl\1.webp` | 8,366 | d23a810a228f | same |
| 76 | `img/gl/2.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\gl\2.webp` | 13,220 | 866a3bc8cc4d | same |
| 77 | `img/ig/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ig\0.webp` | 981,704 | cf205b3d01ad | same |
| 78 | `img/ig/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ig\1.webp` | 266,232 | ebda38e5e852 | same |
| 79 | `img/ig/2.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ig\2.webp` | 112,030 | d79443230851 | same |
| 80 | `img/ig/3.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ig\3.webp` | 679,958 | b29d5dda4062 | same |
| 81 | `img/bt/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\bt\0.webp` | 133,956 | 4e2b10d3b0a6 | same |
| 82 | `img/ig/4.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ig\4.webp` | 573,192 | 2f17452d8709 | same |
| 83 | `img/ig/5.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ig\5.webp` | 882,156 | bae859965b81 | same |
| 84 | `img/sp/46.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\46.webp` | 652,540 | 7db90e28204a | same |
| 85 | `img/sp/47.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\47.webp` | 594,580 | f16bf1cd885b | same |
| 86 | `img/sp/48.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\48.webp` | 580,494 | 33621ea6f016 | same |
| 87 | `img/sp/49.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\49.webp` | 614,280 | 7805f46b3bcf | same |
| 88 | `img/sp/50.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\50.webp` | 498,408 | 515851fc3d5c | same |
| 89 | `img/sp/51.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\51.webp` | 112,442 | cc56dfa1e48a | same |
| 90 | `img/sp/52.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\sp\52.webp` | 88,612 | 6910fc4eeb16 | same |
| 91 | `img/ev/15.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\15.webp` | 109,068 | f56fa1ac198b | same |
| 92 | `img/pl/0.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\pl\0.webp` | 4,080 | 8759498e2820 | same |
| 93 | `img/ev/16.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\ev\16.webp` | 44,608 | 1373e2a019a5 | same |
| 94 | `img/pl/1.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r16\catalog\publish\img\pl\1.webp` | 231,186 | 184c8c3156e4 | same |
| 95 | `img/sp/53.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\53.webp` | 560,348 | e629e10467fd | NEW |
| 96 | `img/sp/54.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\54.webp` | 652,360 | dd041c9aed6e | NEW |
| 97 | `img/sp/55.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\55.webp` | 548,176 | 2fcdd136ec7a | NEW |
| 98 | `img/sp/56.webp` | `C:\Users\jeffr\Downloads\Caveman2Cosmos\HorizonsDev\content\r17\catalog\site\img\sp\56.webp` | 519,564 | 999c53147aec | NEW |

## Counts (checked against `R17\COUNTS_R17.md`)

| What | Page | COUNTS_R17 |
|---|---:|---:|
| buildings, all (cards, r 17, collection "Mosaic: buildings for thin technologies") | 326 | 326 |
| - World Wonders / National Wonders / ordinary | 63 / 33 / 230 | 63 / 33 / 230 |
| thin technologies (rows on the tab) | 263 | 263 |
| eras with items | 11 | 11 |
| module and text files read | 36 | 36 |
| guide pages / hints | 18 / 12 | 18 / 12 |
| buttons / wonder paintings | 326 / 96 | 326 / 96 |
| ordinary buildings with production (value tool's rule) | 126 | 126 |
| ordinary buildings that go obsolete | 51 | 51 |
| technologies, civics, units, events | 0 | 0 |

The builder checks these numbers itself (`EXPECT` in `build_r17.py`). It fails on any difference, and also on:
- a missing picture;
- an unhandled XML tag;
- a text key already in the game;
- a MovieDefineTag that is not the define of the item's picture id;
- a wonder without its painting;
- a plan row with fewer items than its need.

The last build reported none of these: exit 0, no MISSING, no UNHANDLED, no PROBLEMS.

## Help text: the game's own, from the bench's dump

`content\r17\bench\help_dump_r17.tsv` (bench T2, run r17_T1b, 71,006 bytes): a header row `kind type name help`, then
326 rows `building<TAB>Type<TAB>name<TAB>help`, one per round-17 building, with `\n` for a new line and the game's font
characters as the engine wrote them. Every one of the 326 Types has a row; no row is for anything else; the name in each
row is the name of the text file (the builder checks all three).

**The font characters.** The dump has no legend rows. `load_dump()` takes the legend from the `symbol` rows the game wrote
in the earlier rounds' dumps (`content\r11\catalog_wip\help_dump.tsv` and `help_dump_more.tsv`; same engine, same font
code points) and words them as rounds 1-10 do. 19 code points occur:
- U+0275 the bullet (dropped; it starts a list line);
- yields U+0100 food, U+0101 production, U+0102 commerce;
- commerce U+0113 gold, U+0114 research, U+0116 espionage;
- U+0272 unhappiness, U+0273 health, U+027D Great People, U+0287 power;
- properties U+0226 crime, U+0227 flammability, U+0228 water pollution, U+0229 air pollution, U+022A disease,
  U+0232 education, U+0234 tourism, U+0236 Preparedness.

**Checked against the XML:** every "N <glyph> / Turn" line of the dump (181) names the property the building's
`PropertyManipulators` change by exactly N: 181 agree, 0 disagree. No character is left unnamed.

**What the card shows.** The conversion is the one of rounds 1-10 (`game_line` of `build_data.py`, carried into
`build_r17.py`):
- the "In the game" block is the game's lines: red obsolescence and requirement lines as warnings, links to pack
  buildings as in-page jumps, the font characters as small word labels;
- the game's help text leaves out a building's own flat yields, commerce, happiness, health and great-person points (the
  Civilopedia shows those in its stats panel), so the card's "Stats" row gives them from the XML, as for rounds 1-10;
- "From the files" (the effects worded from the XML) moves under "Requirements and history";
- the Mosaic tab's status says "The help text on the round's cards is the game's own, dumped on the bench."

The game's own words stay as written, including its "May only exist on a Earth Plot."

**Ten items read by eye** (the card's Stats + "In the game" against the staged XML and the XML wording):

| item | batch, kind | result |
|---|---|---|
| Gossip Circle | FP B | Stats +1 culture; game: +1 education / Turn, obsolete with City Planning, turns into Ancient Customs, Earth only. Matches the XML. |
| Flint Mines of Spiennes | FP WW | Stats +6 production, +3 gold, +2 Great Engineer points; game: +25% production with Flint, Great Engineer. Matches. |
| Obsidian Workshop | FP B | Stats +2 production, +2 gold; game: Builds Melee 15% faster, obsolete City Planning. Matches. The Obsidian gate is not in the game's lines; the card's requirements show it from the XML. |
| Hal Saflieni Hypogeum | FQ WW | Stats +5 culture, +3 happiness, +2 Great Prophet points; game: +3 tourism / Turn. Matches. |
| Andron (decision 19) | FL B | Stats +3 culture, +1 happiness, +1 Great Statesman point; game: +10% trade route yield. Matches the re-synced mirror. |
| Prague Astronomical Clock | FL WW | Stats 2 production, 2 gold, 5 research, 6 culture, 2 happiness, 3 GP; game: +10% research, +5 tourism, +4 education / Turn. Matches. |
| Tyre Works | FI B | Stats +3 production, +1 gold; game: +10% production, Wheeled 15% faster, +10% production with Rubber, +1 air pollution / Turn. Matches (rendered headless, see Checks). |
| Einstein Tower | FT WW | Stats 15 research, 8 culture, 3 GP; game: +10% research, 2 Scientist slots, +10 education, +5 tourism / Turn. Matches. |
| National Animal Gene Bank | FO NW | Stats 8 food, 2 production, 14 research, 2 health, 2 GP; game: +8 education / Turn. Matches. |
| Dry Ice Quarry | FS B (space) | Stats 25 production, 45 gold, 20 research; game: -5% maintenance, requires Space Colony - Venus, Venusian plot only. Matches. |

Sweet Track (FP WW) was read as well: game "+1 Trade Routes", "Requires Marsh In City Vicinity" (the game's own text
carries a stray `</color>` there; the reader drops it). Matches.

## Checks run

- **The final build (2026-12-20, after the install)**: `build_r17.py --installed "20 December 2026"` exit 0: no MISSING,
  UNHANDLED or PROBLEMS; "rounds 1-16 EQUAL to round 16's data"; 326 / 63 / 33 / 230, 263 technologies, 36 files, 18
  pages, 12 hints, 326 icons, 96 splashes (all as `EXPECT`); the same 181 / 0 glyph check. `data.json`: 3,203
  buildings, 3,203 distinct ids (no round-17 building twice now that the game holds them), 326 with r 17.
  The first try stopped on 1,026 PROBLEMS "text key ... already in the game or final" - round 17's own installed
  texts; the builder now compares the text and accepts only the same one (see the top).
- **Dry runs of the final page** (`make_dryrun_r17.py` rewritten, then `node dryrun_r17.js` with
  `HZ_R15_SWITCH="6 December 2026" HZ_R16_SWITCH="8 December 2026" HZ_R17_SWITCH="20 December 2026"`): **OK**, exit 0,
  both in fragment mode and in self-contained mode (`HZ_IMVAR_FILE=work\imvar.json`). Mosaic: 14/14 sections, 263
  technology rows, 96 paintings, 326 icons, 403 distinct links, every round-17 card linked; status "Round 17 installed
  20 December 2026" in the tab and on the page. A run WITHOUT `HZ_R17_SWITCH` now fails only on its 3 status
  expectations ("THE STATUS LINE DOES NOT SAY Round 17 - not yet installed"), as it must for an installed page.
- **Headless render of the final self-contained page** at `#mosaic`: the page status line "Round 17 installed 20
  December 2026", the tab's box "Round 17 installed 20 December 2026. Read from the files of the install. The help text
  on the round's cards is the game's own, dumped on the bench.", the tiles, the rules, the 12 hints and the census
  table rendered.

Earlier checks (2026-12-19, before the install; the page then said "not yet installed"):

- **The rebuild with the dump (23:40)**: after the FL Andron change (decision 19) and the mirror re-sync of 22:20;
  `sync_staging_r17.py check` 12 batches, 0 differ, just before. `build_r17.py` exit 0: no MISSING, UNHANDLED or
  PROBLEMS; "help dump: 326 rows; ... property glyphs against the XML: 181 agree, 0 disagree".
- **Rounds 1-16 unchanged.** `work\equality_r17.txt` says "rounds 1-16 EQUAL to round 16's data".
  - Every key is equal.
  - `buildings` gained 326 entries with r 17, merged in the order of the Buildings view.
  - Pictures add 96 cells on 4 new sheets (sp53-sp56) and 1 new icon atlas (`img/ic/7.webp`, 326 icons from index 7168).
- **Page dry run.** `node dryrun_r17.js`, with `HZ_R15_SWITCH="6 December 2026"` and `HZ_R16_SWITCH="8 December 2026"`.
  - It was written by `make_dryrun_r17.py` from `dryrun_r16.js`. It runs every view: with everything shown, then with
    each round switch from 2 to 17.
  - Result: **OK**, exit 0.
  - No undefined, NaN or `[object` tokens; balanced tags; no dead jumps.
  - Mosaic tab: 14 of 14 sections (the round, the census, the 11 eras, the counts) and 263 technology rows.
  - 96 paintings and 326 icons, all inside the atlases.
  - Every round-17 card is linked from the tab (403 distinct links: 326 buildings and the technologies of earlier pack
    rounds that have their own tab).
  - No raw text key or game markup.
  - With "only round 17": all 326 cards, and all 96 wonder paintings on their cards. The round note reads "Showing round
    17 only: 326 buildings and wonders for 263 technologies that had too few; no technology, civic or unit."
  - A jump to a round-17 card (Kebara Cave) works with the round-2 switch on.
  - The status line reads "Round 17 - not yet installed".
  - The same run in self-contained mode (`HZ_IMVAR_FILE=work\imvar.json`, 97 picture files as CSS variables) is also OK.
  - A run with `HZ_R17_SWITCH="20 December 2026"` is OK and both status lines say "Round 17 installed 20 December 2026".
- **No broken image.** Every picture cell lies inside a sheet that exists and is in `files.json`.
- **Opens offline.** Headless Chrome loaded the self-contained file from disk at `#mosaic`. The tab rendered whole:
  - the status box, the tiles, the rules and the 12 hints;
  - the census table;
  - the Prehistoric section with its 13 wonder paintings and its technology rows with buttons, links and effects.

  After the rebuild with the dump: the Mosaic tab again (the status box now says the help text is the game's own),
  and the Tyre Works card found by the search box: Stats row, "In the game" with its word labels, "Requirements and
  history" folded. The three dry runs (normal, self-contained, R17 switch) were rerun on the rebuilt page: all OK, exit 0,
  the same Mosaic numbers as above.

  Screenshots are in the session scratchpad only.

## What changed against round 16's page

- **New tab "Mosaic"** (`r17_views.js`), after Sunward. Its sections:
  - **The round:** the rules of decision 4 in short, the 12 loading-screen hints, and the first Pedia page "Mosaic".
  - **The census:** per era: technologies, items per technology, with none, with one, thin, new items.
  - **One section per era:** a gallery of the era's wonder paintings, then one row per thin technology in column order.
    Each row has three cells:
    - the technology (a link where it is a pack technology with its own tab) and its column;
    - **before round 17:** what the census counted for it, plus what it set aside as below the bar or not general;
    - **new in round 17:** each item with its button, link, World or National tag, cost, effects and obsolescence.
  - **Counts:** by era and by batch.
- **Buildings view:** 326 new cards with r 17 in the new collection "Mosaic: buildings for thin technologies". Wonder
  cards show their painting.
- **Page chrome:**
  - a "Show only what round 17 added" switch, with its note;
  - a "Round 17 installed 20 December 2026" status;
  - a seventeenth switch line, `window.HZ_R17_INSTALLED = "20 December 2026"`;
  - an Overview block "New in round 17: Mosaic";
  - an added intro sentence;
  - the round-filter comment now reads 2 to 17.
- **One correction of round 16's chrome:** the intro said "beam and ten-eight stories", a slip of round 15's
  number-to-words helper. It now says "eighteen". This is not in the data: the equality proof is unaffected.
- **Unchanged:** the technology tiles, because round 17 adds no technology, and the switches of rounds 15 and 16.

## Rebuild

```
cd HorizonsDev\content\r11\catalog_wip
python -B build_r17.py --installed "20 December 2026"
python -B make_dryrun_r17.py
set HZ_R15_SWITCH=6 December 2026& set HZ_R16_SWITCH=8 December 2026& set HZ_R17_SWITCH=20 December 2026& node dryrun_r17.js
```

`--source <root>` reads round 17 from another staging root with the same `<B>\Modules\Horizons` and
`<B>\XML\GameText\Modules\Horizons` layout. Run `content\r17\tools\_stageb\sync_staging_r17.py check` first: the mirror
must show 0 differ.
