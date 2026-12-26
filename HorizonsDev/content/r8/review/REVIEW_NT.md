ACCEPTED (r8-rev-units, 2026-11-15) - no BLOCKER, no FIX; notes only

# Review of batch NT (20 traditions, 5 veteran lines of 3 ranks)

Reviewer: r8-rev-units. Read: `notes_NT.md`, `capstone_tag_NT.md`, `traditions_NT.tsv`, `_work\gen_nt.py` (table),
both module files, every text. Scratch: `content\r8\review\_work\r8-rev-units\` (`schema_order.py`, an inline table of
every promotion's combats, exclusions, effects, technology and era gate).

Runs: `verify_nt` 0 problems; `hz_validate` 121 errors / 6 warnings, all explained in the notes (20 TECH_DUMMY -
decided by the coordinator; 75 NS combats; 15 + 5 line kind unknown to the tool; 10 draft technologies; 1
`iWorkRateModifier`); `validate_r8` 21 errors / 1 warning = the 20 TECH_DUMMY (decided) and the `iWorkRateModifier`
pair (finding 2); `names_r8 --batch NT` 0 clashes; my schema check: every tag declared for its element.

## Findings

1. **NOTE - the coordinator's check: no empty qualification.** Every one of the 20 traditions lists between 1 and 11
   unit combats (Stage 1 - entertainers; Flask, Bell 2; Mine, Wheel, Home 3; Tale 11), so none falls into the
   "empty list = every unit" case of `isPromotionValid`. The 15 veteran ranks list 26 combats each, minus PACIFIST and
   `UNITCOMBAT_HZ_SPACE_CIVIL`, with `MinEraType C2C_ERA_NANOTECH`.
2. **NOTE - `iWorkRateModifier` (Tradition of the Home) is real.** `CvPromotionInfo::read` reads it into
   `m_iWorkRatePercent` (`CvInfos.cpp` 4773), the merge copies it (5460), and `CvUnit` applies it to workers
   (`CvUnit.cpp` 20831-20834, inside `isWorker()`). The validate_r8 error "not used by any live PromotionInfo" and the
   R8-N6 warning are tool caution: a free grant needs no AI value. Reported for the tool's owner.
3. **NOTE - effects fit their threads** (the coordinator's second check). Arena +5 percent strength for foot / mounted /
   gun; Brush +1 sight for scouts (topographical drawing); Stage +1 happiness from entertainers; Tale +10 percent
   experience (Napoleon's reading of campaigns); Inn +10 heal in friendly lands (the Royal Road's stages); Lens +1
   sight for ships / artillery; Flask +10 collateral for siege and rockets (smokeless powder); Mine city attack for
   siege and hill work for workers (Messines); Wheel enemy roads for wheeled / tracked / caravans (Red Ball Express);
   Wing +5 evasion for aircraft; Seal -10 percent upkeep (Vindolanda strength report); Shadow evasion / withdrawal
   for spies and recon (Walsingham); Wall +10 city defence; Bell heal and investigation for healers and police; Altar
   heal after victory (chaplains); Beast +15 vs animals; Grove forest / jungle defence (Jaeger); Cloud defence on the
   sea terrains (FitzRoy's storm warnings); Home +10 work rate (Bazalgette's drainage); Mind +10 collateral protection
   (shell shock). All modest, all one characteristic effect, as guide 7 asks. Every tag is read by
   `CvPromotionInfo::read` (bEnemyRoute 4742, iEvasionChange 4751, iHillsWorkModifier 4771, iCelebrityHappy 4790,
   iVictoryHeal 4797, iInvestigationChange 4938 ...).
4. **NOTE - veteran lines.** Effects small (+15 city defence, +10 percent strength at rank 3, upkeep -15) and all AI-scored.
   Rank-3 technologies are live and enabled: Star Lifting x144, Generation Ships x139, Planetary Terraforming x137,
   Cultural Evolution x139, Cosmic Perspective x140. Ranks 1-2 stand on ten draft technologies; re-check the names once
   `TECH_PLAN_R8.tsv` has its round-8 rows (`USE_R8_TECHS` switch exists).
5. **NOTE - facts (all 25 history paragraphs read; spot-checked more than a third against my knowledge of the
   sources):** IOC 23 June 1894 with Vikelas; Weir at West Point 1834-1876 with Whistler as pupil (the text does NOT
   make Eastman his pupil - right, Eastman graduated in 1829 and taught beside him); Comedie-Francaise 8 August 1680;
   Galileo's telescope before the Venetian lawmakers 25 August 1609; Poudre B 1884 / Lebel 1886; Messines 7 June 1917,
   19 mines at 3:10; Red Ball Express 25 August - 16 November 1944, 5,958 vehicles, 12,500 tons; Central Flying School
   12 May 1912; Vindolanda tablet 154 figures; Walsingham, Phelippes, Gregory, Babington 1586; Malta 18 May - 8
   September 1565; Metropolitan Police Act June 1829, Nightingale school 9 July 1860; Chaplain Corps 29 July 1775;
   Royal Charter storm October 1859 and FitzRoy's cones / Times forecasts; Bazalgette's 82 + 1,100 miles; Myers in The
   Lancet 13 February 1915; Dyson 1960; Daedalus 1973-1978; Biosphere 2 1991-1993 (crew unnamed - good); UNEF
   7 November 1956, Pearson, 1988 prize; the Arlington guard since 2 July 1937, The Old Guard since 1948. No
   quotation (the Napoleon maxim is paraphrased, as it should be when translations differ). ASCII only.
6. **NOTE - for the game test** (as the notes list): a unit trained in a capstone city gets its tradition, a
   non-qualifying one does not, the tradition never appears in the pick list; the veteran lines appear on a Stellar
   home-guard unit and not on a WWI tank.
