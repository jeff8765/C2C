# Review of batch ID - civics in live categories, part 1 (reviewer r11-rev-c, 2026-11-28)

## 1. Rebuild and re-check

| check | before (07:34, partial plan) | after (final plan) |
|---|---|---|
| `gen_id.py` | 15 civics, ten on fallbacks | 15 civics, all on their plan technologies but Universal Suffrage / Constitutional Court (live by design) |
| `names_r11.py --batch ID` | 0 clashes | 0 clashes |
| `validate_r11.py staging\ID` | ERRORS 0, WARNINGS 3 | ERRORS 0, WARNINGS 3 (R11-F4 = the three thread pairings) |
| `verify_id.py` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0, NOTES 48 |

No change to the generator was needed.

## 2. Rulings

- Decision 14 / 16 pairings: ID pairs a civic with the round-11 thread that owns the civic's planned technology (the
  reading the coordinator accepted with ID; the Campaign Committee Room is left out, as decision 16 says).
  `content\r11\review\pairings_r11.py` checks each name against the owning thread's staged XML by exact Type: Political
  Club (RF, Political Parties) on Two-Party System, Pamphlet Press (RF, Pamphleteering) on Free Press, Safety
  Inspectorate (RG, Occupational Safety) on Tripartism - all present, all on the civic's own technology; 0 errors.
  Note: Tripartism's live Labor Union is a national wonder, which the AI does not value in BuildingHappinessChanges
  (CvPlayerAI.cpp 14484) - the plan's line, harmless. RF and RG are not reviewed yet: re-run the check after them.
- No tech-less civic, nothing merged, no bGlobal technology, `iInflation` absent, property line with weight, anarchy
  as the live categories (verifier). Category sizes after the round: Government, Rule, Economy 21 (decision 6.3).
- These are sidegrades, not ladders: no ladder test applies.

## 3. Facts

The helper report (`research\factfetch\fetch_049_a77f1625e9.md`) is applied as notes_ID.md lists (Washington's "dangers
of party", Estonia's internet voting in LOCAL elections, Virginia burgesses to a General Assembly, Hawkwood "buried with
great honour", Bellah's examples softened, Miller 2008 and Austria 1957 / Czechoslovakia 1920 removed). Checked today
from pages myself: Machiavelli, The Prince ch. 12 - Marriott's translation reads "they are disunited, ambitious and
without discipline, unfaithful" (Wikisource) - the text's "disunited, ambitious and unfaithful" is a fair indirect
report; Milton's Areopagitica "Who kills a man kills a reasonable creature, God's image; but he who destroys a good
book, kills reason itself" (Wikiquote) - the text reports it indirectly without "God's image", kept. The other
memory items in notes_ID.md (Boyen law 1814, Medellin 1968, Puebla 1979, the 1984 Instruction, Sweden 1766 / Denmark
1770, First Amendment 1791, W. H. Russell 1854, Magna Carta cl. 35, FCC auctions 1994, Sheppard-Towner 1921) are
standard history and stated without disputed figures; kept.

Living faiths: Civil Religion and Liberation Theology are told from their own documents (Rousseau, Bellah; Medellin,
Gutierrez, Puebla, Romero), including the Vatican's 1984 warning, without judgement. Texts ASCII, no percent sign,
strategies without digits; no text names its technology's era.

## 4. Open

Re-run `gen_id.py`, `verify_id.py`, `pairings_r11.py` after the reviews of RF and RG.
