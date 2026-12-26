# Fact check TK (the Hour) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source (URL) |
|---|---|---|---|---|
| TXT_KEY_BUILDING_HZ_STRASBOURG_ASTRONOMICAL_CLOCK_PEDIA | the 1350s cockerel "is believed to be the oldest automaton in the world" | IMPRECISE (automata are far older - Ctesibius and Hero, in this same batch; the claim is about the oldest that survives) | "it is believed to be the oldest surviving automaton in the world." | https://en.wikipedia.org/wiki/Strasbourg_astronomical_clock |

Author's doubts resolved: the 1949 ammonia clock was built at the US National Bureau of Standards (Harold Lyons) - "shown in the United States in 1949" is correct; the 2019 SI fixes the caesium hyperfine frequency at exactly 9 192 631 770 Hz, so "still the number on which the world's clocks agree" is correct; maser -> laser line is standard history (Townes); "at first above all for ships at sea" is fair (the first US Navy radio time signals of 1904-05 were for navigation). Balance doubts are not fact questions.

Confirmed in passing (not findings): Galileo-Baliani quotation and citation as on Wikiquote (Drake, Galileo at Work, pp. 399-401); Cook "Mr Kendal's watch had answered beyond all expectation, by pointing out the longitude of this place..." verbatim in Gutenberg 15777 (mid-sentence there; the quote is an excerpt, sense unchanged); Tompion clocks 13 ft pendulums, period four seconds, seven seconds a day (Wikipedia "Royal Observatory, Greenwich"); Schwilgue's 30 workers, 1838-1843, procession at 12:30 (Wikipedia). Vitruvius, Thoreau and CGPM wordings were verified by the author against primary texts and match the standard editions.

checked: 5 quotations, 5 wonders (4 WW + 1 NW), 0 events, 11 other texts; findings: 1

## Applied

The 1 finding applied in `gen_tk.py` (text only). None left for the coordinator.

- gen: last line `WW  HZ_TEDDINGTON_CAESIUM_CLOCK ... 7680 ...` (the generator's building listing, no error)
- verify: `verify_tk: 11 buildings (NW 1, REG 6, WW 4), 5 technologies, 0 problems`
- validate: `ERRORS: 0   WARNINGS: 0`
