#!/usr/bin/env python3
"""Clean Max's Expedition export into the race-window analysis file.

    pip install pygeomag          # on top of starter/requirements.txt
    .venv/bin/python races/alir2026/scripts/clean_expedition.py races/alir2026/raw/max \
        races/alir2026/raw/max/max_expedition_clean.csv.gz

Every instrument number on the Max pages comes from this file's output.

DIRECTIONS ARE TRUE. Expedition logged COG, HDG and TWD in degrees MAGNETIC
(logged COG sits 12.4 deg above the bearing between successive GPS fixes; the
WMM2025 variation here is 12.4-13.4 W). `COG`, `HDG` and `TWD` in the output are
converted to true so they can be compared with forecasts, buoys, charts and
tidal axes. The magnetic values are kept as `COG_mag`, `HDG_mag`, `TWD_mag`.

What is removed:
1. A MIS-STAMPED TAIL, 230 rows. The last lines of exp_0725.csv are stamped
   Saturday 07:03 but their own GPS clock reads Sunday 26 July 14:52 UTC, with
   the boat at rest. Found where the file's clock jumps backwards. Left in, it
   interleaves a stationary boat with the moving one for four minutes.
2. EMPTY ROWS, 1,750: no sensor data at all. These are the logger's gaps.
3. One duplicate timestamp (the less complete copy).

What is changed:
4. A SLOW CLOCK, 27,509 rows stamped Thu 20:15:06 to Fri 04:01:00. After a logger
   drop-out the PC clock came back 126.7 s behind and stayed there. The log's own
   GPS clock shows it, and so does the YB tracker: positions disagree by up to
   560 m as stamped and about 6 m once shifted. `TimeFixed` = 1 on the rows moved.
5. THE 26-DEGREE HEADING FAULT, 12,688 rows (7.9%). HDG steps down ~26 deg and
   back within seconds while COG does not move. Each step is followed in and out
   (a state machine), which leaves 22 stray 26-deg jumps; testing against a
   rolling median instead leaves 915. TWD carries the same fault and is rebuilt
   from the repaired heading plus TWA. TWA never uses heading.
6. BOAT-SPEED GLITCHES, 139 samples blanked: more than 4 kt from the local
   30-second median, or above 14 kt.
7. One zero depth.

What is only flagged: `BspFlag` = zero_while_moving where the log reads 0 at
1 kt or more over the ground (1,017 rows, most of them Friday 10:30-11:10).

NOT done, on purpose: rows without a GPS fix stay (their other channels are
good), and no position is filtered (none sits over 20 m from its neighbours).
An earlier version dropped 4,683 rows for the first and 994 fixes for the second.
"""
import glob
import os
import sys

import numpy as np
import pandas as pd
from pygeomag import GeoMag

GUN = pd.Timestamp("2026-07-23 13:55:00")
FINISH = pd.Timestamp("2026-07-25 11:57:18")
EDT = pd.Timedelta(hours=4)
FAULT = 26.0                     # deg; step in/out medians 26.1, crab-angle estimate 25.7
BSP_MAX, BSP_TOL, BSP_WIN = 14.0, 4.0, 31
SENSORS = ["BSP", "SOG", "COG", "HDG", "TWA", "TWS", "TWD", "AWA", "AWS", "Heel",
           "Rudder", "SeaTemp", "Depth", "Lat", "Lon"]


def wrap(deg):
    """Signed angular difference in [-180, 180)."""
    return (deg + 180) % 360 - 180


def load_raw(src):
    parts = []
    for f in sorted(glob.glob(os.path.join(src, "**", "exp_*.csv"), recursive=True)):
        d = pd.read_csv(f, low_memory=False)
        d["tail"] = (d.UTC.diff() * 86400 < -5).cumsum() > 0   # the file's clock ran backwards
        parts.append(d)
    if not parts:
        sys.exit(f"no exp_*.csv under {src}")
    df = pd.concat(parts, ignore_index=True)
    df["t"] = pd.to_datetime(df.UTC, unit="D", origin="1899-12-30").dt.round("ms") - EDT
    return df


def fix_slow_clock(df, report=print):
    """Shift the block whose stamps trail its own GPS clock by about two minutes."""
    lag = (df.UTC - df["GPS time"]) * 86400                     # stamp minus GPS clock, s
    slow = (lag + 125).abs() < 6
    o = df.t[~df["tail"]].sort_values(kind="stable")
    run = (o.diff().dt.total_seconds() > 5).cumsum().reindex(df.index)      # unbroken stretches of log
    block = run.between(run[slow].min(), run[slow].max())
    a, b = df.t[block].min(), df.t[block].max()
    shift = lag[(lag.abs() < 10)].median() - lag[slow].median()
    df["TimeFixed"] = block.astype(int)
    df.loc[block, "t"] += pd.Timedelta(seconds=round(shift, 1))
    report(f"slow clock             {int(block.sum())} rows moved +{shift:.1f} s ({a:%a %H:%M:%S} to {b:%a %H:%M:%S} as stamped)")
    return df


def heading_fault(hdg, dt):
    """True while the compass is in its low state. The fault is one-sided, so a
    step of about -26 always enters it and a step of about +26 always leaves."""
    step = np.r_[np.nan, wrap(np.diff(hdg))]
    out, on = np.zeros(len(hdg), bool), False
    for i in range(1, len(hdg)):
        if dt[i] > 5:
            on = False
        elif -31 < step[i] < -20:
            on = True
        elif 20 < step[i] < 31:
            on = False
        out[i] = on
    return out & ~np.isnan(hdg)


def clean(df, report=print):
    df = fix_slow_clock(df, report)
    r = df[(df.t >= GUN) & (df.t <= FINISH)].sort_values("t", kind="stable").reset_index(drop=True)
    report(f"race window            {len(df)} -> {len(r)} rows")

    def drop(mask, what):
        nonlocal r
        report(f"{what:<22s} {int(mask.sum())} rows removed")
        r = r[~mask].reset_index(drop=True)

    drop(r["tail"], "mis-stamped tail")
    drop(r[SENSORS].isna().all(axis=1), "empty rows")
    order = r[SENSORS].notna().sum(axis=1).sort_values(ascending=False, kind="stable").index
    keep = r.loc[order].drop_duplicates("t").index
    drop(~r.index.isin(keep), "duplicate time")

    med = r.BSP.rolling(BSP_WIN, center=True, min_periods=5).median()
    bad = (r.BSP > BSP_MAX) | ((r.BSP - med).abs() > BSP_TOL)
    r["BSP"] = r.BSP.where(~bad)
    stuck = (r.BSP == 0) & (r.SOG >= 1.0)
    r["BspFlag"] = np.where(bad, "removed", np.where(stuck, "zero_while_moving", ""))
    report(f"boat-speed glitches    {int(bad.sum())} blanked; {int(stuck.sum())} flagged stuck at 0")

    fault = heading_fault(r.HDG.values, r.t.diff().dt.total_seconds().values)
    r["HDG_mag"] = ((r.HDG + np.where(fault, FAULT, 0)) % 360).round(1)
    r["HdgRepaired"] = fault.astype(int)
    r["TWD_mag"] = ((r.HDG_mag + r.TWA) % 360).round(1)
    r["COG_mag"] = r.COG
    report(f"heading fault          {int(fault.sum())} repaired ({100*fault.mean():.2f}%)")

    # magnetic -> true with the local variation, sampled every ~10 minutes
    pos = r.set_index("t")[["Lat", "Lon"]].interpolate("time", limit_direction="both").values
    gm, at = GeoMag(), np.arange(0, len(r), 600)
    var = np.interp(np.arange(len(r)), at,
                    [gm.calculate(glat=pos[i][0], glon=pos[i][1], alt=0, time=2026.56).d for i in at])
    for ch in ("COG", "HDG", "TWD"):
        r[ch] = ((r[ch + "_mag"] + var) % 360).round(1)
    report(f"magnetic -> true       variation {var.max():.1f} to {var.min():.1f} deg")

    zero = r.Depth == 0
    r["Depth"] = r.Depth.where(~zero)
    report(f"zero depths            {int(zero.sum())} blanked")
    return r.set_index("t")[[
        "Lat", "Lon", "SOG", "COG", "HDG", "BSP", "AWA", "AWS", "TWA", "TWS", "TWD",
        "Heel", "Trim", "Rudder", "SeaTemp", "Depth", "Baro", "Mk Lat", "Mk Lon",
        "COG_mag", "HDG_mag", "TWD_mag", "HdgRepaired", "BspFlag", "TimeFixed"]]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    out = clean(load_raw(sys.argv[1]))
    out.to_csv(sys.argv[2], compression={"method": "gzip", "compresslevel": 9, "mtime": 0}
               if sys.argv[2].endswith(".gz") else None)
    print(f"wrote {sys.argv[2]}: {len(out)} rows, {os.path.getsize(sys.argv[2])/1e6:.1f} MB")
