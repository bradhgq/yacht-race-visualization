# Max's onboard data — ALIR 2026

Supplied by the owner 2026-07-26/27. **Private data**: this is a single boat's
instrument record and her crew's performance, committed under the build's
`privacy: build: private` declaration. It does not enter any public cut.

| file | what it is |
|---|---|
| `exp_0723.csv` `exp_0724.csv` `exp_0725.csv` | raw Expedition logs, ~1 Hz, 194-column superset (38 populated), as exported |
| `max_expedition_clean.csv.gz` | **the analysis file**: race window, clock and compass faults fixed, directions true, local time; written by `scripts/clean_expedition.py` |
| `Pogo_50_VPP_Expedition_v2.txt` | design VPP polar, Expedition format. Provenance unattributed — see memo §5 |
| `SailChart_MaxUSA75050v1.txt` | sail crossover chart, TWS x TWA -> J1/G1/C0/A2/A4/WS |
| `gribs/*.grb` | the five forecasts the navigator downloaded and loaded into Expedition; EDT download time in each filename. **Not the navigator's only source**: others were used online and not recorded |

**Use the cleaned file, not the raw exports.** As logged, the raw files have:

- **a slow clock**: 27,509 rows, Thursday 20:15 to Friday 04:01, stamped 126.7 s early
- **magnetic directions**: `COG`, `HDG` and `TWD` read about 13 degrees above true
- **a compass fault**: `HDG` (and `TWD`) drop 26 degrees on 7.9% of rows
- **230 rows from Sunday** stamped as Saturday 07:03 to 07:07
- 1,750 empty rows, 139 boat-speed glitches, and 1,017 rows where boat speed is stuck
  at 0 (kept, flagged in `BspFlag`)

In the cleaned file `TimeFixed` and `HdgRepaired` mark the changed rows, and
`COG_mag`, `HDG_mag`, `TWD_mag` keep the magnetic values. Each rule and its reason is
in `clean_expedition.py`.

Regenerate (needs `pip install pygeomag`):

    .venv/bin/python races/alir2026/scripts/clean_expedition.py \
        races/alir2026/raw/max races/alir2026/raw/max/max_expedition_clean.csv.gz
