"""Find periods in the open dataset where a turbine steers its wake onto a neighbour.

Run from the repository folder:  uv run python find_steering_periods.py
Writes steering_periods.csv next to this script and prints the best candidates.
The first run loads the fastlog day by day and can take a while; later runs use the cache.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from hot_open.fastlog_helpers import load_hot_fl_data
from hot_open.settings import get_filestore_dir

PAIRS = {"T03->T04": ("T03", "T04", (260.0, 290.0))}
WS_RANGE, MIN_UP_KW, RATED_KW = (6.0, 12.0), 150.0, 2300.0
MAX_GAP_MIN, MIN_LEN_MIN = 30, 90

WD = "computed_core_post_processed_consensus_wind_direction_true_degrees"
YAW = "computed_driver_pre_processed_yaw_direction_true_degrees"
TOGGLE = "computed_driver_post_processed_toggle_state"


def circ_mean(s):
    r = np.deg2rad(s)
    return np.rad2deg(np.arctan2(np.sin(r).resample("1min").mean(), np.cos(r).resample("1min").mean())) % 360


def normal(d):
    limited = (d["PowerRed_PowerRed"].ffill() > 0) | (d["ActLimit_Power"].ffill() < RATED_KW)
    return ((d["ActPower_Value"] > 0) & ~limited).resample("1min").sum() == 60


def minutes_for_day(up, down, day):
    fl = load_hot_fl_data(data_dir=get_filestore_dir(), wtg_numbers=[int(up[1:]), int(down[1:])],
                          start_dt=day, end_dt_excl=day + pd.Timedelta("1D"), extra_tags=[WD, YAW, TOGGLE])
    u = fl[up]
    m = pd.DataFrame({"ws": u["AcWindSp_AcWindSp"].resample("1min").mean(), "wd": circ_mean(u[WD]),
                      "yaw": circ_mean(u[YAW]), "p_up": u["ActPower_Value"].resample("1min").mean(),
                      "toggle": u[TOGGLE].resample("1min").mean() if TOGGLE in u else np.nan,
                      "normal_up": normal(u), "normal_down": normal(fl[down])})
    m["yaw_mis"] = (m["wd"] - m["yaw"] + 180) % 360 - 180
    return m


def find_blocks(m, wd_window):
    ok = (m["wd"].between(*wd_window) & m["ws"].between(*WS_RANGE) & m["normal_up"] & m["normal_down"]
          & (m["p_up"] > MIN_UP_KW))
    t = m.index[ok]
    if len(t) == 0:
        return []
    blocks, start, prev = [], t[0], t[0]
    for ts in t[1:]:
        if (ts - prev) > pd.Timedelta(minutes=MAX_GAP_MIN):
            blocks.append((start, prev))
            start = ts
        prev = ts
    blocks.append((start, prev))
    out = []
    for s, e in blocks:
        b = m.loc[s:e]
        q = ok.loc[s:e]
        if (e - s) < pd.Timedelta(minutes=MIN_LEN_MIN):
            continue
        on = q & (b["toggle"] > 0.5)
        out.append({"start": s, "end": e + pd.Timedelta("1min"), "hours": round((e - s).total_seconds() / 3600, 1),
                    "scored_min": int(q.sum()), "toggle_on_min": int(on.sum()),
                    "toggle_off_min": int((q & (b["toggle"] < 0.5)).sum()),
                    "mean_abs_yaw_on": round(b.loc[on, "yaw_mis"].abs().mean(), 1),
                    "mean_ws": round(b.loc[q, "ws"].mean(), 1)})
    return out


rows = []
for pair, (up, down, wd_window) in PAIRS.items():
    day_dirs = sorted((get_filestore_dir() / "FL" / "HOT" / str(int(up[1:]) + 2304509)).iterdir())
    days = [pd.Timestamp(d.name, tz="UTC") for d in day_dirs if d.is_dir()]
    parts = []
    for i, day in enumerate(days):
        print(f"{pair}: {day:%Y-%m-%d} ({i + 1}/{len(days)})", flush=True)
        try:
            parts.append(minutes_for_day(up, down, day))
        except Exception as exc:  # a missing day should not stop the search
            print(f"  skipped: {exc}")
    m = pd.concat(parts).sort_index()
    rows += [{"pair": pair, **b} for b in find_blocks(m, wd_window)]

res = pd.DataFrame(rows)
res["score"] = res["scored_min"] * np.minimum(res["toggle_on_min"], res["toggle_off_min"]).clip(lower=1) ** 0.5
res = res.sort_values(["pair", "score"], ascending=[True, False])
res.to_csv(Path(__file__).with_name("steering_periods.csv"), index=False)
pd.set_option("display.width", 200)
print(res.groupby("pair").head(8).drop(columns="score").to_string(index=False))
