ACCEPTED (after fixes applied by the reviewer, 2026-11-15)

# Review of batch CP - "the Altar" (religion and philosophy as ideas)

Reviewer `r8-rev-threads-3`, 2026-11-15, under `DECISIONS_R8.md`. Snapshot before my edits:
`review\_work\r8-rev-threads-3\before\CP\`.

Checks at the end (final plan of 08:50; no CP technology moved):
* `gen_cp.py` -> 15 buildings (NW 2, REG 9, WW 4), 73 texts, 28 art rows, 0 re-homes
* `verify_cp.py` -> `15 buildings (NW 2, REG 9, WW 4; 2 for space cities, Envoy slots on 3), 7 technologies, 0 problems`
* `validate_r8.py staging\CP` -> `ERRORS: 0   WARNINGS: 0`; `names_r8.py --batch CP` -> 0 clashes

## Findings

1. **FIX (applied)** - Asceticism quotation "Sit in thy cell and thy cell will teach thee all." - Abba Moses: the
   saying is genuine (alphabetical collection, Moses 6), but the English wording comes from Wikipedia's "Desert
   Fathers" excerpt list, which names no translator or source (fetched today). Replaced by a cited translation:
   "Go and stay in a cell; your cell will teach you everything." - Abba Moses (John Wortley, Give Me a Word: The
   Alphabetical Sayings of the Desert Fathers, 2014, saying 6, as cited by Wikiquote "Moses the Black"); source
   column updated.
2. **FIX (applied)** - display name `BUILDING_HZ_HASTINGS_CENTER` "Hastings Center": a living private institute
   (DECISIONS_R8 rule 2). Display name now the historical founding body, "Institute of Society, Ethics and the Life
   Sciences" (free in `names_r8.py`); the pedia already tells the founding and the later name; the Bioethics strategy
   text names the new name. Type and art id unchanged.
3. **FIX (applied)** - facts a reader would notice: White Deer Grotto Academy "the Tang poet Li Bo ... in the early
   ninth century" - the hermit of the White Deer Grotto is the scholar-official Li Bo (Li Bo 773-831, of the
   Zhenyuan years 785-805), not the poet Li Bai, whose name is also romanised Li Bo -> "the Tang scholar Li Bo (not
   the poet Li Bai) lived in retirement around 800"; Asceticism pedia "by his death in 356, wrote Athanasius, the
   desert had become a city" (the Life of Antony says it of the years of his withdrawal, not of 356) -> "his
   biographer Athanasius wrote that monks had made the desert a city"; capstone pedia "a council founded in 1989"
   (sources say 1988) -> "a council founded for the centenary".
4. **NOTE** - the two space buildings (coordinator's question), judged at 300-450 citizens: Settlement Ethics
   Council 0.5 culture per citizen (170-225 culture) against live space REG culture per citizen Sunward Promenade 1.0
   (c110), Axial Park 1.5 (c113), Festival of a Thousand Hulls 3.0 (c127); Hall of Quiet happiness 5 percent of
   population (17-22) against live space REG Stanford Torus 4 (c108), Cylinder Archipelago 6 (c119), Habitat
   Constellation 8 (c124), Habitat Belt 10 (c130), Sunward Habitat Shell 12 (c133). Both are at the low end of the
   live space range for column 126: modest, as DECISIONS rule 8 wants. Kept.
5. **NOTE** - capstone `BUILDING_HZ_CAPSTONE_ALTAR` ("World's Parliament of Religions", the 1893 name, not the
   living council's): Comparative Religion (middle of the thread); needs 3 Ascetics' Retreats, 2 Disputation Halls,
   1 Faculty of Religious Studies - all three never obsolete, the first two on earlier technologies, the third on the
   capstone's own technology (fine: built in the same era); counts scale with map size as round 7's do; never
   obsolete, no replacement, `bNeverCapture`, tradition block immediately before `<MapCategoryTypes>`. Its global
   bonus is +1 per target building (4 per city with all three) - inside round 7's capstone size. It is a prerequisite
   of the Concord's first station: buildable in any later era, so it holds.
6. **NOTE** - no temple of a living religion: the buildings are retreats, faculties, academies, a house of debate
   (Akbar's Ibadat Khana), a refugees' quarter, an ethics committee, a silent room; Jain, Buddhist, Hindu and
   Christian traditions are described with respect and plainly. Envoy slots on 3 buildings (Ibadat Khana 2, capstone
   2, Settlement Ethics Council 1) with the tag of `specialists_YS.tsv`.
7. **NOTE** - quotations checked: Abelard (W. J. Lewis, Fordham Sourcebook: "...through doubting we come to
   questioning and through questions we perceive the truth" - fetched), Castellio (Wikipedia's English, fetched),
   Max Mueller's "He who knows one, knows none" (Introduction to the Science of Religion), Fyodorov (IEP), the
   Nuremberg Code principle 1, COSPAR Resolution 26 (1964) - genuine and correctly attributed. Comparative Religion
   keeps its arrow from Psychoanalysis (historically younger, DECISIONS list); its pedia does not claim descent from
   it.
8. **NOTE** - play: ordinary buildings within the live envelope of their columns (Disputation Hall +3 research at
   c46 is the strongest; it needs a Library); wonders' effects modest (Ibadat Khana -25 percent anarchy = round 7's
   Munster); the Institute's +2 research per Research Ethics Committee is +2 per city - inside the NW pattern.

9. **FIX (applied, from `review\OVERLAPS_R8.md`)** - the Ibadat Khana pedia retold story ZF E04_THURSDAY_DEBATES
   (the order of the debaters, 1578, Navsari, the Jesuits of 1580). The debates are now one sentence ("where scholars
   of many faiths debated the questions of religion before him from 1575"); added instead what the house stood for:
   the abolition of the jizya in 1564 and the court's name for the policy, sulh-i kul, "peace with all". The Din-i
   Ilahi and the rediscovery of the site stay. 125 words; checks unchanged (0 problems, 0 / 0).

## Files changed by the reviewer

`staging\CP\_work\gen_cp.py` (table only) and the regenerated outputs. `notes_CP.md` not edited (this review is the
record of the changes).
