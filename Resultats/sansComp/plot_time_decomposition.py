import matplotlib
matplotlib.use("Agg")

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("energy_summary_9_runs.csv")

pivot = df.pivot_table(
    index=["sequence", "qp"],
    columns="stage",
    values="wall_duration_s",
    aggfunc="sum",
)

pivot = pivot.reset_index()

pivot["label"] = pivot["sequence"] + " qp" + pivot["qp"].astype(str)

plt.figure(figsize=(12, 6))

x = range(len(pivot))

plt.bar(
    x,
    pivot["encode"],
    label="encode",
)

plt.bar(
    x,
    pivot["decode"],
    bottom=pivot["encode"],
    label="decode",
)

plt.bar(
    x,
    pivot["nn_task"],
    bottom=pivot["encode"] + pivot["decode"],
    label="nn_task",
)

plt.xticks(x, pivot["label"], rotation=45)
plt.ylabel("Temps (s)")
plt.title("Décomposition du temps par composant")
plt.legend()
plt.tight_layout()
plt.savefig("time_decomposition.png", dpi=300)

print("Graphique créé : time_decomposition.png")