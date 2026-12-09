import matplotlib
matplotlib.use("Agg")

import pandas as pd
import matplotlib.pyplot as plt

hwinfo_file = "cpu_power_log_video_2_qp32_run.csv"
process_file = "energy_results_video_2_qp32_process_run.csv"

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

energy = pd.read_csv(process_file)
energy["start_time"] = pd.to_datetime(
    "2026-11-18 " + energy["start_time"].astype(str),
    format="%Y-%m-%d %H:%M:%S",
)
energy["end_time"] = pd.to_datetime(
    "2026-11-18 " + energy["end_time"].astype(str),
    format="%Y-%m-%d %H:%M:%S",
)

colors = {
    "encode": "tab:blue",
    "decode": "tab:orange",
    "nn_task": "tab:green",
}

legend_added = {
    "encode": False,
    "decode": False,
    "nn_task": False,
}

plt.figure(figsize=(12, 6))

plt.plot(
    hw["timestamp"],
    hw["power_w"],
    color="black",
    linewidth=1,
    label="Puissance CPU",
)

for stage, color in colors.items():
    subset = energy[energy["stage"] == stage]

    for _, row in subset.iterrows():
        plt.axvspan(
            row["start_time"],
            row["end_time"],
            color=color,
            alpha=0.25,
            label=stage if not legend_added[stage] else None,
        )
        legend_added[stage] = True

plt.xlabel("Temps")
plt.ylabel("Puissance CPU (W)")
plt.title("Puissance au cours d’une exécution représentative")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("power_profile_video_2_qp32.png", dpi=300)

print("Graphique créé : power_profile_video_2_qp32.png")