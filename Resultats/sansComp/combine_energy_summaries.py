import glob
import os
import re
import pandas as pd

files = sorted(glob.glob("energy_results_video_*_energy_summary_run*.csv"))

rows = []

for f in files:
    base = os.path.basename(f)
    match = re.search(
        r"energy_results_(video_\d+)(?:_skip\d+)?(?:_(uncmp|qp\d+))?_energy_summary_run(\d*)\.csv$",
        base,
    )

    if not match:
        print(f"Nom non reconnu : {f}")
        continue

    video = match.group(1)
    sequence = f"{video}_skip1"
    qp_from_name = match.group(2).replace("qp", "") if match.group(2) else "uncmp"

    df = pd.read_csv(f)

    for _, row in df.iterrows():
        qp_val = row["qp"] if "qp" in df.columns and pd.notna(row["qp"]) else qp_from_name
        rows.append({
            "file": f,
            "sequence": sequence,
            "qp": qp_val,
            "stage": row["stage"],
            "n_steps": row["n_steps"],
            "wall_duration_s": row["wall_duration_s"],
            "hwinfo_covered_duration_s": row["hwinfo_covered_duration_s"],
            "energy_total_J": row["energy_total_J"],
            "energy_net_J": row["energy_net_J"],
            "idle_power_w": row["idle_power_w"],
        })

out = pd.DataFrame(rows)
out.to_csv("energy_summary_9_runs.csv", index=False)

print("Fichier créé : energy_summary_9_runs.csv")
print(f"Nombre de lignes : {len(out)}")
print(out)