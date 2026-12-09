import argparse
import os
import pandas as pd
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("--process", required=True)
parser.add_argument("--hwinfo", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--summary", required=True)
parser.add_argument("--date", required=True)
parser.add_argument("--idle", type=float, default=1.80)

args = parser.parse_args()

hwinfo_file = args.hwinfo
energy_file = args.process
output_file = args.output
summary_file = args.summary
run_date = args.date
idle_power_w = args.idle

if os.path.exists(output_file):
    raise FileExistsError(f"Le fichier existe déjà : {output_file}")

if os.path.exists(summary_file):
    raise FileExistsError(f"Le fichier existe déjà : {summary_file}")

hw = pd.read_csv(hwinfo_file, encoding="cp1252", low_memory=False)
hw = hw[["Date", "Time", "CPU Package Power [W]"]].copy()
hw.columns = ["date", "time", "power_w"]

hw = hw[hw["date"].notna()]
hw = hw[hw["time"].notna()]

hw["date"] = hw["date"].astype(str).str.strip()
hw["time"] = hw["time"].astype(str).str.strip()

hw = hw[hw["date"] != "Date"]
hw = hw[hw["time"] != "Time"]
hw = hw[hw["date"] != "nan"]
hw = hw[hw["time"] != "nan"]

hw["timestamp"] = pd.to_datetime(
    hw["date"] + " " + hw["time"],
    format="%d.%m.%Y %H:%M:%S.%f",
    errors="coerce",
)

hw = hw.dropna(subset=["timestamp"])
hw["timestamp"] = hw["timestamp"] - pd.Timedelta(hours=1)

hw["power_w"] = pd.to_numeric(hw["power_w"], errors="coerce")
hw = hw.dropna(subset=["timestamp", "power_w"])
hw = hw.sort_values("timestamp").reset_index(drop=True)

energy = pd.read_csv(energy_file)
energy["start_time"] = pd.to_datetime(
    run_date + " " + energy["start_time"].astype(str),
    format="%Y-%m-%d %H:%M:%S",
)
energy["end_time"] = pd.to_datetime(
    run_date + " " + energy["end_time"].astype(str),
    format="%Y-%m-%d %H:%M:%S",
)

def integrate_power(start, end):
    mask = (hw["timestamp"] >= start) & (hw["timestamp"] <= end)
    segment = hw.loc[mask, ["timestamp", "power_w"]].copy()

    if len(segment) < 2:
        return np.nan, np.nan, 0

    segment = segment.sort_values("timestamp")
    duration_s = (segment["timestamp"].iloc[-1] - segment["timestamp"].iloc[0]).total_seconds()

    energy_total_j = np.trapz(segment["power_w"], segment["timestamp"].astype(np.int64) / 1e9)
    energy_net_j = np.trapz(
        segment["power_w"] - idle_power_w,
        segment["timestamp"].astype(np.int64) / 1e9,
    )

    return energy_total_j, energy_net_j, duration_s

results = []

for _, row in energy.iterrows():
    total_j, net_j, covered_s = integrate_power(row["start_time"], row["end_time"])
    wall_s = (row["end_time"] - row["start_time"]).total_seconds()

    results.append({
        "timestamp": row["timestamp"],
        "sequence": row["sequence"],
        "qp": row["qp"],
        "stage": row["stage"],
        "start_time": row["start_time"],
        "end_time": row["end_time"],
        "wall_duration_s": wall_s,
        "hwinfo_covered_duration_s": covered_s,
        "idle_power_w": idle_power_w,
        "energy_total_J": total_j,
        "energy_net_J": net_j,
    })

results = pd.DataFrame(results)
results.to_csv(output_file, index=False)

summary = results.groupby("stage", as_index=False).agg(
    n_steps=("stage", "count"),
    wall_duration_s=("wall_duration_s", "sum"),
    hwinfo_covered_duration_s=("hwinfo_covered_duration_s", "sum"),
    energy_total_J=("energy_total_J", "sum"),
    energy_net_J=("energy_net_J", "sum"),
)

summary["idle_power_w"] = idle_power_w
summary.to_csv(summary_file, index=False)

print(f"Fichier détaillé : {output_file}")
print(f"Fichier résumé : {summary_file}")
print(f"Puissance idle utilisée : {idle_power_w:.3f} W")
print(summary.to_string(index=False))