# Engine variants rebuilt7 and rebuilt7g (round 8 "Crescendo", 2026-11-14, r8-engine)

Line numbers below refer to `engine\c2c\Sources` in the **rebuilt6** state (before these patches) unless they say
"patched". Everything marked READ was read in the source; RUN = seen in a real game run by an earlier round; OFFLINE =
read from the bytes of a save file with `engine\save_victories.py` (no game started); UNVERIFIED = not checked.

## 0. Status

| variant | = | built | installed | game-tested |
|---|---|---|---|---|
| `rebuilt7` | rebuilt6 + `apply_patches7.py` (E1 victories in old saves, F1 food overflow) | 2026-11-15 00:44, sha1 b4d8bae5789c | no | no |
| `rebuilt7g` | rebuilt7 + `apply_patches7g.py` (G1 religion / corporation font characters) | 2026-11-15 01:29, sha1 e8f88e9b500d | no | no |
| (M1) | `apply_patches7m.py` (a Mastery win is reported as VICTORY_SCORE) | **not built** - in neither variant (section 4b) | - | - |

- Nothing under `<mod>\Assets` was touched, `dllswap.py use` was not run, the game was not started, `verify_dll.py` was
  not run (it starts the game). The installed DLL is still `rebuilt6` (`dllswap.py status`: sha1 9abe4b7ff768).
- `engine\c2c\Sources` (the canonical source tree, `git -C engine\c2c diff`) now holds rounds 1-6 **+ apply_patches7.py**
  (E1, F1). G1 is NOT in that tree: it was applied only to the build copy. If G1 is adopted after test F0, run
  `python engine\apply_patches7g.py` so the tree matches the installed variant.
- `dllswap.py` line 83 now reads `KNOWS_AUTOMATE_PERFORM = ('rebuilt6', 'rebuilt7', 'rebuilt7g')` (changed 2026-11-15
  on the coordinator's word): both new variants contain round 6's AUTOMATE_PERFORM, so switching to them must not warn
  about `Horizons_QP_CIV4AutomateInfos.xml`. `dllswap.py status` lists both (rebuilt7 b4d8bae5789c, rebuilt7g
  e8f88e9b500d). Install steps: section 8.

## 1. Source state - reproduced before patching (READ / RUN of the scripts)

`scratchpad\r8engine\repro.sh`: `git archive` of tag v44.BETA.8419 (`engine\c2c` HEAD a08cb8c) + `apply_perf_patches.py`,
`apply_perf_patches2.py`, `apply_perf_patches3.py`, `apply_perf_patches4.py`, `apply_patches5.py`, `apply_patches6.py` in
that order gives a `Sources` tree byte-identical to `engine\c2c\Sources` as found (`diff -rq`: no difference; 20 files
modified against the tag). The rebuilt6 DLL was built from that tree (build log `dll\rebuilt6\build6c_FinalRelease.log`,
sources last modified 2026-11-12 21:41, build 23:19) and its sha1 equals the installed DLL.

## 2. E1 - victories added to the XML after a save was made

### The defect (READ)

- `CvInitCore` keeps the per-game victory switches as `int m_iNumVictories` + `bool* m_abVictories` (CvInitCore.h
  336-337). They are saved as a plain count + array: write `CvInitCore.cpp` 1990-1991, read 1745-1751 - no Type names,
  no remapping (unlike techs, buildings, game options, which use `WRAPPER_READ_CLASS_ARRAY`).
- `getVictory(i)` (1125-1133) returns **false** for `i >= m_iNumVictories`. `CvGame::isVictoryValid` (CvGame.cpp
  5300-5304) is that getter. So a victory appended to the XML after the save was made is "not valid" in that save.
- Effects of "not valid": `CvGame::testVictory(eVictory, eTeam)` returns false at once (CvGame.cpp 7257);
  `CvPlayer::canConstruct` refuses every building whose `VictoryPrereq` is that victory (CvPlayer.cpp 6834-6840) and
  `canCreate` every such project (6963-6965); the victory screen (`CvVictoryScreen.py`) and the replay
  (CvReplayInfo.cpp 91-98) leave it out.
- `refreshVictories` (1055-1069, all switches true, count = `GC.getNumVictoryInfos()`) runs only for a new game
  (`resetGame()` 589). Loading copies whatever the save holds.

### The player's saves (OFFLINE, `engine\save_victories.py`)

| save | saved count | switches |
|---|---|---|
| `OneDrive\Documents\My Games\Beyond the Sword\Saves\single\jeffr March 21, AD-0895` (the 161-city game, Nov 2024; read from a copy) | **10** (SCORE, TIME, CONQUEST, DOMINATION, CULTURAL, RELIGIOUS, SPACE_RACE, DIPLOMATIC, SCIENTIFIC, TOTAL) | all 10 ON |
| bench copies `large_t3309` (reference save of the earlier `verify_dll.py` runs) and `standard_t65`, in the round-1 session's `scratchpad\benchsaves` (`...\99ec33f0-...\scratchpad\benchsaves`) | 10 | all ON |
| `bench\run_saves\r7late\AutoSave_Initial_April 12, AD-1752` (a new game of round 7) | 11 (+ DYSON_SWARM) | all ON |

So in the player's 2024 game `VICTORY_DYSON_SWARM` (index 10 of the live XML; the 10 older ones keep indices 0-9) is
off today, and round 8's victories would be off too. **Separate finding that limits what E1 can do there:**
`VICTORY_TOTAL` (Mastery) is ON in that save (and in the bench's round-7 new game: `refreshVictories` ticks every
victory by default; a player can untick Mastery only in the custom-game setup), and while
Mastery is valid `CvGame::testVictory()` clears every other winner ("only Mastery Victory is achievable",
CvGame.cpp 7485-7503); the Mastery score (`CvTeam::getTotalVictoryScore`, CvTeam.cpp 7308-) does not count
building-threshold victories. So in that save E1 makes the Dyson Swarm and round-8 victories *valid* (their buildings
become buildable, the victory screen shows them), but none of them can END the game while Mastery is on. That is a
design question for the endgame authors, not an engine defect.

### The change (`apply_patches7.py`, CvInitCore.cpp, patched lines 1745-1766)

Before:

```cpp
	SAFE_DELETE_ARRAY(m_abVictories);
	WRAPPER_READ(wrapper, "CvInitCore", &m_iNumVictories);
	if (m_iNumVictories > 0)
	{
		m_abVictories = new bool[m_iNumVictories];
		WRAPPER_READ_ARRAY(wrapper, "CvInitCore", m_iNumVictories, m_abVictories);
	}
```

After: the same lines, followed by

```cpp
	if (m_iNumVictories < GC.getNumVictoryInfos())
	{
		bool* abVictories = new bool[GC.getNumVictoryInfos()];
		for (int iI = 0; iI < GC.getNumVictoryInfos(); ++iI)
		{
			abVictories[iI] = (iI < m_iNumVictories) ? m_abVictories[iI] : true;
		}
		SAFE_DELETE_ARRAY(m_abVictories);
		m_abVictories = abVictories;
		m_iNumVictories = GC.getNumVictoryInfos();
	}
```

`GC.getNumVictoryInfos()` is valid at that point: victories load in `LoadPreMenuGlobals` (CvXMLLoadUtilitySet.cpp 793),
before any save can be opened. `m_iNumVictories == 0` with a NULL array is safe (the copy loop never reads it).

### Every reader and writer of the count (READ) - all consistent with the longer array

| where | what it does | with E1 |
|---|---|---|
| `getNumVictories()` / `getVictories()` (CvInitCore.h 133, 135; inline, not exported) | used only by `resetGame(pSource, ...)` 671 | copies the extended count + array |
| `setVictories(n, ab)` (1108-1123, DllExport) | clear, then copy n entries | the exe's copies between init cores (loaded / ini / game) keep the extension |
| `getVictory(i)` / `setVictory(i, b)` (1125-1142, DllExport) | bounds-checked against `m_iNumVictories` | in bounds for every XML victory |
| `clearVictories` (1049-1053), `uninit` (139-143), `refreshVictories` (1055-1069), `resetGame()` (589) | new game / teardown | untouched; new games unchanged |
| `read` (1745-1751) | count + array from the save | extended when the save holds fewer than the XML |
| `write` (1990-1991) | count + array | writes the XML count from then on: the save format is unchanged and an older DLL reads such a save normally |
| `CvGame::isVictoryValid` / `setVictoryValid` (CvGame.cpp 5300-5310) | getter / setter above | - |
| `PBGameSetupData::iNumVictories / abVictories` (CvStructs.h 808-810, CvStructs.cpp 725-726, CyStructsInterface1.cpp 108-109) | Pitboss NEW-game setup struct filled by the exe | unrelated to loading a save |
| class layout | no member, no virtual function added (`read` / `write` are virtual, CvInitCore.h 273-274; the exe calls them through the vtable) | layout and exports unchanged |

Multiplayer: every machine reads the same save with the same XML (asset checksum), so every machine extends the same
way - no out-of-sync risk. The exe's own uses of the ini / loaded init core go through `read` / `setVictories` /
`getVictory` (the only exported victory functions, checked in the export table): UNVERIFIED which of them the exe calls
when, but every path ends in one of the consistent functions above.

### The opposite case: a save with MORE victories than the XML (e.g. after uninstalling a module victory) (READ)

Unchanged by E1 (the new block does nothing when the saved count is >= the XML count) and harmless: the array keeps the
saved length; every reader loops `i < GC.getNumVictoryInfos()` (CvGame.cpp 271-313, 626-648, 7453, 7487, 9030;
CvPlayerAI.cpp 21795, 21938, 22069, 22143, 23176, 26199, 26302; CvCityAI.cpp 6328; CvTeam.cpp 5004; CvTeamAI.cpp 1507;
CvReplayInfo.cpp 92; Python screens loop `GC.getNumVictoryInfos()`), which is below the saved count, so every access is
in bounds; the writer writes the longer array back unchanged. Pre-existing limit, not fixable without Type names: a
victory REMOVED or INSERTED in the middle of the list shifts every later switch by one (true before and after E1). Module
victory files load in file-name order (ENGINE_FACTS_R8_ENDGAME 1d): new round-8 files must sort so that they are
appended after the existing ones, never between.

### What else E1 changes

Only loading a save that holds fewer victories than the XML; there the new victories become valid: their
`VictoryPrereq` buildings / projects become buildable, `testVictory` evaluates them, the AI's generic victory loops count
them (e.g. `AI_getStrategyHash` 23176-23287 counts valid victories only when researching a repeat tech, and for a
building-threshold victory with no flags it only counts a running countdown; `AI_projectValue` CvCityAI.cpp 6328-6334
values project thresholds of valid victories). It also turns ON a new victory the player could never have chosen - the
new-game default. New games and saves made with the current XML: no change at all.

### Game tests for the bench owner (E1)

| id | save (always a COPY) | DLL | look at | expected |
|---|---|---|---|---|
| E1-0 | none - `python engine\save_victories.py <save>` | - | saved count + switches | player's save: 10, all ON (already done, table above) |
| E1-1 | player's 2024 save copy | rebuilt6 | Python console: `[(i, gc.getVictoryInfo(i).getType(), CyGame().isVictoryValid(i)) for i in range(gc.getNumVictoryInfos())]` | 0-9 True, 10 DYSON_SWARM False (and every round-8 victory False) - proves the defect (test V0) |
| E1-2 | same | rebuilt7 | same | all True |
| E1-3 | same, then save it (`ctl:savetest=`), then `save_victories.py` on the new file | rebuilt7 | saved count | count = XML count (11, or 15 with round 8), all ON |
| E1-4 | the save of E1-3 | rebuilt6 | E1-1 list | all True (format unchanged; old DLL reads the longer array) |
| E1-5 | new game (`quickstart=1`) | rebuilt7 | E1-1 list | all True, as with rebuilt6 (new-game path untouched) |
| E1-6 | `verify_dll.py rebuilt7` with a save written with the CURRENT XML (e.g. `bench\run_saves\r7late\...AD-1752`, 11 victories) | - | all steps | ALL PASS (E1 is a no-op there, F1 is a no-op below 1,028 citizens). CAUTION: `verify_dll.py` reuses the cached reference `bench\out\ref_fp` whatever save it is given (lines 95-98) - move `ref_fp` aside before using another save, or the comparison is against the wrong game. With the 10-victory reference save `large_t3309` the `save` / `roundtrip` digests MAY legitimately differ after the first turn (one more valid victory); a difference right after LOADING would be a real fault. `det1` / `det2` (new games) must pass either way |
| E1-7 | player's save copy, rebuilt7, Mastery on | eyes, victory screen | the Dyson Swarm row shows; the Coordinator is buildable once its techs are known; no win by it while Mastery is on (test V4) |

## 3. F1 - food eaten by a city of 1,028 or more citizens

### The defect (READ)

`CvCity::getFoodConsumedByPopulation` (CvCity.cpp 6016-6019) returns
`getPopulationPlusProgress100(iExtra) * getFoodConsumedPerPopulation100() / 10000` in 32-bit ints. With the live defines
(`Assets\XML\GlobalDefines.xml` 418-423: FOOD_CONSUMPTION_PER_POPULATION 4, ..._PERCENT 20) the factors are
100 P and 400 + (100 P - 200) x 20 / 100 = 360 + 20 P (6003-6014), so the product is 100 P x (360 + 20 P): 2,146,430,000 at
1,027 citizens (fits), 2,150,576,000 at 1,028 (passes 2^31 - 1 = 2,147,483,647). The city then eats a negative amount
(e.g. -183,536 instead of 245,960 at 1,100 citizens with an empty food box).

### The change (`apply_patches7.py`, CvCity.cpp 6016, patched 6016-6022)

Before:

```cpp
int CvCity::getFoodConsumedByPopulation(const int iExtra) const
{
	return getPopulationPlusProgress100(iExtra) * getFoodConsumedPerPopulation100() / 10000;
}
```

After:

```cpp
int CvCity::getFoodConsumedByPopulation(const int iExtra) const
{
	const int64_t iEaten = static_cast<int64_t>(getPopulationPlusProgress100(iExtra)) * getFoodConsumedPerPopulation100() / 10000;
	return iEaten > MAX_INT ? MAX_INT : static_cast<int>(iEaten);
}
```

(plus a two-line comment). The README's one-liner, with the clamp the brief asked for; `MAX_INT` is CvGameCoreDLL.h 175.

### Why it cannot change anything else

- Same factors, same call (including the existing quirk that `getFoodConsumedPerPopulation100()` is called without
  `iExtra`); only the width of the product changes. Where the 32-bit product fitted, the 64-bit product is the same
  number and the division by 10000 truncates the same way (both factors are >= 0 for every population: P100 >= 0 and
  the per-citizen factor is >= 380 when P100 > 100, else 400), so the result is bit-identical below 1,028 citizens.
- The clamp acts only above about 103,600 citizens (0.2 P^2 + 3.6 P > 2^31 - 1); no content comes near.
- Callers (READ): `foodConsumption` 6021-6027, `foodWastage` 6049, CvCityAI.cpp 729, 4662, 9436, 12266 (AI food
  balance), CvGameTextMgr.cpp 30870 (food help). All receive the same value below 1,028 citizens.
- Neighbours checked and NOT changed (no overflow before far larger cities): `getPopulationPlusProgress100` (100 x pop),
  CvCityAI.cpp 4671, 7631, 10594, 12292 (per-citizen factor x a population or a count; about 21 million at 1,000
  citizens). UNVERIFIED for other city functions at 1,000+ citizens (growth threshold, happiness, health) - not part of
  this brief.

### Game tests (F1)

No content reaches 1,028 citizens, so the test forces it. In a new game (or a copy of any save), Python console, a city
`c` of the active player:

```
c.setFood(0); c.setPopulation(1000); print c.foodConsumption(False, 0)
c.setFood(0); c.setPopulation(1100); print c.foodConsumption(False, 0)
```

`foodConsumption(False, 0)` (CyCity.cpp 467, CvCity.cpp 6021-6027) = eaten - 0 - healthRate (<= 0, so it only adds)
+ wastage (>= 0, depends on the surplus), so compare the two DLLs on the SAME city state. Expected: at 1,000 citizens
both DLLs print the same number (eaten part 203,600 in both). At 1,100: rebuilt7 prints at least 245,960 (the eaten
part); rebuilt6's eaten part is -183,536 (its wastage term may then be large because the city seems to have a surplus),
so the two numbers differ. Decisive: `c.foodDifference(True)` is hugely negative with rebuilt7 (a city of 1,100 cannot
feed 245,960) and positive with rebuilt6.

## 4. G1 - religion and corporation font characters (variant rebuilt7g only)

### How the DLL numbers the font symbols (READ)

The exe calls `CvGameTextMgr::assignFontIds(iFirstSymbolCode, iPadAmount)` (CvGameTextMgr.cpp 34794-34914, exported)
and the DLL hands out codes from `iFirstSymbolCode`:

1. 3 yields from the first code; pad up to a multiple of `iPadAmount`; 4 commerces; pad; pad again (4 < 25).
2. Religions: 2 codes per entry of `GC.getReligionInfos()`, `setChar(c)` then `setHolyCityChar(c + 1)` (34836-34842).
3. Corporations: 2 codes per entry, `setChar` / `setHeadquarterChar` (34845-34851).
4. Pad (twice if the four lists were short); `iSavePosition`; properties at `iSavePosition + FontButtonIndex`,
   invisibles at `iSavePosition - 23 + FontButtonIndex`, bonuses at `iSavePosition + 125 + FontButtonIndex`; the 33
   named symbols (`MAX_NUM_SYMBOLS`, CvEnums.h 1078) just below the bonuses, aligned down to a multiple of the pad.

The religion and corporation lists are TGA-padded at that moment: right after loading they are sorted by `iTGAIndex`
(CvXMLLoadUtilitySet.cpp 801-808, 823-830) and at the end of `LoadPreMenuGlobals` filled up to `GAMEFONT_TGA_RELIGIONS`
/ `GAMEFONT_TGA_CORPORATIONS` (both 50, `Assets\res\Fonts\GameFont_GlobalDefines.xml` 7-12) with filler entries of TGA
index -1 appended at the END (962-966). The fillers are removed only by `RemoveTGAFiller` (2683-2710) from
`CvInitCore::reset` (CvInitCore.cpp 165), i.e. when a game is set up. The live numbers prove the call happens while the
lists are padded: with 29 + 23 entries `iSavePosition` would be 450, but the game reports 550 (below).

But the four religion / corporation setters ignore the code they are given (CvInfos.cpp 17357-17370, 17726-17739):
`m_iChar = 8550 + 2 x TGA`, `m_iHolyCityChar = 8551 + 2 x TGA`, `m_iChar = 8550 + 2 x (50 + TGA)`,
`m_iHeadquarterChar = 8551 + 2 x (50 + TGA)` - the codes the vanilla exe produces when it passes 8483 (comment 34797).
Every other symbol class (yield, commerce, property, invisible, bonus: CvInfos.cpp 13783, 13892, 25829, 26991,
CvBonusInfo.cpp 80; named symbols via `gDLL->setSymbolID`) stores the code it is given.

### What this install's exe passes (RUN evidence, `bench\out\oh1_help_dump.tsv`, written by the bench in a real game)

YIELD_FOOD 256, PRODUCTION 257, COMMERCE 258; COMMERCE_GOLD 275 ... ESPIONAGE 278; PROPERTY_CRIME 550 ...; HAPPY_CHAR 625
... RANDOM_CHAR 657; bonuses 675 + FontButtonIndex (round 7: wheat 675; new cells 908-924 SEEN rendering in the city
screen, `bench\out\r7p_city\shots\glyph_city_screen_tab1.png`); RELIGION_JUDAISM 8550 ... SCIENTOLOGY 8606.
Running the algorithm above by hand with `iFirstSymbolCode` 256 and `iPadAmount` 25 reproduces every one of the
DLL-numbered values: yields 256-258, pad to 275, commerce 275-278, pad to 300 and again to 325, religions 325-424,
corporations 425-524, pad to 550 = `iSavePosition` (crime 550), bonuses from 675, named symbols 675 - 33 = 642 aligned
down to 625 (happy 625 ... random 657). So the exe passes 256 and pads by 25 (the vanilla exe: 8483), and the
religion block the DLL reserves in this numbering starts at **325**, the corporation block at **425**: each exactly 8225
below the vanilla codes 8550 / 8650 - the same offset as every symbol class from the commerce row on (275 = 8500 - 8225,
550 = 8775 - 8225, 625 = 8850 - 8225, 675 = 8900 - 8225). The exe draws code `250 + 25 r + c` from texture row r,
column c (vanilla: `8475 + 25 r + c`) for every row checked (commerce row 1, happy row 15, bonus rows 17-26); only the
yields sit 2 cells off in row 0 (the exe passes 256, not 258), which this change does not touch.

Whether codes 8550-8749 really draw nothing in this install is NOT confirmed in the game (test F0). The evidence for
"high codes fail": the pedia resource page writes `unichr(8483 + k)` / `unichr(8852)` (Python `PediaBonus.py` 172-185)
and the real picture shows the numbers without their icons (`content\r8\research\r8-res-faith\crop_pedia2.png`).

### Precondition (READ, `Assets\XML\GameInfo\CIV4ReligionInfo.xml`, `CIV4CorporationInfo.xml`; no module has either file)

With G1 the code of a religion is `325 + 2 x (its position in the TGA-sorted list)`; it equals the vanilla-equivalent
`325 + 2 x TGA` only while the TGA indices are 0 .. N-1 without gaps and without duplicates. Checked: religions 0-28
(29 entries) and corporations 0-22 (23 entries), both contiguous (`scratchpad\r8engine\tga_check.py`). A validator for
new religions / corporations must keep it so (round 8 example TGA 29 / 23 continues the sequence - fine; a gap would
shift every later glyph by one cell).

### The change (`apply_patches7g.py`, CvInfos.cpp; one line in each of four functions + a two-line comment each)

| function | before | after |
|---|---|---|
| `CvReligionInfo::setChar(int i)` 17357-17360 | `m_iChar = 8550 + m_iTGAIndex * 2;` | `m_iChar = i;` |
| `CvReligionInfo::setHolyCityChar(int i)` 17367-17370 | `m_iHolyCityChar = 8551 + m_iTGAIndex * 2;` | `m_iHolyCityChar = i;` |
| `CvCorporationInfo::setChar(int i)` 17726-17729 | `m_iChar = 8550 + (GC.getGAMEFONT_TGA_RELIGIONS() + m_iTGAIndex) * 2;` | `m_iChar = i;` |
| `CvCorporationInfo::setHeadquarterChar(int i)` 17736-17739 | `m_iHeadquarterChar = 8551 + (GC.getGAMEFONT_TGA_RELIGIONS() + m_iTGAIndex) * 2;` | `m_iHeadquarterChar = i;` |

Resulting codes in this install: religion TGA t = 325 + 2t (holy city 326 + 2t): Judaism 325/326 ... Scientology
381/382; corporation TGA t = 425 + 2t (headquarters 426 + 2t): CORPORATION_1 425/426 ... CORPORATION_ULTSOLDIER 469/470.
Under the vanilla exe (first code 8483) the result is exactly today's hard-wired codes.

### What else G1 changes / does not change (READ)

- Only the four stored numbers. Readers: `getChar`, `getHolyCityChar`, `getHeadquarterChar` (CvInfos.cpp 17347, 17362,
  17715, 17731; not exported - checked in the export table) used by the DLL's text building (city bar
  `buildCityBillboardString`, help texts) and by Python through `getChar()` calls (20 uses) and
  `getHolyCityChar` / `getHeadquarterChar` (18 uses). No Python file or DLL line hard-codes 8550-8749 or does arithmetic
  on these codes (grep of `Assets\Python` and `Sources`).
- Not saved (infos are not part of a save), not in the asset checksum (`CvReligionInfo::getCheckSum` 17635-,
  `CvCorporationInfo::getCheckSum` 18178- do not include the characters): save-neutral, MP-neutral.
- The codes 325-524 are not used by any other symbol class (yields/commerce end at 278, invisibles start at 527,
  properties at 550).
- Residual assumption (shared with properties, invisibles, bonuses, which already use the passed code): the exe calls
  `assignFontIds` while the lists are padded. If it ever called it again after `RemoveTGAFiller` (29 + 23 entries),
  corporations would move to 383+ under G1 - and bonuses / properties would move today already. The in-game values
  550 / 675 show it does not (at least up to the bench's dumps).
- Python's own hard-wired `unichr(8483 + k)`, `unichr(8850-8853)` (PediaBonus.py, PediaBuilding.py 111, PediaTerrain.py
  98, CvTechChooser.py 34, GPUtil.py 29) are a separate Python problem, unchanged.

### Game tests (G1), in this order

The ids F0 / F1 are those of ENGINE_FACTS_R8_FAITH section 7 (font tests) - not the food fix F1 of section 3.

| id | DLL | what | expected |
|---|---|---|---|
| F0 | rebuilt6 or rebuilt7 | player's save copy (religions exist): a city bar on the map with a religion and a holy city, the religion advisor's city table, a help line with a religion icon, a corporation HQ city; Python `gc.getReligionInfo(0).getChar()` | char 8550; icons missing (or garbage). If they SHOW, G1 is not needed - stop, do not install rebuilt7g |
| F1 | rebuilt7g | same places; Python: `[gc.getReligionInfo(i).getChar() for i in range(gc.getNumReligionInfos())]`, the same for `getHolyCityChar`, corporations `getChar` / `getHeadquarterChar` | 325, 327, ... 381 / 326 ... 382; 425 ... 469 / 426 ... 470; each religion / corporation shows the emblem of its own cell (facts 3.2: emblem on a round badge; the odd cell adds the small gold star for holy city / HQ) |
| F1b | rebuilt7g | unchanged classes: yields 256-258, commerce 275-278, PROPERTY_CRIME 550, HAPPY_CHAR 625, wheat 675, round-7 glyphs 908-924 in the city screen (repeat of round-7 G1 / G2) | identical to rebuilt6 |
| F1c | rebuilt7g | both font sizes: the same city bar at a high and a low resolution (`GameFont.tga` / `GameFont_75.tga`) | icons at both sizes |

## 4b. M1 - a Mastery win is reported as VICTORY_SCORE (PREPARED, NOT BUILT)

Found by r8-res-endgame (ENGINE_FACTS_R8_ENDGAME.md 10c, side finding 1). The coordinator's request to let it ride in
the rebuilt7g build arrived while that link was already running; it was not to cost an extra link, so it is in
**neither** variant. `engine\apply_patches7m.py` holds it for the next engine build (`--check` passes on the current
tree; not applied to `engine\c2c\Sources`).

The defect (READ, CvGame.cpp 7485-7503 and 7609-7637): `CvGame::testVictory()` searches the `bTotalVictory` entry.
When Mastery is valid it `break`s before `iVictoryTypeMastery = iI;` is reached, so the variable keeps its initial 0;
the winners of the Mastery turn limit (`bMastery`) and of the Mercy rule in a Mastery game (`bMercy`) are both pushed
with that index (7633) and `setWinner` declares victory 0 = VICTORY_SCORE ("Score victory" text, no Mastery movie;
statistics, replay and Hall of Fame record a score victory).

Before / after (the assignment moves above the inner `if`):

```cpp
		if (GC.getVictoryInfo((VictoryTypes)iI).isTotalVictory())
		{
			if (isVictoryValid((VictoryTypes)iI))
			{
				... aaiWinners.clear(); ... bMastery = true; ...
				break;
			}
			iVictoryTypeMastery = iI;
		}
```

```cpp
		if (GC.getVictoryInfo((VictoryTypes)iI).isTotalVictory())
		{
			iVictoryTypeMastery = iI;
			if (isVictoryValid((VictoryTypes)iI))
			{
				... (unchanged) ...
				break;
			}
		}
```

Why nothing else changes: with Mastery NOT valid the assignment ran before as well and the loop continues exactly as
before; `iVictoryTypeMastery` is read only at 7633; the declared victory type matters only once the game is won (the
win text / movie at 8736-8758, `CvStatistics`, the replay, the Hall of Fame). With Mastery valid the Mercy-rule winner
also changes from SCORE to TOTAL, which is what the comment at 7485 intends ("Mercy rule will need to use a victory
type ... mastery").

Test M1 (after a build with it; bench, new game with every victory ticked, e.g. `quickstart=1`): play past turn
`speedPercent / 10` (testVictory does nothing before that, 7436), then in the Python console
`CyGame().setMaxTurns(CyGame().getElapsedGameTurns())` and end the turn. Expected: the game is won by the best Mastery
score and `gc.getVictoryInfo(CyGame().getVictory()).getType()` is `VICTORY_TOTAL` (rebuilt6 / rebuilt7 / rebuilt7g:
`VICTORY_SCORE`); the won popup names the Mastery victory and plays its movie.

## 5. Builds

Both in the copy `scratchpad\c2cbuild7` (no spaces / apostrophes) with the mod's own toolchain:
`dll\rebuilt7\build7.sh <tag>` (= `C2C_VERSION=v44.BETA.8419`, `Tools` on PATH, `cmd //c "_MakeDLL.bat FinalRelease build"`,
log with `start` / `end` / `exit=` lines). The deploy step is not run; the copy's `..\Assets` does not exist (the
harmless `Join-Path` error at the top of each log, as in every earlier build).

| variant | started | compile | link | wall | warnings | DLL | sha1 |
|---|---|---|---|---|---|---|---|
| rebuilt7 | 2026-11-14 23:19 | full, 63 objects (PCH ready 23:35, last object 23:44) | 23:44-00:44 at Normal priority (59.7 CPU min) | 83 min (PC at 100 percent load from other work) | only the pre-existing CvPlayer.cpp(7226) C4244 and LNK4089, exactly as rebuilt6 | 10,326,016 bytes (= rebuilt6) | b4d8bae5789c |
| rebuilt7g | 2026-11-15 00:48 | incremental in the same copy after `apply_patches7g.py --src=<copy>\Sources` (only CvInfos.cpp differs from the canonical tree): 1 object (Unity7, which holds CvInfos.cpp), 4 CPU min | 00:52-01:29 at Normal priority (36.4 CPU min) | 41 min | only LNK4089 (CvPlayer.cpp was not recompiled, so its old C4244 does not reappear) | 10,326,016 bytes | e8f88e9b500d |

Binary checks of rebuilt7 against its own PDB (`scratchpad\r8engine\symaddr2.ps1`, `calls.py`, `imm.py`; no game):
- `CvCity::getFoodConsumedByPopulation` (RVA 0x111950, 59 bytes; in rebuilt6 it was inlined everywhere) now reads
  `imul ecx` (signed 32 x 32 -> 64), `push 0; push 10000; push edx; push eax; call _alldiv`, then the clamp
  `test edx, edx / cmp eax, 0x7FFFFFFF / mov eax, 0x7FFFFFFF` - the F1 code.
- `CvInitCore::read` grew from 3,545 to 3,801 bytes (+256: the E1 block).
- `CvGameTextMgr::assignFontIds` (768 bytes, setters inlined) still holds the vanilla constants 8550 twice and 8551
  twice in rebuilt7 (religion + corporation); in rebuilt7g it is 704 bytes and holds none of 8548-8551 / 8650-8651:
  the four setters store the passed code (G1).
- rebuilt7g carries E1 and F1 too: `CvInitCore::read` 3,801 bytes and `CvCity::getFoodConsumedByPopulation` 59 bytes,
  as in rebuilt7. `CvGame.cpp` of the build copy is byte-identical to the canonical tree: M1 is not in it.

## 6. Interface comparison

`engine\pecompare.py` (the offline `iface` step of `verify_dll.py`; reads the files only):

| comparison | machine / linker / image base / sections | exports | imports | result |
|---|---|---|---|---|
| original (`Assets\CvGameCoreDLL.dll.pre-horizons-perf.bak`) vs rebuilt7 | same; .text 7,765,098 vs 7,752,090 virtual | 1302 = 1302, no name missing or new, ordinals equal | same 10 DLLs; msvcp71 152 vs 151 (one `wstring::erase`, already in rebuilt5 / rebuilt6 from the round-5 hover text) | compatible at the interface level |
| rebuilt6 vs rebuilt7 | same; .text 7,765,018 -> 7,765,098 virtual (+80), raw sizes equal | identical | identical function lists | compatible at the interface level |
| rebuilt6 vs rebuilt7g | same; .text 7,765,018 -> 7,765,050 virtual (+32), raw sizes equal | identical | identical function lists | compatible at the interface level |
| rebuilt7 vs rebuilt7g | same; .text 7,765,098 -> 7,765,050 (-48: the setters lost their arithmetic) | identical | identical function lists | compatible at the interface level |
| original vs rebuilt7g | as for rebuilt7 (msvcp71 152 vs 151, the round-5 import) | 1302 = 1302, ordinals equal | same 10 DLLs | compatible at the interface level |

No export, import, class layout or virtual table changed (no member or virtual function added): the exe sees the same
interface as with rebuilt6.

## 7. Files

- `engine\apply_patches7.py` (E1, F1; `--check`, `--src=<dir>`; applied to `engine\c2c\Sources`),
  `engine\apply_patches7g.py` (G1; same options; applied only to the build copy), `engine\apply_patches7m.py` (M1; same
  options; applied nowhere yet).
- `engine\save_victories.py` - offline reader of a save's victory count / switches / saved victory Types (no game).
- `engine\dll\rebuilt7\`, `engine\dll\rebuilt7g\` - DLL, PDB, build script `build7.sh` (tag `7` / `7g`), build log.
- `engine\dllswap.py` line 83 (see section 0).
- Working files (not needed later): `scratchpad\r8engine\` (repro.sh, build7.sh, tga_check.py, exports_grep.py,
  symaddr2.ps1, calls.py, imm.py), build copy `scratchpad\c2cbuild7` (deps unpacked; holds the rebuilt7g state).

## 8. Install (coordinator) and undo

1. Close the game (dllswap refuses while it runs). Run the font test F0 first with the installed rebuilt6 (or with
   rebuilt7): it decides between rebuilt7 and rebuilt7g.
2. `python engine\dllswap.py use rebuilt7` - or `use rebuilt7g` if F0 showed missing religion / corporation icons.
   It copies DLL + PDB into `Assets` and prints the sha1 (b4d8bae5789c / e8f88e9b500d). No XML file has to be removed
   (both know AUTOMATE_PERFORM).
3. Tests: E1-1 ... E1-7 (section 2), the food test (section 3), F1 / F1b / F1c for rebuilt7g (section 4), and
   `verify_dll.py` as described in E1-6. Saves made with either variant load with rebuilt6 (no format change).
4. If rebuilt7g is kept: `python engine\apply_patches7g.py` so that `engine\c2c\Sources` matches the installed DLL.
5. Undo at any time: `python engine\dllswap.py use rebuilt6` (the previous state; it knows AUTOMATE_PERFORM too).
6. M1 needs one more build: in a copy of the tree, `apply_patches7m.py --src=<copy>\Sources`, then `build7.sh`-style
   build (incremental in `scratchpad\c2cbuild7`: one unity file + a 36-60 minute link).
