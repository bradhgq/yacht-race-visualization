# ALIR 2026: the 30 Max charts

For Max's crew and anyone the owner authorises. All 30 are drawn on the insights
page (`scripts/build_insights_artifact.py`). Five modules are in the private
dashboard. Data from `max_expedition_clean.csv.gz`; findings and corrections in
`max-instruments-exploration.md`.

The chart captions carry the full wording. This list is what each chart is, how far
to trust it, and what must not be claimed from it.

| id | chart | where | trust | do not claim |
|---|---|---|---|---|
| C1 | Wind through the race | `maxwind.js` | fact | a rotation total or range |
| C2 | Wind through the dawn park | insights | fact | that shifting cost time is inference |
| C3 | Wind on deck vs true wind | insights | fact | |
| C4 | Max vs three wind stations | insights | fact | the wind in between |
| C5 | Sea temperature | insights | fact | that it moved the wind |
| C6 | Barometer | insights | fact, 29% coverage | anything about the gaps |
| C7 | Forecast scores | insights, `maxfcst.js` | fact, 43 hours | a ranking of models, or what the navigator knew |
| C8 | Forecast vs wind in the park | insights, `maxfcst.js` | fact | why other boats stopped |
| C9 | ECMWF 150 deg out | insights, `maxfcst.js` | fact | |
| C10 | What the five files covered | insights | fact, about the files | how current the navigator's information was |
| C11 | Error vs age | insights | inference | a trend |
| C12 | The file with half a wind | insights | fact | why |
| C13 | HRRR-X field, 06:00 Friday | insights | fact | |
| C14 | % of target by wind | insights, `maxpolar.js` | fact | crew skill below 6 kt |
| C15 | % of target by wind angle | `maxpolar.js` | fact | the cause |
| C16 | % of target by recommended sail | `maxsails.js` | fact for the gap | which sail was up |
| C17 | Measured vs design speeds | insights | fact | |
| C18 | % of target over time | insights | inference | effort |
| C19 | Heel vs % of target | insights | inference | that heel makes speed |
| C20 | Distance three ways | insights | fact over ground | that water distance confirms *k* |
| C21 | Current at Plum Gut | insights | inference | anything beyond 1.5 nm of the gate |
| C22 | Estimated current, whole course | insights | speculative | hours over a threshold |
| C23 | Fleet at the gate | insights | speculative | corrections for other boats |
| C24 | Tacks and gybes | insights | fact under the 90 s rule | |
| C25 | Cost of a tack | insights | inference | tack vs gybe (5 gybes) |
| C26 | % of target by watch | insights, crew only | inference; watch times are recall | who sailed better |
| C27 | Waypoints | insights, crew only | fact | why it changed |
| C28 | Depth | insights | fact, offset unknown | |
| C29 | Tracker and finish check | `maxtruth.js` | fact | |
| C30 | Max's wind vs fleet speed | insights | inference | cause |

Tracker-derived speed toward a mark is VMC, never VMG (I18), including on C30.

## How they are built

`gen_max_constants.py` writes `modules/maxdata.js`; `gen_insights.py` writes the
insights data. The build only embeds them, so `out/dashboard_data.json` and the
snapshot do not move. Both read the GRIB files, so they need `eccodes`; cleaning
needs `pygeomag`. Neither is a dependency of the build itself.
