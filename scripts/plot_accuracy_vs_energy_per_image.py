import matplotlib
matplotlib.use("Agg")

import json
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("final_component_results_9_runs.csv")

image_counts = {}

for seq in df["sequence"].unique():
    path = f"../data/testF/{seq}/annotations.json"

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        image_counts[seq] = len(data)
    elif "images" in data:
        image_counts[seq] = len(data["images"])
    elif "annotations" in data:
        image_counts[seq] = len(data["annotations"])
    else:
        raise ValueError(f"Format non reconnu pour {path}")

df["n_images"] = df["sequence"].map(image_counts)

df["energy_per_image_J"] = df["energy_net_J"] / df["n_images"]

plt.figure(figsize=(8, 5))

for seq, group in df.groupby("sequence"):
    group = group.sort_values("energy_per_image_J")

    plt.plot(
        group["energy_per_image_J"],
        group["end_accuracy"],
        marker="o",
        linestyle="-",
        label=seq,
    )

plt.xlabel("Énergie nette par image (J)")
plt.ylabel("Précision finale")
plt.title("Précision vs énergie par image")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("accuracy_vs_energy_per_image.png", dpi=300)

df.to_csv("accuracy_energy_per_image_9_runs.csv", index=False)

print("Graphique créé : accuracy_vs_energy_per_image.png")
print("Fichier créé : accuracy_energy_per_image_9_runs.csv")
print(df[["sequence", "qp", "n_images", "energy_per_image_J", "end_accuracy"]])