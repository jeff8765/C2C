# R6 fact check - batch AP "Peoples I" (8 civilizations, 9 leaders)

Checked 2026-11-13 by r6 fact-checker for AP. Inputs: `_work/texts_ap.py` (the 17 Civilopedia texts; the generated
`Horizons_AP_CIV4GameText.xml` holds the same strings, 315 keys), the city tables and leader table in `_work/gen_ap.py`,
`art_AP.tsv`, `core_patch_AP.tsv`, `notes_AP.md`. Nothing in the batch was edited.

**Result: 1 FALSE, 7 DISPUTED, 9 ANACHRONISTIC, 6 OVERSTATED, 42 OK-but-imprecise (most are one-word hedges or
style); plus 2 trait MISMATCH rows (and 3 trait notes) in section 10.** Coordinates: all 8 correct (section 9).

Fix first: P1 (Herodotus), K-C1 to K-C3 (Kongo city list: Luanda and the colonial towns), T1 and T2 (traits that
read as slights), then G2 (palapa), R1 (Kandalur Salai), H1 (Baal Shamem), N1 (kandakes), H3 (colonies), A1 (Strabo's Candace).

Every "correction" cell is ASCII, with no percent sign, angle brackets or ampersands. It replaces the quoted words
unless it says otherwise.

Sources: the links to Wikipedia, livius.org, LacusCurtius (Strabo), the Fitzwilliam, arXiv, academia.edu, dacb.org
and vietnamnet were opened or seen in search results during this check. Britannica and UNESCO links are to the
standard article on the subject, given from knowledge - open them before quoting them.

---

## 1. Vietnam - Trung Trac, Le Loi, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| V1 | Trung Trac pedia | "In the year 40 the Han governor To Dinh ... had him put to death, Vietnamese histories say" | OK-but-imprecise | The attribution is right: the execution comes from the Dai Viet su ky toan thu. But the Chinese sources point the other way. The Hou Hanshu says Su Ding "restrained her by law" and she rose in anger. The Shui Jing Zhu, quoting an older Jiaozhou record, has Thi Sach alive and fleeing with her. Suggested wording: "...had him put to death, Vietnamese histories say (a Chinese record has him fighting at her side)". Or keep the sentence as it is and add the doubt to notes_AP.md. | https://en.wikipedia.org/wiki/Tr%C6%B0ng_sisters |
| V2 | Trung Trac pedia | "Temples ... stand at Hat Mon and in Hanoi" | OK-but-imprecise | Hat Mon (Phuc Tho) has been part of Hanoi since 2008. Write: "Temples to the Two Trung Ladies stand at Hat Mon, at Me Linh and at Dong Nhan in Hanoi". | same |
| V3 | Le Loi pedia | "when the Ming dynasty of China occupied Dai Viet in 1407" | OK-but-imprecise | Under the Ho dynasty (1400-07) the country was called Dai Ngu. Acceptable as it stands. For precision: "occupied the country, then called Dai Ngu, in 1407". | https://www.britannica.com/biography/Le-Loi |
| V4 | Vietnam civ pedia | "after Le Loi drove out the Ming in 1427" | OK-but-imprecise | Chi Lang was fought in late 1427, and the Ming garrison left in early 1428. The leader text says enthronement 1428. Write "in 1427-28". | https://www.britannica.com/biography/Le-Loi |
| V5 | Vietnam civ pedia | "The Ly kings moved the capital to Thang Long in 1010 and called the country Dai Viet" | OK-but-imprecise | The name Dai Viet dates from 1054 (Ly Thanh Tong). Write: "...in 1010, and in 1054 named the country Dai Viet". | https://www.britannica.com/place/Vietnam/The-Ly-dynasty |
| V6 | flag brief | Dong Son drum star: "it is the oldest emblem of the Viet" | OVERSTATED | Dong Son drums are found across southern China and Southeast Asia, so the star is not specifically Viet. Its use as a Vietnamese emblem is modern. Write: "it is the best-known image of Vietnam's Bronze Age and a modern national symbol". Also, "every Dong Son drum has this star" is true only of Heger type I drums, and the number of rays varies (Ngoc Lu has 14). | https://www.britannica.com/topic/Dong-Son-culture |
| V7 | portrait brief (Trung Trac) | Dong Ho colours: "red-orange from red earth and gac" | OK-but-imprecise | No Dong Ho source names gac. The sources give red from red gravel or earth (soi son) and sappanwood, yellow from sophora flowers, black from burnt bamboo leaves, and green from indigo mixed with yellow or from verdigris. Drop "and gac". | https://vietnamnet.vn/en/discover-dong-ho-vietnam-s-400-year-old-folk-art-village-near-hanoi-2532463.html |
| V-C1 | cities | Bac Ninh, Ninh Binh, Ha Tinh, Quang Tri | ANACHRONISTIC | These are 19th-century Nguyen provincial names (Bac Ninh 1822, Ninh Binh 1831, Ha Tinh 1831, Quang Tri 1832). Ninh Binh is also the site of Hoa Lu, which is already on the list. Period names: Kinh Bac (for Bac Ninh), Hoan Chau (the Ha Tinh and southern Nghe An region), Ai Chau (Thanh Hoa region; you could keep Thanh Hoa and drop this one), Thuan Hoa (the Quang Tri and Hue region, Vietnamese from 1306), Dien Chau. None of these names is used by a live civilization (checked). | Taylor, A History of the Vietnamese (2013) |
| V-C2 | cities | Hoi An, Qui Nhon, Quang Ngai, Phu Yen, Dong Hoi, Phu Xuan, Gia Dinh, Bien Hoa, My Tho | ANACHRONISTIC (judgement) | The civilization's era is "1st c. - 15th c.". In that period Hoi An, Qui Nhon (Vijaya), Quang Ngai and Phu Yen were Cham, and Gia Dinh, Bien Hoa and My Tho were Khmer. They became Vietnamese in 1471, 1611 and the 1690s. As towns, Phu Xuan and Dong Hoi are 17th-century. Either widen the era stated in the notes to the 18th century, or replace four or five of these with the names in V-C1. "Qui Nhon" is an older spelling of Quy Nhon (style). | https://www.britannica.com/place/Champa |

Confirmed: in Trung Trac, the Me Linh Lac lord, Thi Sach of Chu Dien, Jiuzhen / Rinan / Hepu, the sixty-five towns,
Ma Yuan in 42, Lang Bac, the end in 43, beheading (Hou Hanshu) against drowning (tradition), and the spring festival.
In Le Loi, Lam Son 1418, Binh Dinh Vuong, Nghe An 1424, Tot Dong 1426, Liu Sheng at Chi Lang 1427, boats for the Ming,
the Binh Ngo dai cao, Le Thai To 1428, Dong Kinh, death 1433 and the Hoan Kiem legend. In the civilization text, Dong
Son, Co Loa / Au Lac, 111 BC, Bach Dang 938, the three Mongol invasions, the examinations, the Hong Duc code and chu nom.
Both portrait briefs: Dong Ho and Hang Trong are real traditions, and no life portraits exist. Could not check: the
exact pose of the Dong Ho "Two Trung Ladies" print.

## 2. Majapahit - Gajah Mada, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| G1 | Gajah Mada pedia | "At his appointment, the chronicle says, he swore the Palapa oath" | OK-but-imprecise | Fine, but the Pararaton was written in the 15th-16th century, long after the event. The year is 1334 or 1336. Optional: "the Pararaton, written more than a century later, says". | https://en.wikipedia.org/wiki/Palapa_oath |
| G2 | Gajah Mada pedia | "he would not taste palapa, a spice, until ..." | DISPUTED | The meaning of palapa is unknown. It has been read as a spice or nutmeg, as coconut, as "any fruit", and figuratively as rest or pleasure. Write: "he would not enjoy palapa - a word read as spice, fruit or simply rest - until the islands of the archipelago were brought under Majapahit". | https://en.wikipedia.org/wiki/Palapa_oath |
| G3 | Gajah Mada pedia | Bubat 1357: the king "was killed with his court after Gajah Mada demanded that the princess be handed over as tribute" | OK-but-imprecise | The Pararaton and the later Kidung Sunda tell this story. The Nagarakretagama is silent. The detail of Gajah Mada's demand is from the Kidung Sunda. Begin the clause: "...the disaster at Bubat in 1357, where, as the Pararaton and the later Kidung Sunda tell it, the king of Sunda..." | https://www.britannica.com/biography/Gajah-Mada |
| G4 | Majapahit civ pedia | Nagarakretagama "lists nearly a hundred places ... that owed the king tribute" | OK-but-imprecise | The list is a court poet's claim of tributaries, not an administrative record. Historians read many entries as trade partners. Write: "...lists nearly a hundred places ... that the poet counts as the king's tributaries". | Ricklefs, A History of Modern Indonesia; https://www.britannica.com/place/Majapahit-empire |
| G5 | flag brief | white "(the red-and-white royal banner)" | OK-but-imprecise | The red-and-white Majapahit banner (gula kelapa) is an Indonesian tradition built on scattered textual mentions. Describe it as "by Indonesian tradition", not as fact. The Surya Majapahit emblem itself is authentic: it is found on Trowulan-period steles and tomb ceilings. | https://en.wikipedia.org/wiki/Surya_Majapahit |
| M-C1 | cities | Hujung Galuh + Surabaya | OK-but-imprecise | Hujung Galuh is the 10th-11th century port of Airlangga, which is pre-Majapahit. It is often located at or near Surabaya, so the pair may name one place twice. Suggest replacing Hujung Galuh with Bubat (Majapahit's riverside field and port) or Gelgel (see M-C2). | https://en.wikipedia.org/wiki/Hujung_Galuh |
| M-C2 | cities | Bedulu | OK-but-imprecise | Bedulu (Pejeng) was the capital of the Balinese kingdom that Majapahit conquered in 1343. The seats Majapahit installed were Samprangan and then Gelgel. Keep Bedulu, or use Gelgel or Samprangan. | https://en.wikipedia.org/wiki/Gelgel,_Bali |
| M-C3 | cities | Blambangan | OK-but-imprecise | As a kingdom, Blambangan is attested in the 15th and 16th centuries, at the end of Majapahit and after it. I could not confirm a 14th-century mention. Keep it as the eastern Javanese successor, or replace it with Keta or Sadeng, the eastern regions whose revolt of 1331 Gajah Mada put down. | https://en.wikipedia.org/wiki/Blambangan_Kingdom |

Confirmed: royal guard, Ra Kuti 1319, patih of Kahuripan and Daha, Tribhuwana, Bali 1343, Hayam Wuruk, death in 1364,
and the university. In the civilization text: Raden Wijaya and the Yuan expedition, 1293, Trowulan, Hayam Wuruk
1350-89, Prapanca 1365, Mpu Tantular / Sutasoma / Bhinneka tunggal ika, the Paregreg war after 1404, and Demak about
1527 (the traditional date of 1478 also exists; "by about 1527" is safe). All other cities are attested Bhre
appanages or Nagarakretagama tributaries. Majapahit's control of the tributaries (Pasai, Tumasik, Makassar and others)
was nominal; that is acceptable for a civilization list. Portrait brief: the terracotta "Gajah Mada" head
(popularised by Muhammad Yamin) has no authority, and the Penataran / Jago relief style is right.

## 3. Chola - Rajaraja I, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| R1 | Rajaraja pedia | "the destruction of the ships at Kandalur Salai" | DISPUTED | The Tamil phrase is "Kandalur salai kalam arutta". Nilakanta Sastri read kalam as ships, and marked his own reading with a query. Other readings: the Brahmin feeding (Gopinatha Rao), and a Brahmin military training school or ghatika (M. G. S. Narayanan, Veluthat). Write: "the attack on Kandalur Salai on the Kerala coast (the old phrase is read either as the destruction of a fleet or of a famous school there)". | https://en.wikipedia.org/wiki/Battle_of_Kandalur_Salai |
| R2 | Rajaraja pedia | "His fleet took the Maldives." | OK-but-imprecise | The inscriptions claim "the old islands of the sea, numbering twelve thousand", usually identified as the Maldives (and the Lakshadweep). Write: "His inscriptions claim the twelve thousand islands of the sea, usually taken to be the Maldives." | Nilakanta Sastri, The Colas (1955) |
| R3 | portrait brief | "the bronze pair of Rajaraja and his queen" | OK-but-imprecise | The temple's own bronze of Rajaraja and Lokamahadevi disappeared in the 20th century. The bronze returned to Thanjavur in 2018 from the Calico Museum is claimed as that bronze, but the identification is contested. Write "the bronze identified as Rajaraja and his queen". The fresco is right, as the brief already says ("usually identified"). | https://en.wikipedia.org/wiki/Rajaraja_I |
| C1 | Chola civ pedia | "Rajendra marched to the Ganges" | OK-but-imprecise | His army marched there under a general. Rajendra waited on the Godavari (Tiruvalangadu plates). Write: "Rajendra's army marched to the Ganges". | Nilakanta Sastri, The Colas; https://www.britannica.com/biography/Rajendra-Chola-I |

Confirmed: Arulmozhi Varman, 985-1014, the Pandya and Chera wars, Gangavadi and Nolambavadi, Sri Lanka with the sack of
Anuradhapura and Polonnaruwa as the seat, Kundavai married to Vimaladitya of Vengi, the land survey, the Chudamani
vihara endowment, Rajarajeswaram finished in 1010, a vimana of about 66 m, the endowment inscriptions, UNESCO 1987. In
the civilization text: the three crowned kings, Ashoka's edicts II and XIII, Uraiyur and Puhar, the Karikala /
Kallanai tradition, Vijayalaya c. 850, Gangaikonda Cholapuram, Srivijaya 1025, Song embassies, Uttaramerur kudavolai
(919-921), Darasuram, Nataraja lost-wax bronzes, and the end in 1279. All 32 cities are real Chola or Chola-conquered
places (Talakad, Kolar, Polonnaruwa, Mantai, Vizhinjam, Kanyakumari all carry Chola-period inscriptions); Kandalur's
site is itself debated. Flag: the seated tiger on the Chola copper-plate seals is authentic. Could not check: the
claim that the Leiden-plate tiger's tail curls over its back.

## 4. Nubia / Kush - Amanirenas, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| A1 | Amanirenas pedia | the text gives Strabo's story as hers without saying the link is a modern identification | OVERSTATED | Strabo names only "Candace". Most historians (Torok and others) identify her with Amanirenas from the Meroitic texts and dates, but a minority has proposed Amanishakheto. Change "Strabo, who tells the story, calls the queen only Candace" to: "Strabo, who tells the story, calls the queen only Candace; most historians identify her with Amanirenas. He describes her as..." | https://en.wikipedia.org/wiki/Amanirenas ; Strabo 17.1.54 (https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/17A3*.html) |
| A2 | Amanirenas pedia | "reigning from Meroe" | OK-but-imprecise | Meroe was the capital in this period, but Strabo calls Napata "the royal residence of Candace" (17.1.54). Write: "reigning from Meroe and Napata". | Strabo 17.1.54 |
| A3 | Amanirenas pedia | "and the frontier was drawn back to Maharraqa. Strabo, who tells the story, ..." | OK-but-imprecise | Strabo does not give the frontier. The frontier at Hiera Sykaminos (Maharraqa) comes from later Roman evidence. Reorder: "...remitted the tribute; afterwards the Roman frontier lay at Hiera Sykaminos (Maharraqa)." | Strabo 17.1.54; Torok, The Kingdom of Kush (1997) |
| A4 | Amanirenas pedia | Petronius "took Qasr Ibrim and sacked Napata" | OK-but-imprecise | Strabo has him first defeat the Kushites at Pselchis (Dakka) and take it, then storm Premnis (Qasr Ibrim), then raze Napata. Correct as it stands. "took Pselchis and Qasr Ibrim and sacked Napata" is more complete. | Strabo 17.1.54 |
| A5 | portrait brief | "Since Strabo says she was blind in one eye" | OK-but-imprecise | Same as A1: "Since Strabo's Candace, usually identified with her, was blind in one eye". The rest of the brief is sound: no image is securely hers, the Amanitore relief at the Naqa Lion Temple is a good model, and the double uraeus is authentic. | as A1 |
| N1 | Nubia civ pedia | "Ruling queens, the kandakes, led the state and its armies." | OVERSTATED | Kandake (kdke) was the title of the king's mother or royal women. Only some kandakes ruled in their own right (Amanirenas, Amanishakheto, Amanitore, Nawidemak and others). Write: "Several queens, the kandakes, ruled in their own right and led its armies." | https://www.britannica.com/topic/Candace-Kushite-queen |
| N2 | Nubia civ pedia | "F. Ll. Griffith deciphered the signs in 1911" | OK-but-imprecise | Griffith made the breakthrough in 1909 and published it in 1909-1911. Write "between 1909 and 1911", or simply "in 1909". | https://en.wikipedia.org/wiki/Meroitic_script |
| N3 | Nubia civ pedia | "Kush faded in the fourth century AD, and the Christian kingdoms of Nobadia, Makuria and Alodia took its place." | OK-but-imprecise | These kingdoms became Christian only in the 6th century. Write: "...and the kingdoms of Nobadia, Makuria and Alodia, Christian from the sixth century, took its place." | https://www.britannica.com/place/Nubia |
| N4 | Nubia civ pedia | "about 728 BC its king Piye conquered Egypt, and his successors ruled it as the Twenty-fifth Dynasty" | OK-but-imprecise | Piye himself counts as a king of the 25th Dynasty. Write: "and he and his successors are counted as Egypt's Twenty-fifth Dynasty, until..." | https://www.britannica.com/biography/Piye |
| N-C1 | cities | Dongola | OK-but-imprecise | Modern Dongola is a different town about 80 km downstream of the Makurian capital. Write "Old Dongola". | https://en.wikipedia.org/wiki/Old_Dongola |
| N-C2 | cities | Sesebi, Kumma | ANACHRONISTIC | Both are Egyptian foundations: Sesebi is a New Kingdom temple town of Akhenaten, and Kumma is a Middle Kingdom fortress, twin of Semna, which you dropped for Egypt. Neither was a Kushite town. Replace them with Kushite or Meroitic sites, for example Abu Erteila, Gebel Moya or Amara East (Meroitic), or Tabo / Argo, already in. | https://en.wikipedia.org/wiki/Sesebi ; https://en.wikipedia.org/wiki/Semna_(Nubia) |
| N-C3 | cities | Buhen, Tombos, Kurgus | OK-but-imprecise | These were Egyptian colonial sites. Defensible only through their Kerma (Buhen) or Napatan (Tombos) phases. Kurgus is mainly known for Egyptian boundary inscriptions. Keep Buhen and Tombos, and replace Kurgus if a better Kushite name is available. | https://en.wikipedia.org/wiki/Tombos_(Nubia) |
| N-C4 | cities | Kalabsha | ANACHRONISTIC | Talmis lay north of the post-Samos frontier, in Roman Egypt's Dodekaschoinos; its temple was built under Augustus. It became Blemmye and Nobadian later. Replace it, or accept it as a later Nubian place, as with Qustul and Ballana. Dakka (Pselchis) is fine: it has a temple of the Meroitic king Arqamani, and Strabo calls it "an Ethiopian city". | https://en.wikipedia.org/wiki/Temple_of_Kalabsha |

Confirmed: qore and kandake, Hamadab stela with Akinidad, the partial understanding of Meroitic, c. 25 BC while
Gallus was away, Syene / Elephantine / Philae, the statues thrown down, Petronius, the relief of the garrison, the
envoys to Samos, 21/20 BC, tribute remitted, "a masculine sort of woman, and blind in one eye", and the Meroe head
found by Garstang in 1910 under temple steps. In the civilization text: Kerma, the New Kingdom conquest, Napata /
Jebel Barkal, Piye c. 728, Taharqa and Tanutamun, Meroe upstream of the Atbara, iron slag, 200+ pyramids, and
Apedemak. Remaining cities are real Kushite or Meroitic sites; El-Kurru and Nuri are cemeteries (fine as names).
Flag: the ram of Amun with sun disc is authentic Kushite iconography.

## 5. Swahili Coast - al-Hasan ibn Sulaiman, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| S1 | al-Hasan pedia | "On the cliff above the harbour he began Husuni Kubwa" | DISPUTED (mildly) | The attribution rests on a carved inscription naming "al-Malik al-Mansur al-Hasan ibn Sulaiman" and on Chittick's dating of the building to the early 14th century. The Kilwa king lists contain more than one al-Hasan ibn Sulaiman: the Fitzwilliam catalogues coins of a ruler of that name of 1479-90, marked "under review". The consensus still favours the 1310-33 sultan. Optional hedge: "he began Husuni Kubwa (an inscription there names him)". | https://en.wikipedia.org/wiki/Husuni_Kubwa_Palace ; https://data.fitzmuseum.cam.ac.uk/id/object/272782 |
| S2 | al-Hasan pedia | "struck coins in his own name, copper and, uniquely for Kilwa, gold" | OK-but-imprecise | Three gold coins are known. Write: "...and gold - the only Kilwa ruler known to have struck it". The same doubt about the name applies here as in S1. | https://en.wikipedia.org/wiki/Al-Hasan_ibn_Sulaiman |
| S3 | al-Hasan pedia | "the sultan raided the unbelievers of the mainland and gave a share of the spoil to scholars and pilgrims" | OK-but-imprecise | Ibn Battuta (tr. Gibb) says he raided the Zanj and set aside the fifth that the Qur'an prescribes, keeping the Prophet's kin's share for the sharifs who came to him from Iraq and the Hijaz. The narrator also should not adopt the word "unbelievers". Write: "He wrote that the sultan raided the non-Muslim peoples of the mainland and set aside the Qur'anic fifth of the spoil for the Prophet's kin and other holy men who came to him from Iraq and Arabia". | Ibn Battuta, Rihla, tr. Gibb, vol. 2 (Kilwa); https://en.wikipedia.org/wiki/Al-Hasan_ibn_Sulaiman |
| S4 | Swahili civ pedia | none; one note on the civilization's history | - | All civilization-text claims check out: the 8th-century monsoon trade, Muslim towns by the 12th century, the Kilwa Chronicle's Ali ibn al-Hasan of Shiraz, the Malindi giraffe of 1415, da Gama's pilot in 1498, Almeida in 1505, Fort Jesus in 1698, and Swahili in Arabic script for 300+ years (Hamziya 1652, Utendi wa Tambuka 1728). | https://www.britannica.com/place/Kilwa |
| S-C1 | cities | Bagamoyo | ANACHRONISTIC | Bagamoyo is a late 18th-19th century caravan town. Its medieval predecessor, Kaole, is already on the list. Replace it with Mogadishu (if not used by a live civilization), Tongoni, Ozi or Mafia's Kisimani (already in). | https://en.wikipedia.org/wiki/Kaole |
| S-C2 | cities | Tanga | OK-but-imprecise | The medieval stone town near Tanga is Tongoni (14th-15th century ruins). Use "Tongoni" (not used by any live civilization, checked). | https://en.wikipedia.org/wiki/Tongoni_Ruins |

Confirmed: reign c. 1310-33, grandson of al-Hasan ibn Talut, study at Aden, the hajj with Daud reigning about two years
and then stepping down, Sofala gold, Husuni Kubwa's 100+ rooms, octagonal pool and unfinished state, the probable
Great Mosque extension, Ibn Battuta c. 1331 ("one of the most beautiful and well-constructed towns"), the robe given to
a beggar, and Abu al-Mawahib. Remaining cities are real Swahili towns of the 12th-17th centuries. Kilwa as capital is
right for this leader. Briefs: al-Wasiti's 1237 Maqamat (BnF Arabe 5847) is real and includes an Indian Ocean ship;
the siwa of Pate (ivory) and of Lamu (brass) are authentic regalia.

## 6. Kongo - Mvemba a Nzinga, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| K1 | Mvemba pedia | "ruled the kingdom of Kongo from 1509" | DISPUTED | Older references (Britannica, the Dictionary of African Christian Biography) give 1506. Thornton dates the father's death and the succession war to 1509. Write: "ruled ... from 1506 or 1509 (the date of his father's death is uncertain) until..." | https://www.britannica.com/biography/Afonso-I-king-of-Kongo ; https://dacb.org/stories/congo/afonso2/ |
| K2 | Mvemba pedia; Kongo civ pedia | "after the Portuguese arrived in 1483"; "Diogo Cao reached the mouth of the Congo in 1483" | DISPUTED | Most references (the padrao record, Britannica) give 1482 for the Congo mouth. Thornton prefers 1483. Write "in 1482 or 1483" in both places. | https://en.wikipedia.org/wiki/Diogo_C%C3%A3o |
| K3 | Mvemba pedia | "Kongo tradition tells of a vision of Saint James and a white cross in the sky" | OK-but-imprecise | The story comes from Afonso's own letters (1512 onward) and became the basis of Kongo's arms and of the feast of Saint James. Write: "Afonso himself wrote that Saint James and a white cross appeared in the sky". | Thornton, A History of West Central Africa to 1850 (2020) |
| K4 | Kongo civ pedia | "ruled provinces such as Soyo, Mbamba, Nsundi, Mpemba, Mpangu and Mbata through governors he appointed" | OK-but-imprecise | Mbata kept its own ruling lineage (Nsaku Lau), and Soyo's counts became nearly hereditary. Write: "...ruled provinces ... mostly through governors he appointed". | Thornton 2020 |
| K5 | flag brief | the cross "echoes the older Kongo crossroads sign of the meeting of the living and the dead" | DISPUTED | The pre-Christian antiquity of the "Kongo cosmogram" (dikenga) is argued by R. F. Thompson and Fu-Kiau and doubted by others. Thornton notes that he coined the word for improvised ground marks. Write "is often linked with the Kongo crossroads sign", or drop the clause. The brass crucifix (nkangi kiditu) and Afonso's arms are authentic. | https://en.wikipedia.org/wiki/Kongo_cosmogram |
| K-C1 | cities | Luanda | ANACHRONISTIC | Kongo's possession was the island of Luanda, its nzimbu shell fishery. The city of Luanda was founded in 1576 by the Portuguese as the capital of their colony of Angola, Kongo's enemy at Mbwila. Write "Luanda Island" (or "Ilha de Luanda"), or drop it. | https://www.britannica.com/place/Luanda |
| K-C2 | cities | Matadi, Mbanza-Ngungu, Kisantu, Inkisi, Kimpese, Luozi, Uige, Noqui, Nzeto, Damba, Maquela do Zombo, Songo, Tomboco (13 of 32) | ANACHRONISTIC | These are colonial-era towns. Matadi was founded in 1879; Mbanza-Ngungu began as Thysville in the 1890s; Kisantu is an 1893 mission; Uige was Carmona; Nzeto was Ambrizete. That is 40 percent of the list, and notes_AP.md admits it. Replace as many as possible with places named in 16th-18th century Kongo documents, for example Ngongo Mbata (the 1640s Jesuit town), Nsonso, Kiowa, Wembo, Lemba (all Kongo marquisates or districts in Thornton), Mbanza Zombo, and Mbanza Nsuku. Check each against Thornton 2020 or Hilton, The Kingdom of Kongo (1985). Keep Ambriz: Mbrize was an 18th-century Kongo coast port. | https://www.britannica.com/place/Matadi ; notes_AP.md section 4 |
| K-C3 | cities | Mbwila | OK-but-imprecise | Mbwila was a Ndembu (Dembos) lordship whose allegiance Kongo and Portuguese Angola disputed; that dispute caused the 1665 battle. Defensible as a vassal. | https://www.britannica.com/event/Battle-of-Mbwila |

Confirmed: baptism in 1491, death 1542/43, son of Nzinga a Nkuwu, Nsundi, Mpanzu a Kitima, churches, schools and
students in Lisbon, Henrique named bishop in 1518, the 1526 letters and the commission, and the requests for doctors,
teachers and a ship. In the civilization text: Lukeni lua Nimi, mwene Kongo, nzimbu, raffia "like velvet", baptism
in 1491, Mbwila 1665 and Antonio I, Kimpa Vita, Pedro IV in 1709, and UNESCO 2017. Portrait brief: mpu cap, mintadi
and brass crucifixes are authentic Kongo forms (mintadi are mostly later, 17th-19th century, which is fine as a
style).

## 7. Phoenicia - Hiram I, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| H1 | Hiram pedia | "dedicated a golden column in the temple of Baal Shamem" | OVERSTATED | Josephus (from Dius and Menander) says "the temple of Zeus" or "Olympian Zeus". The identification with Baal Shamem is a modern inference; some identify the god as Melqart. Write: "in the temple of the god the Greek source calls Olympian Zeus, probably Baal Shamem". | Josephus, Against Apion 1.113, 1.118 (https://penelope.uchicago.edu/josephus/apion-1.html) |
| H2 | Hiram pedia | "rebuild those of Melqart and Astarte" | OK-but-imprecise | Josephus writes Herakles. The Melqart identification is standard; keep it. Optional: "Melqart (Herakles to the Greeks)". | same |
| H3 | Hiram pedia | "Under him Tyre ... began the voyages that would found its colonies across the Mediterranean." | OVERSTATED | The only evidence is the biblical "ships of Tarshish" (1 Kings 10:22). The western colonies appear archaeologically from the 9th-8th century. Write: "Under him Tyre became the leading city of the Phoenician coast; the Bible's 'ships of Tarshish' hint at the long voyages that would later found its colonies across the Mediterranean." | Aubet, The Phoenicians and the West (2001) |
| H4 | Hiram pedia | "The Bible remembers him as the friend of David and Solomon" | OK-but-imprecise | Correct as attribution (2 Samuel 5:11; 1 Kings 5:1). Scholars note that one Hiram serving both David's early reign and Solomon's temple strains Menander's 34-year reign, and no inscription of Hiram's own survives. Add to the notes; the text can stay. | https://www.britannica.com/biography/Hiram |
| P1 | Phoenicia civ pedia | "Herodotus reports that Phoenician sailors ... sailed round Africa, a story he himself doubted." | FALSE | Herodotus accepted the voyage ("thus was Libya first discovered"). He doubted only the sailors' report that the sun was on their right as they sailed west, the detail modern readers take as the best sign that the voyage really happened. Write: "...sailed round Africa; he doubted only their report that the sun had been on their right, which is the best evidence that they did." | Herodotus 4.42 (https://www.livius.org/sources/content/herodotus/herodotus-on-the-first-circumnavigation-of-africa) |
| P2 | Phoenicia civ pedia | "The Greeks named the people after the purple dye" | OK-but-imprecise | This is the usual derivation (phoinix, purple-red) but it is debated. Write "probably named the people". | https://www.britannica.com/place/Phoenicia |
| P3 | Phoenicia civ pedia | "Tyre withstood a siege of thirteen years by Nebuchadnezzar II" | OK-but-imprecise | Tyre was not stormed, but it submitted on terms (its king Ithobaal III was replaced). Write: "Tyre withstood a thirteen-year siege by Nebuchadnezzar II before coming to terms". | Josephus, Against Apion 1.156; https://www.britannica.com/place/Tyre |
| P4 | flag brief | the murex is "the source of the purple that named the Phoenicians" | OK-but-imprecise | Same as P2: "probably named". The murex as a type on Tyre's shekels (dolphin over murex) is authentic. | as P2 |
| P5 | portrait brief | "the sarcophagus of Ahiram of Byblos (about 1000 BC)" | OK-but-imprecise | The inscription is c. 1000 BC. The carving itself may be 13th-century, re-used. Write "(its inscription about 1000 BC)". The sphinx throne, lotus, cup and footstool all match the relief. | https://en.wikipedia.org/wiki/Ahiram_sarcophagus |
| P-C1 | cities | Mogador | ANACHRONISTIC (style) | Mogador is a Portuguese-era name, and the island's ancient name is unknown. Keep it as a style choice, or replace it with another Phoenician western site that is not on Carthage's list. | https://en.wikipedia.org/wiki/Mogador |
| P-C2 | cities | Umm el-Amed | OK-but-imprecise | A modern Arabic name for a town mostly of the late Persian and Hellenistic periods (4th-2nd century BC), at the edge of the era. Acceptable. | https://en.wikipedia.org/wiki/Umm_al-Amad |
| P-C3 | cities | Byblos, Berytus, Sarepta, Panormus, Batroun, Shiqmona | OK-but-imprecise (style) | These are Greek, Latin or modern forms where Phoenician names are attested: Gubla, Biruta, Sarepta / Zarephath, Ziz, Batruna (Shiqmona's ancient name is unknown). A style choice, not an error. | https://www.britannica.com/place/Byblos |

Confirmed: son of Abibaal, 34 years of reign, 53 years of life, joining the islet, the eurychoron, the cedar roofs,
the cedar and cypress for wheat and oil, Ezion-geber to Ophir, and Cabul (1 Kings 9:13). In the civilization text:
the city-states, cedar and ivory, Kition, Utica, Gadir, Motya, Carthage 814 BC by tradition, the 22-letter alphabet
on the Ahiram inscription, tribute to Assyria, Babylon and Persia, and Alexander's causeway in 332 BC. The remaining
cities are attested Phoenician sites (Ushu, Mahalliba and Achziv in Assyrian records; Dor and Joppa as Sidonian in the
Persian period; the Cypriot and western foundations). Shuksu (Tell Sukas) is a Late Bronze Age Ugaritic town with
only a short Iron Age Phoenician phase; acceptable.

## 8. Armenia - Tigranes the Great, civilization text, cities

| # | item | claim as written | verdict | correction | source |
|---|---|---|---|---|---|
| T-1 | Tigranes pedia | "in 83 BC he took over the remnants of the Seleucid kingdom in Syria and Cilicia" | DISPUTED | 83 BC is the traditional date (Appian). O. Hoover (Historia 56, 2007), working from coin dies, dates the takeover of Antioch to 74/73 BC, and some scholars accept this. Write "in 83 BC (or, on recent numismatic arguments, about 74 BC)", or "in the 80s or 70s BC". | https://www.livius.org/articles/dynasty/seleucids/seleucid-kings ; https://www.academia.edu/15347294 |
| T-2 | Tigranes pedia | "In the south of Armenia he built a new capital, Tigranakert" | OK-but-imprecise | The text does not name a site, which is correct because the site is disputed (Arzan is the best candidate per Marciak 2016; Silvan / Martyropolis and others have been proposed). No change needed. The coordinate's choice of Arzan is defensible, and the notes say so. | Marciak, "The site of Tigranokerta: status quaestionis" (2016), as cited in notes_AP.md |
| T-3 | Tigranes pedia; portrait brief; flag brief | "His coins show him in a tall tiara set with a star between two eagles"; flag: "the emblem of the Artaxiad kings" | OVERSTATED (flag) | The device belongs to Tigranes II's tiara; calling it the emblem of the whole dynasty overstates it. Flag brief: write "the device on the tiara of Tigranes the Great". On one rarer coin group the star has a curved tail, which Gurzadyan and Vardanyan (2004) read, with a question mark, as Halley's comet of 87 BC. The painter should keep the ordinary eight-rayed star. I could not confirm "eagles turned back to back" from catalogue descriptions, which say only "star between two eagles". Tell the painter to copy a museum specimen (Fitzwilliam CM.1294-1963 or similar), not the wording. | https://data.fitzmuseum.cam.ac.uk/id/object/236624 ; https://arxiv.org/abs/physics/0405073 |
| AR1 | Armenia civ pedia | "in 189 BC Artaxias founded an independent kingdom with its capital at Artashat" | OK-but-imprecise | Artaxias declared independence about 189 BC. He founded Artashat about 176 BC. Write: "...founded an independent kingdom and later built its capital, Artashat". | Strabo 11.14.6; https://www.britannica.com/place/Artaxata |
| AR-C1 | cities | Erebuni | ANACHRONISTIC | Erebuni is the Urartian fortress name (782 BC), from before the Armenian kingdom. Armenian sources call the city Erevan (Yerevan); no live civilization uses the name (checked). Write "Erevan". | https://www.britannica.com/place/Yerevan |
| AR-C2 | cities | Manzikert, Akhlat, Nakhichevan | OK-but-imprecise (style) | These are Byzantine, Arabic and Russian forms, against the stated policy of Armenian forms (Artashat, Yerznka, Kharberd, Karin). Armenian forms: Manazkert, Khlat, Nakhchavan. A style choice. | https://www.britannica.com/place/Malazgirt |

Confirmed: born about 140 BC, Artaxiad, hostage in Parthia, seventy valleys (Strabo 11.14.15), c. 95 BC, Cleopatra of
Pontus, Sophene / Gordyene / Adiabene, King of Kings, four kings running beside his horse (Plutarch, Lucullus 21),
settlers from Cappadocia and Cilicia, Lucullus in 69 BC, the diadem laid before Pompey and returned in 66 BC (Plutarch,
Pompey 33), death about 55 BC. In the civilization text: Orontid satraps, Tiridates III and Gregory in the early 4th
century, Mashtots c. 405, Avarayr 451, Bagratid Ani and its epithet, Cilicia to 1375, and khachkars. The remaining
cities are all real Armenian royal, princely or shrine centres of the period. Portrait brief: Antioch tetradrachms,
five-point tiara, earflaps, diadem, facing right - all correct.

## 9. Capital coordinates (core_patch_AP.tsv)

All 8 are the right place with the right signs (N/S, E): Thang Long 21.033 105.850 (the Imperial Citadel is about
1 km west, fine); Trowulan -7.558 112.383; Thanjavur 10.787 79.138 (temple at 10.783 79.132); Meroe 16.938 33.749 (the
northern pyramid field; the royal city is about 2 km south-west, fine); Kilwa Kisiwani -8.958 39.513; Mbanza Kongo
-6.267 14.243; Tyre 33.271 35.196; Arzan 37.974 41.385 (topostext gives 37.978 41.385; within 0.5 km). Arzan is a
candidate site (T-2).

## 10. Traits and favourite civics

| # | leader | assigned | verdict | correction / note |
|---|---|---|---|---|
| T1 | Mvemba a Nzinga | negative trait FOREIGN, "for his adoption of Portuguese ways and dependence on Portuguese clergy" | MISMATCH | Reads as "collaborator", which modern scholarship rejects. Thornton and Heywood show Afonso building a Kongo Christianity under his own control, and protesting Portuguese slaving. Use IDEALISTIC instead: his attempt to build a model Christian kingdom with schools, letters to Rome and limits on the slave trade. That combination (Spiritual, Philosophical, Idealistic) must be checked against the no-repeat rule. |
| T2 | al-Hasan ibn Sulaiman | negative trait FANATICAL, "for the raids on the unbelievers" | MISMATCH | For a Muslim ruler whom his own age called "Father of Gifts", Fanatical risks a stereotype. Raiding for booty was ordinary statecraft and is not what he is remembered for. Use EXCESSIVE instead: lavish gifts, and a palace too big to finish. Hiram also has Excessive; only full combinations must differ. |
| T3 | Gajah Mada | negative trait CRUEL (Bubat) | note | Defensible from the sources (G3). He is a national hero in Indonesia and a villain in Sundanese memory, so it is sensitive. MEGALOMANIAC (the oath to abstain until the whole archipelago submitted) is equally well founded and less charged. Author's call. |
| T4 | Le Loi | negative trait ISOLATIONIST | note | Weak fit. He reopened tributary relations with the Ming at once (envoys from 1428, recognised in 1431), and the Binh Ngo dai cao asserts independence, not isolation. TEMPERAMENTAL, which the notes considered (the deaths of Tran Nguyen Han 1429 and Pham Van Xao 1431), is better founded. |
| T5 | Amanirenas, Rajaraja | TEMPERAMENTAL ("a quick-to-strike reputation"); MEGALOMANIAC (the temple named after himself, self-praise inscriptions) | note | Acceptable, but the stated reasons are thin. No source gives Amanirenas such a "reputation". Naming a temple after the king (Rajarajeswaram, "lord of Rajaraja") and the meykirti praise-preamble were Chola conventions, not personal vanity. Change the reasons in notes_AP.md; the traits can stay. |

All favourite civics and religions are defensible: Matriarchy, Meritocracy (the 1429 examinations), Vassalage (the
mandala), Bureaucracy (the land survey), Divine Right, Coinage, Religious, Trade, Monarchy; and Shamanism,
Confucianism, Hinduism, Kemetism, Islam, Christianity, Canaanism, Zoroastrianism. The other positive traits fit
their leaders.

## 11. Tone

No people is called primitive, and no invented quotations were found: the quoted phrases are Strabo's, Ibn Battuta's
and the Bible's. Conquest is reported, not praised. Two points:
- S3: the narrator should not adopt "unbelievers" (use "non-Muslim peoples", or quote it as Ibn Battuta's word).
- Vietnam civ text: "pushing slowly south along the coast" hides that the south was taken from Champa and the Khmer.
  Optional: "pushing slowly south along the coast into the lands of Champa and Cambodia".

Local names are used correctly throughout (qore, kandake, patih, mahapatih, mwene Kongo, nzimbu, mpu, siwa,
Rajarajeswaram, Binh Dinh Vuong).

## 12. One line per text

- Trung Trac: all confirmed against the Hou Hanshu and the Toan thu; fix V1 hedge and V2. Could not see the Hou Hanshu
  original myself (relied on cited translations).
- Le Loi: all confirmed; V3 optional.
- Gajah Mada: confirmed except G2 (palapa) and the G1/G3 attributions.
- Rajaraja I: confirmed except R1 (Kandalur reading) and R2 (Maldives claim).
- Amanirenas: narrative confirmed line by line against Strabo 17.1.54; A1-A4 are hedges and additions.
- al-Hasan ibn Sulaiman: confirmed; S1-S3. Could not read Chittick's 1974 report on the inscription directly.
- Mvemba a Nzinga: confirmed; K1, K2 (dates), K3 (source). Could not check Thornton 2020 directly.
- Hiram I: confirmed against Josephus and Kings; H1 and H3 overstated.
- Tigranes: confirmed against Strabo and Plutarch; T-1 disputed date.
- Vietnam civ: confirmed; V4, V5 dating precision.
- Majapahit civ: confirmed; G4.
- Chola civ: confirmed; C1.
- Nubia civ: confirmed; N1 overstated, N2-N4 precision.
- Swahili civ: fully confirmed.
- Kongo civ: confirmed; K2, K4.
- Phoenicia civ: P1 FALSE; P2, P3 precision.
- Armenia civ: confirmed; AR1 precision.
