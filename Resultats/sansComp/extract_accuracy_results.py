import glob
import re
import pandas as pd

# Capture run1.log, run2.log, run3.log (9 fichiers au total si 3 séquences x 3 runs)
logs = sorted(glob.glob("logs/video_*_skip1_uncmp_run*.log"))

rows = []

for log_file in logs:
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # 1. Trouver la dernière ligne d'en-tête contenant end_accuracy et bitrate/avg_bpp
    header_idx = None
    for i, line in enumerate(lines):
        if "end_accuracy" in line and ("bitrate (kbps)" in line or "avg_bpp" in line):
            header_idx = i

    if header_idx is None:
        print(f"Aucun tableau trouvé dans {log_file}")
        continue

    # Extraire les noms de colonnes réels (en ignorant la colonne d'index vide)
    headers = [h.strip() for h in lines[header_idx].split("|") if h.strip()]

    # 2. Récupérer les lignes de données en ignorant les bordures (|----+...)
    data_lines = []
    for line in lines[header_idx + 1:]:
        s = line.strip()
        if s.startswith("+") or s.startswith("|---"):
            continue
        if s.startswith("|"):
            data_lines.append(s)
        else:
            break

    if not data_lines:
        print(f"Aucune donnée trouvée dans {log_file}")
        continue

    # 3. Associer dynamiquement chaque colonne à sa valeur
    last = data_lines[-1]
    parts = [p.strip() for p in last.split("|") if p.strip()]
    values = parts[1:]  # Ignorer l'index numérique (ex. '0')

    if len(values) != len(headers):
        print(f"Format inattendu dans {log_file} : {len(headers)} colonnes vs {len(values)} valeurs")
        continue

    record = dict(zip(headers, values))

    # Calculer avg_bpp équivalent si seul bitrate (kbps) est présent (pour compatibilité avec vos autres CSV)
    bitrate_kbps = float(record["bitrate (kbps)"]) if "bitrate (kbps)" in record else None
    avg_bpp = float(record["avg_bpp"]) if "avg_bpp" in record else None
    if avg_bpp is None and bitrate_kbps is not None:
        m = re.search(r"(\d+)x(\d+)_(\d+)", record.get("Dataset", ""))
        if m:
            w, h, fps = int(m.group(1)), int(m.group(2)), int(m.group(3))
            avg_bpp = (bitrate_kbps * 1000.0) / (w * h * fps)

    rows.append({
        "log_file": log_file,
        "dataset": record.get("Dataset"),
        "fps": int(record["fps"]) if "fps" in record else None,
        "num_of_coded_frame": int(record["num_of_coded_frame"]) if "num_of_coded_frame" in record else None,
        "qp": record.get("qp"),
        "bitrate_kbps": bitrate_kbps,
        "avg_bpp": round(avg_bpp, 6) if avg_bpp is not None else None,
        "end_accuracy": float(record["end_accuracy"]),
        "encode": float(record["encode"]),
        "decode": float(record["decode"]),
        "nn_task": float(record["nn_task"]),
    })

out = pd.DataFrame(rows)
out.to_csv("accuracy_results_9_runs.csv", index=False)

print("Fichier créé : accuracy_results_9_runs.csv")
print(f"Nombre de lignes : {len(out)}")
print(out.to_string(index=False))