### Coast plots (sea in the land-capable zone, lakes excluded) by land neighbours, mean per map, size 6

| land neighbours | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | all |
|---|---|---|---|---|---|---|---|---|---|
| plots | 176 | 131 | 157 | 81 | 26 | 6 | 2 | 0 | 579 |

### Land masses, straits between continents (>= 100 plots) and islands near them, per map

| seed | land areas | continents | continent sizes | straits gap 1 | gap 2 | gap 3 | gap 4/5/6 | islands gap 1 | gap 2 | gap 3 | islands farther |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 1 | 2873 | 0 | 0 | 0 | 0/0/0 | 3 | 0 | 0 | 1 |
| 2 | 6 | 3 | 1527,968,417 | 0 | 1 | 0 | 0/0/1 | 1 | 1 | 0 | 1 |
| 3 | 5 | 3 | 1437,862,615 | 1 | 0 | 0 | 1/0/0 | 0 | 0 | 1 | 1 |
| 4 | 4 | 2 | 2491,367 | 0 | 0 | 0 | 0/1/0 | 1 | 0 | 0 | 1 |
| 5 | 6 | 2 | 1476,1441 | 0 | 0 | 0 | 0/0/0 | 1 | 0 | 1 | 2 |
| 6 | 8 | 1 | 2875 | 0 | 0 | 0 | 0/0/0 | 2 | 1 | 3 | 1 |
| 7 | 7 | 2 | 2688,177 | 0 | 0 | 0 | 0/0/0 | 1 | 1 | 1 | 2 |
| 8 | 4 | 2 | 2747,182 | 0 | 0 | 0 | 0/0/1 | 1 | 0 | 0 | 1 |

### Draft low-sea rules (mean per map over 8 maps, size 6)

Rules: S1 = sea plot with >= 4 land neighbours falls dry, straits of 1 plot between land areas of >= 8 plots bridged; S2 = >= 3 neighbours, then a second pass >= 5 on the result, straits <= 2; S3 = >= 2 neighbours, second pass >= 5, straits <= 3. Land-capable zone only (the ocean rim stays sea), lakes untouched.

| rule | shelf plots | % of Holocene land | of them bridge plots | land areas | areas >= 20 plots | largest area | enclosed lakes (< ocean min) | lake plots | inland seas | inland sea plots | water features lost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Holocene | 0 | 0.0 | 0.0 | 5.6 | 2.6 | 2264 | 9.8 | 12.0 | 0.1 | 4 | 0.0 |
| S1 mild | 115 | 3.9 | 0.5 | 4.9 | 2.2 | 2372 | 10.1 | 14.9 | 0.0 | 0 | 18.4 |
| S2 medium | 288 | 9.8 | 1.0 | 3.8 | 2.1 | 2563 | 10.1 | 16.2 | 0.1 | 21 | 46.2 |
| S3 bold | 422 | 14.4 | 2.1 | 2.9 | 2.0 | 2683 | 10.0 | 14.6 | 0.1 | 19 | 65.1 |
