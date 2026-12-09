import pandas as pd

accuracy = pd.read_csv("accuracy_results_9_runs.csv")
energy = pd.read_csv("energy_summary_9_runs.csv")

accuracy = accuracy.rename(columns={"dataset": "sequence"})

accuracy["sequence"] = (
    accuracy["sequence"]
    .astype(str)
    .str.strip()
)

energy["sequence"] = energy["sequence"].astype(str).str.strip()

accuracy["qp"] = pd.to_numeric(accuracy["qp"], errors="coerce").astype("Int64")
energy["qp"] = pd.to_numeric(energy["qp"], errors="coerce").astype("Int64")

energy_pivot = energy.pivot_table(
    index=["sequence", "qp"],
    columns="stage",
    values=["energy_total_J", "energy_net_J"],
    aggfunc="sum",
)

energy_pivot.columns = [
    f"energy_{stage}_{metric}"
    for metric, stage in energy_pivot.columns
]

energy_pivot = energy_pivot.reset_index()

totals = energy.groupby(["sequence", "qp"], as_index=False).agg(
    energy_total_J=("energy_total_J", "sum"),
    energy_net_J=("energy_net_J", "sum"),
)

merged = accuracy.merge(
    energy_pivot,
    on=["sequence", "qp"],
    how="inner",
)

merged = merged.merge(
    totals,
    on=["sequence", "qp"],
    how="inner",
)

merged.to_csv("final_component_results_9_runs.csv", index=False)

print(f"Fichier créé : final_component_results_9_runs.csv")
print(f"Nombre de lignes : {len(merged)}")
print(merged)