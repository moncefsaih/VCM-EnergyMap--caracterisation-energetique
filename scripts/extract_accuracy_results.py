import glob
import pandas as pd

logs = sorted(glob.glob("logs/video_*_qp*_skip1_RA_inner_run1.log"))

rows = []

for log_file in logs:
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # trouver la dernière ligne d'en-tête du tableau
    header_idx = None
    for i, line in enumerate(lines):
        if "avg_bpp" in line and "end_accuracy" in line:
            header_idx = i

    if header_idx is None:
        print(f"Aucun tableau trouvé dans {log_file}")
        continue

    # prendre les lignes après l'en-tête
    data_lines = []
    for line in lines[header_idx + 1:]:
        if line.strip().startswith("|"):
            data_lines.append(line.strip())
        else:
            break

    if not data_lines:
        print(f"Aucune donnée trouvée dans {log_file}")
        continue

    # prendre la dernière ligne de données
    last = data_lines[-1]
    parts = [p.strip() for p in last.split("|") if p.strip()]

    if len(parts) < 7:
        print(f"Ligne incomplète dans {log_file} : {parts}")
        continue

    index, dataset, qp, avg_bpp, end_accuracy, encode, decode, nn_task = parts[:8]

    rows.append({
        "log_file": log_file,
        "dataset": dataset,
        "qp": qp,
        "avg_bpp": avg_bpp,
        "end_accuracy": end_accuracy,
        "encode": encode,
        "decode": decode,
        "nn_task": nn_task,
    })

out = pd.DataFrame(rows)
out.to_csv("accuracy_results_9_runs.csv", index=False)

print(f"Fichier créé : accuracy_results_9_runs.csv")
print(f"Nombre de lignes : {len(out)}")
print(out)