import matplotlib
matplotlib.use("Agg")

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("final_component_results_9_runs.csv")

plt.figure(figsize=(8, 5))

for seq, group in df.groupby("sequence"):
    plt.plot(
        group["avg_bpp"],
        group["end_accuracy"],
        marker="o",
        label=seq,
    )

plt.xlabel("Débit moyen (bpp)")
plt.ylabel("Précision finale")
plt.title("Précision vs débit")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("accuracy_vs_bitrate.png", dpi=300)

print("Graphique créé : accuracy_vs_bitrate.png")