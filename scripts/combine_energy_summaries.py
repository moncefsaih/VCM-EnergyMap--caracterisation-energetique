import glob
import re
import pandas as pd

files = sorted(glob.glob("energy_results_video_*_qp*_energy_summary_run.csv"))

rows = []

for f in files:
    match = re.search(r"energy_results_(video_\d+)_qp(\d+)_energy_summary_run\.csv", f)

    if not match:
        print(f"Nom non reconnu : {f}")
        continue

    video = match.group(1)
    sequence = f"{video}_skip1"
    qp = match.group(2)

    df = pd.read_csv(f)

    for _, row in df.iterrows():
        rows.append({
            "file": f,
            "sequence": sequence,
            "qp": qp,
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

print(f"Fichier créé : energy_summary_9_runs.csv")
print(f"Nombre de lignes : {len(out)}")
print(out)