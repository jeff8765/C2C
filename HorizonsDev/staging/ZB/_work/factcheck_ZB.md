# Fact check ZB (round 7 stories) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction (ready wording) | source |
|---|---|---|---|---|
| TXT_KEY_EVENT_TRIGGER_HZ_ZB_E05_GUANO_ISLANDS_1 | "In 1840 the first cargoes of Peruvian guano reached Liverpool" | IMPRECISE | "In the early 1840s the first cargoes of Peruvian guano reached Britain;" (1840 is the first contract with Myers of Liverpool; the first full cargoes left Callao in 1841, and sources differ on the first arrival and port) | https://liverpoolhistorysocietyquestions.blogspot.com/2011/04/wj-myers-and-co.html ; https://heritage.lrfoundation.org.uk/stories/guano-the-perilous-cargo-of-flammable-and-noxious-fertiliser |

Checked and found right: Kanesh / Assur letters and Lamassi; the British Museum glaze tablet as early secret writing; Caracalla AD 212 and Cassius Dio's revenue motive (inheritance and manumission taxes); Polybius 10.28 on five generations for qanat builders; Docta sanctorum patrum (1320s, hockets, consonances allowed); Walter of Henley - the horse "is obliged to have the sixth part of a bushel of oats every night", "nothing but his skin", "ten pennyworth of grass ... fit for the larder" (Lamond translation via Curtler, Project Gutenberg 16594); Grotius, Loevestein 1621, De jure belli ac pacis 1625; Stockholms Banco 1661 and the Estates' bank 1668; Edison 1877 and Bouillaud's ventriloquism charge 1878; Otis 1854; Dunlop 1887, Hume's wins 1889, Thomson's earlier patent; Moondog Coronation Ball 21 March 1952; Long Beach 10 March 1933, 5:54 pm, Field Act a month later; Borlaug's 1965 convoy; Skylab, Esperance, 400 dollars, paid 2009; Bitcoin pizza 22 May 2010; Mountain Pass, about 60 spills 1984-1998, separation stopped 1998.

checked: 0 quotations (Walter of Henley paraphrase and the Docta phrase, both right), 0 wonders, 18 events, 54 choice texts; findings: 1

## Applied

The finding applied in `gen_zb.py` (popup text and the source column). Nothing for the coordinator.

* `python staging\ZB\_work\gen_zb.py` -> `gen_zb: table checks passed`
* `python staging\ZB\_work\verify_zb.py` -> `verify_zb: all checks passed`
* `python tools\hz_validate.py "<HZ>\staging\ZB"` -> `ERRORS: 0   WARNINGS: 0`
