import pandas as pd

accuracy = pd.read_csv("accuracy_results_9_runs.csv")
energy = pd.read_csv("energy_summary_9_runs.csv")

if "dataset" in accuracy.columns:
    accuracy = accuracy.rename(columns={"dataset": "sequence"})

# Normaliser 'video_1_skip1_768x432_10' -> 'video_1_skip1' pour aligner les deux tables
accuracy["sequence"] = (
    accuracy["sequence"]
    .astype(str)
    .str.strip()
    .str.replace(r"_\d+x\d+_\d+$", "", regex=True)
)
energy["sequence"] = (
    energy["sequence"]
    .astype(str)
    .str.strip()
    .str.replace(r"_\d+x\d+_\d+$", "", regex=True)
)

# Conserver qp en texte normalisé ('uncmp', '22', '32', '42') sans détruire 'uncmp' en NaN
accuracy["qp"] = accuracy["qp"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
energy["qp"] = energy["qp"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)

energy_pivot = energy.pivot_table(
    index=["sequence", "qp"],
    columns="stage",
    values=["energy_total_J", "energy_net_J"],
    aggfunc="sum",
    dropna=False,
)

energy_pivot.columns = [
    f"energy_{stage}_{metric}"
    for metric, stage in energy_pivot.columns
]
energy_pivot = energy_pivot.reset_index()

# Garantir la présence des 3 étapes (encode, decode, nn_task) même en mode Bypass (uncmp)
for stage in ["encode", "decode", "nn_task"]:
    for metric in ["energy_total_J", "energy_net_J"]:
        col = f"energy_{stage}_{metric}"
        if col not in energy_pivot.columns:
            energy_pivot[col] = 0.0
        else:
            energy_pivot[col] = energy_pivot[col].fillna(0.0)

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

# Alignement final avec le schéma des autres fichiers (n_images et energy_per_image_J)
merged["n_images"] = merged["num_of_coded_frame"] if "num_of_coded_frame" in merged.columns else 8
merged["energy_per_image_J"] = merged["energy_net_J"] / merged["n_images"]

merged.to_csv("final_component_results_9_runs.csv", index=False)

print("Fichier créé : final_component_results_9_runs.csv")
print(f"Nombre de lignes : {len(merged)}")
print(merged)