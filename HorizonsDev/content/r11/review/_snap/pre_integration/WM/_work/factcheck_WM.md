# Batch WM - fact check (2026-11-28)

Method: the web-search allowance of the session is used up; two checker agents fetched the reference pages directly
(raw results with quotes: `factcheck_raw.md` - 30 claims, `factcheck_raw2.md` - 15 claims). Every claim of the first
drafts was checked; a claim no page confirmed was removed or rewritten to what the page says. The texts in
`wm_table.py` are the corrected ones (one-off patch `probe\fix_texts.py`).

## Corrected or removed

| text | first draft | finding | now |
|---|---|---|---|
| Cardamom | Guatemala "now grows more of it than India"; Greek and Roman writers knew it | Cardamom page: 2022 India 41,000 t, Indonesia 40,565 t, Guatemala 36,407 t; Greek / Roman use not checked | Guatemala "now grows nearly as much as India and Indonesia, the two largest producers"; taken to Guatemala before WWI by a German coffee planter (Kloeffer, page); Greek / Roman sentence removed |
| Garbling House | London kept an office of sworn garblers | not on the Grocers' Company page | "the Grocers' Company ... kept watch over the purity of the spices" (page: the Company maintained purity standards) |
| Shea | range "Senegal to Uganda"; Ibn Battuta and Mungo Park described shea butter | range ends at Sudan / South Sudan; neither traveller on the pages | Senegal to Sudan and South Sudan; first fruit at 10-15 years; Saouga nut shells (14th century); subspecies named after Mungo Park |
| Shea Butter Press | "work done by women" as a fact of history | not stated on the pages (caption: women selling shea butter) | "often organised by groups of women who own the tools and sell the butter" - FLAG for the reviewer (general literature) |
| Alfalfa | Romans called it herba medica | page: Pliny, c. 490 BC, "Median grass" | Pliny / Media / Median grass |
| Alfalfa Hay Barns | Sima Qian: alfalfa and grapes planted beside the palaces | not on the Alfalfa / Ferghana horse pages | "alfalfa seed came home with the horses" (Ferghana horse page) |
| Cowrie Shells | Ibn Battuta saw cowries shipped to Bengal for rice; "until colonial coins replaced them" | Maldives: cowries for rice (History of the Maldives); Ibn Battuta not on the page; use persisted into the 20th century | Maldives sent shells to Bengal and beyond for rice; China three thousand years; West Africa into the 20th century; 30 billion to the Bight of Benin 1500-1875 |
| Herring | Dutch fishery "the foundation of their seaborne trade" | "mother trade" not on the page; gutting / salting at sea confirmed; Golden Age link on the page | "the herring trade helped to carry the Dutch into their Golden Age"; Scania = cornerstone of the Hanseatic League's wealth |
| Herring Smokehouse | Great Yarmouth red herrings smoked for weeks, herring fair | not on the Great Yarmouth page | Nashe 1599 on the discovery of smoking near Yarmouth (Kipper page); kipper credited to John Woodger of Seahouses (page: legend, 1843) |
| Tamarind | drinks "from southern India to the Middle East"; sailors | drink use in Mexico not on page | drinks named without places; Mexico: candies (page) |
| Tamarind Confectioners | cooling drink in markets of Egypt, India, Mexico; sugar and tamarind travelled together | not on page | removed; 16th-century introduction to Mexico, candies (page) |
| Trepang | "for some two centuries"; "Australian law" | from at least about 1720; South Australia stopped licences 1906; last prau 1907; Flinders 1803 | as the page |
| Eider Ducks | Iceland supplies most of the world's down | not on the pages | removed; Vega Archipelago 2004 with eider houses (page) |
| Eiderdown Quilters | merchants sold it across Europe | not checked | general wording ("one of the costliest of bedding materials") |
| Sisal | "Planters carried sisal to German East Africa in 1893; Tanganyika a leading producer" | 1893 / German East Africa not on the pages; Hindorf, from Florida; Tanzania second producer | Hindorf brought plants from Florida to East Africa; Tanzania second after Brazil |
| Carnauba Palm | "the hardest natural wax"; three states | "among the hardest"; five states listed | "among the hardest"; "Ceara, Piaui and the neighbouring states"; candles and "tree of life" confirmed (Copernicia prunifera) |
| Carnauba Wax Works | candles that kept their shape in the heat; carbon paper; pills | not on the pages | candles, polishes, sweets only |
| Monazite Sands | Travancore beaches; "Until the middle of the twentieth century" | Travancore not on the page; Welsbach looked for thorium in Brazil in the 1880s; Indian and Brazilian dominance before WWII; bastnasite in the 1960s | as the page |
| Gas Mantle Works | "around 1890", "several times brighter", competed with the bulb for decades | 1891 mixture 99 / 1, sold from 1892, important for street lighting until the early 1900s | as the page |
| Cedar Shipwrights | Palermo Stone: forty ships laden with cedar | Sneferu page (Wilkinson): 40 ships with (pine-)wood; boats of cedar in a separate clause | "forty ships bringing timber and new boats built of cedar" |
| Bitumen / Bitumen Works | Dead Sea named by the Greeks; Herodotus names Is as the source | Romans: Palus Asphaltites; Herodotus on hot bitumen in Babylon's walls (Bitumen page); Is = Hit and its wells supplied Babylon (Hit page, no author) | Romans; the two facts stated separately |

## Confirmed as drafted

Cedrus libani range and altitude; Khufu ship of Lebanon cedar (c. 2500 BC, found 1954); Mohenjo-daro bath
waterproofed with bitumen; Raleigh at the Pitch Lake 1595; cardamom third most expensive spice; garble from Arabic
gharbala via Medieval Latin; Pliny c. 490 BC; shell radical in Chinese money words; Scania Market and the Hanseatic
League; herring busses gutting and salting at sea; tamarind native to tropical Africa, tamr hindi, Spanish / Portuguese
introduction to Mexico, hard timber; lignum vitae densest traded wood, sinks, sheaves, mallets, lawn bowls, shaft
bearings, CITES Appendix II, syphilis cure reputation (Guaiacum), Ulrich von Hutten 1519; Harrison's self-lubricating
lignum vitae; Portsmouth Block Mills machines January 1803, Brunel and Maudslay, lignum vitae sheaves; Makassan trepang
(processing, Yolngu, Flinders 1803, 1906 / 1907); Vega Archipelago 2004; eider down taken after the ducklings leave;
sisal native to southern Mexico, named for the port of Sisal, Brazil first producer, twine and rope; carnauba leaves
dried and beaten, polishes, sweets glaze, candles, "tree of life"; monazite rare earths + thorium, placer sands,
radioactive, Welsbach's search in Brazil; gas mantle 1891, 99 / 1, sold 1892.

## Not checked by a fetched page (general knowledge, low risk; for the reviewer)

Byblos as Egypt's cedar port; Gilgamesh and Humbaba's Cedar Forest; 1 Kings 5 (Hiram and Solomon); Ezekiel 27:5;
Genesis 11:3; the Cardamom Hills of Kerala; cardamom in Arab coffee and Scandinavian baking; herring and fast days;
tamarind in curries and chutneys; the traditional shea butter process; the decorticating process; eiderdown cleaning.
