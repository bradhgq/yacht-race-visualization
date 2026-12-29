# ALIR 2026: what Max's instrument log shows

Max is a Pogo 50, sail USA75050, Spinnaker Division 9. Elapsed 46:02:18, official
finish 11:57:18 Saturday (amended by the Race Committee).

Source files and the cleaning rules: `raw/max/README.md`. The 30 charts built on
this: `max-dashboard-chart-catalogue.md`. Every number below comes from
`max_expedition_clean.csv.gz` through `scripts/gen_max_constants.py` and
`scripts/gen_insights.py`. Directions are true.

Labels: **[fact]** read from the data · **[inference]** a judgment ·
**[recall]** from memory · **[predicted]** a model or tide table.

## 1. What the log holds

192,001 rows, 194 columns, about one row a second, Wednesday night to Saturday
13:03. 38 columns carry data. The race window has 162,901 rows and 160,920 after
cleaning. The longest gap is 4 min 23 s.

| channel | rows with a value |
|---|---|
| wind (`AWA AWS TWA TWS TWD`), `HDG`, `Rudder` | 100% |
| `SOG`, `COG`, `SeaTemp` | 99.9% |
| `BSP`, `Heel`, `Trim` | 98.5% |
| `Lat`, `Lon`, `Depth` | 97.1% |
| `Baro` | 29.3% |

Not usable: `Set`, `Drift`, `Leeway`, `TackLossT/D` and the sail columns are empty.
`ROT` is pinned. The start-line columns (`DistToLn`, `BelowLn`, line ends) refer to
a line about 15 nm from the start, so no start-line analysis is possible.

## 2. Data quality

**Tracker agreement [fact].** 736 of 748 tracker fixes in the race have an
instrument fix within 5 s. Median separation 6.1 m, 95% within 11.6 m, largest 70 m.

**Finish [fact].** The finish line runs due west from the Glen Cove light. Max's GPS
crosses it at 11:56:58, 20 s before the official 11:57:18.

**Boat speed reads about 6% high [inference].** Corrected as *k* = 0.940 x logged
BSP, the value that makes the median along-heading current zero. At that value the
distance through the water equals the distance over the ground (226.6 nm each).
Those are the same assumption twice, not two confirmations. The true-wind channels
were computed on board with the uncorrected speed; correcting it moves TWS by 0.1 kt
and TWA by 2 degrees at the median, so they are used as logged.

**Distance.** Use the integral of `SOG`. Summing GPS points inflates distance about 6%.

## 3. What it shows

**Wind [fact].** Thursday SW to SE, building to 12.8 kt. In the dawn park (Friday
04:00 to 12:00) it came from every direction except 172 to 268 degrees, and was
under 3 kt for 38% of the time. Around 11:00 it had no steady direction, then
returned from the SE. Do not quote a rotation total or a "range" for the park: both
change with the averaging window. Average angles as vectors, never with a median.

**Forecast files [fact].** Hours with 6 kt or more, forecast minus measured:

| model | hours | average miss | typical miss | direction |
|---|---|---|---|---|
| GFS | 18 | -0.9 kt | 1.6 kt | 17 deg |
| HRRR-X | 16 | -2.1 kt | 2.2 kt | 18 deg |
| ECMWF | 9 | -2.5 kt | 2.7 kt | 40 deg |
| all | 43 | -1.7 kt | 2.0 kt | 22 deg |

The files showed a light patch around 05:00 Friday but had the wind back hours early:
for 11:00 GFS had 7.6 kt and Max had 1.8. For 05:00 Saturday ECMWF had 1.6 kt from
243, Max had 8.4 kt from 033. `EX_HRRR_0027` holds one wind component only.

These are the five files the navigator downloaded and loaded into Expedition (owner,
2026-12-29). They were not the only source: others were used online and were not
recorded [recall]. So score the files, and claim nothing about what the navigator
knew or how old that information was.

**Boat speed against the design [fact for the arithmetic].** Above 6 kt, 25.6 h
scored: 172 nm sailed against 223 nm of target, 22.9% short.

| wind | % of target | | wind angle | hours | % of target |
|---|---|---|---|---|---|
| 0-4 kt | 36 | | 0-45 | 0.5 | 90 |
| 4-6 | 54 | | 45-60 | 4.2 | 84 |
| 6-8 | 69 | | 60-90 | 5.6 | 85 |
| 8-10 | 77 | | 90-120 | 4.2 | 73 |
| 10-12 | 83 | | 120-150 | 9.0 | 71 |
| 12-20 | 89 | | 150-180 | 2.2 | 78 |

Below 6 kt the design speeds are optimistic, so those rows do not judge the crew.

**By recommended sail [fact for the gap, inference for the cause].** % of target:

| | 4-6 kt | 6-8 | 8-10 | 10-12 | 12-20 |
|---|---|---|---|---|---|
| G1 | 67 | 77 | 82 | 88 | 92 |
| C0 | 50 | 66 | 75 | 77 | |
| A2 | 52 | 66 | 72 | 77 | 79 |

The log does not say which sail was up. Slow under a kite and no kite up look the
same. The owner's crew log is [recall]: it may annotate this, never score it.

**Tacks and gybes [fact under the rule].** 35 tacks and 7 gybes; 25 tacks were in the
harbor. Rule: the wind angle holds one side for 90 s, then the other for 90 s. In 30
tacks from over 3 kt, speed fell to 82% and recovered in about 1.5 minutes. Five
usable gybes are too few to compare.

**Current [inference].** Ground track minus water track. At Plum Gut (20:37) the ebb
peaked at 0.9 kt, or 0.6 to 1.1 allowing for compass, sideslip and speed error,
against 1.2 to 1.5 predicted at the same times. Only points within 1.5 nm of the gate
are comparable with the table. Away from the Gut the estimate is weak: heading minus
course is +9 deg on starboard and -2.5 on port, so sideslip and a compass offset add
0.5 to 1 kt across the track on a fast reach. Do not quote hours above a threshold.

**Other [fact].** Sea temperature: about 23 C in the harbor, 18.3 near Montauk, 21 in
the Sound. Least depth 4.5 m, Friday 14:30. Waypoints: 17 legs; Montauk was held for
25 h 55 min; ten changes between 05:58 and 06:29 Saturday, then one held 3 h 45 min.

## 4. Corrections made 2026-12-29

These were published on the review pages and are wrong:

| earlier claim | corrected |
|---|---|
| a second boat interleaved through the whole log, 6,664 rows | 230 rows from Sunday, stamped Saturday |
| the log's times are good throughout | 126.7 s slow, Thu 20:15 to Fri 04:01 |
| tracker disagreement up to 600 m "on fast legs" | that clock fault; largest is 70 m |
| finish: nearest the light at 11:56:30, seven boat lengths off | crosses the line at 11:56:58 |
| headings and wind directions are true | logged magnetic, about 13 deg high |
| heading fault on 7.17% of samples | 7.88% |
| wind range 348 deg in the park; a third of the race's rotation | figures withdrawn |
| 87 or 88 maneuvers | 42 |
| Plum Gut ebb 2.7x stronger than predicted, slack 20 min late | weaker than predicted |
| current over 1.5 kt for about 12 h | withdrawn |
| 88% of the race sailed on Thursday-evening forecasts; "what the navigator knew" | withdrawn: other sources were in use |
| ECMWF 162 deg out; pooled direction error 29 deg | 150 deg; 22 deg |

## 5. Decisions for the owner

1. **Where did the polar and the sail chart come from?** Neither file says. The "22.9%
   short" figure is only as good as the polar.
2. **VMG.** Invariant I18 bans the word because tracker data carries no wind. Max's
   log does. Using it needs an owner ruling and an amendment first.
3. **Public cut.** Which of these charts, if any, may leave the private cut. C26 and
   C27 describe identifiable people's work.
4. **Calibration.** If a current number ships, *k* = 0.940 needs a `decisions/` entry.
