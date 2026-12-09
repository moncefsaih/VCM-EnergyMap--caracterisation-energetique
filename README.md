# VCM-EnergyMap — Caractérisation énergétique et compromis débit–précision–énergie d'une chaîne Video Coding for Machines (VCMRS / VTM + Faster R-CNN)

> **Dépôt officiel des livrables techniques et reproductibles** associé au manuscrit :  
> *Caractérisation énergétique et analyse multi-critères (débit–précision–énergie) d'une chaîne Video Coding for Machines sous VCMRS/VTM*  
> **Auteur :** Mounssif Saih — Brahim El Bahloul 
> **Dépôt GitHub :** [moncefsaih/VCM-EnergyMap--caracterisation-energetique](https://github.com/moncefsaih/VCM-EnergyMap--caracterisation-energetique)

---

## 1. Présentation et objectifs de l'étude

Le paradigme **Video Coding for Machines (VCM)** vise à compresser des flux vidéo non plus pour la perception visuelle humaine, mais pour l'exécution fiable d'une tâche d'analyse automatique en aval (détection d'objets). Si les gains en débit binaire sont largement documentés, le coût énergétique complet de la chaîne reste souvent ignoré.

Ce projet propose une **cartographie énergétique empirique bout-en-bout** (`VCM-EnergyMap`) mesurant simultanément :
1. **Le débit binaire** ($\text{kbps}$ / $\text{bpp}$) généré par le codec normatif **VTM** intégré dans **VCMRS** (`VCM-RS v0.12` orchestré via `CompressAI-Vision`) ;
2. **La précision de détection** mesurée par la métrique **COCO AP** ($\text{IoU}=0.50:0.95$) avec **Faster R-CNN** (`ResNeXt-101-32x8d-FPN`) exécuté sur CPU ;
3. **L'énergie électrique consommée** ($\text{J}$) décomposée étape par étape : **encodage VTM** ($E_{\text{enc}}$), **décodage VTM** ($E_{\text{dec}}$) et **inférence neuronale** ($E_{\text{nn}}$).

---

## 2. Architecture de la chaîne évaluée

Le pipeline expérimental enchaîne quatre étapes séquentielles instrumentées en temps et en puissance :

1. **Prétraitement multi-échelle :** à partir de la séquence source (`YUV 4:2:0 10-bit`, $10\text{ fps}$, $16$ trames, $768\times 432$), application optionnelle d'un sous-échantillonnage temporel (`skip 1` $\rightarrow 8$ trames à $5\text{ fps}$) et/ou spatial ($384\times 216$).
2. **Encodage VCMRS / VTM (`codec=vcmrs`, `descriptor_mode=generate`) :** génération du flux binaire compressé (`.bin`), mesure du débit et de l'énergie d'encodage ($E_{\text{enc}}$).
3. **Décodage VCMRS / VTM et reconstruction :** décodage du bitstream et conversion `YUV` $\rightarrow$ `PNG` (`RGB 8-bit`), mesure de l'énergie de décodage ($E_{\text{dec}}$).
4. **Tâche machine (`Faster R-CNN` `ResNeXt-101-32x8d-FPN` sur CPU) :** inférence sur les trames reconstruites, calcul du score **COCO AP** et mesure de l'énergie d'inférence ($E_{\text{nn}}$).

---

## 3. Arborescence du dépôt

* **`README.md`** : documentation générale, protocole métrologique et guide de reproductibilité.
* **`requirements.txt`** : dépendances Python figées (`pip list --format=freeze`).
* **`config/`** : paramètres et commandes d'exécution :
  * `vcm_experiment_config.yaml` : constantes logicielles, facteurs contrôlés et paramètres HWiNFO.
  * `run_vcm_commands.sh` : commandes exactes Hydra / `VCM-RS v0.12` et pipeline de post-traitement.
  * `RA_inner.ini` & `AI_e2e.ini` : profils de configuration Random Access et All-Intra (`VCM-RS v0.12`).
* **`data/annotations/`** : annotations vérité-terrain au format COCO (`.json`).
* **`paper/VCM_EnergyMap.pdf`** : manuscrit complet de l'étude (17 pages).
* **`Resultats/`** : résultats bruts et agrégés (`.csv`, `.log`, figures et scripts dédiés par campagne) :
  * `sansComp/` : référence sans compression (`Bypass` / `codec=default`, $8$ trames `skip 1`, $768\times 432$).
  * `LD1/` à `LD4/` : Phase 1 — `LowDelay` pleine cadence ($16$ trames) et évaluation des presets (`medium`, `slow`).
  * `LD_skip_1/` à `LD_skip_3/` : `LowDelay` sous-échantillonné temporellement (`skip 1`, $8$ trames, $768\times 432$).
  * `LD_resol_1/` à `LD_resol_3/` : `LowDelay` demi-résolution spatiale ($384\times 216$, `skip 1`).
  * `RA_skip_1/` & `RA_resol_1/` : `RandomAccess` (`RA_inner.ini`) pleine et demi-résolution.
  * `AI_skip_1/` & `AI_resol_1/` : `AllIntra` (`AI_e2e.ini`) pleine et demi-résolution.
* **`scripts/`** : les 13 scripts Python de préparation, métrologie énergétique et visualisation :
  * `make_skip1_yuv.py` : sous-échantillonnage temporel des séquences YUV (`skip 1` : $16 \rightarrow 8$ trames).
  * `make_skip1_dataset.py` : adaptation et filtrage des annotations COCO pour le mode `skip 1`.
  * `make_half_resolution_yuv.py` : sous-échantillonnage spatial des séquences YUV ($768\times 432 \rightarrow 384\times 216$).
  * `create_half_resolution_datasets.py` : mise à l'échelle des boîtes englobantes COCO à demi-résolution.
  * `extract_accuracy_results.py` : extraction des scores de précision COCO AP depuis les sorties d'évaluation.
  * `compute_component_energy.py` : recalage horaire ($-1\text{ h}$) et intégration trapézoïdale HWiNFO par composant.
  * `combine_energy_summaries.py` : fusion des résumés énergétiques multi-runs et multi-séquences.
  * `create_final_component_results.py` : consolidation des tableaux finaux (débit, AP, temps, énergie par image).
  * `plot_accuracy_vs_bitrate.py` : génération des courbes débit–précision (COCO AP vs kbps).
  * `plot_accuracy_vs_energy_per_image.py` : génération des courbes énergie–précision (J/image vs COCO AP).
  * `plot_energy_decomposition.py` : histogrammes empilés de décomposition énergétique (`enc` / `dec` / `nn`).
  * `plot_time_decomposition.py` : histogrammes empilés de décomposition temporelle (`enc` / `dec` / `nn`).
  * `plot_power_profile.py` : tracés des profils temporels de puissance CPU HWiNFO (W).

---

## 4. Plateforme matérielle et environnement logiciel

Toutes les campagnes expérimentales ont été exécutées sur la plateforme suivante :

| Composant | Spécification exacte |
| :--- | :--- |
| **Processeur (CPU)** | Intel(R) Core(TM) i7-8650U |
| **Mémoire vive (RAM)** | 32 Go |
| **Système d'exploitation** | Windows + WSL (version `3.0.1.0`, environnement Linux Ubuntu) |
| **Environnement Python** | Python `3.10.22` (environnement virtuel `.venv-vcm`) |
| **Chaîne VCM & Codec** | `CompressAI-Vision` (orchestration Hydra) + `VCM-RS v0.12` (codec interne `VTM`) |
| **Modèle de détection** | `Faster R-CNN` (`faster_rcnn_X_101_32x8d_FPN_3x` exécuté sur CPU) |
| **Instrumentation énergie** | `HWiNFO` (capteur `CPU Package Power [W]`, journal `cpu_power_log.csv`) |

---

## 5. Protocole expérimental et métrologie énergétique

### 5.1 Plan d'expérience (66 exécutions au total)
* **Corpus vidéo :** 3 séquences (`video_1`, `video_2`, `video_3`) de $1{,}6\text{ s}$ à $10\text{ fps}$ ($16$ trames sources au format YUV 4:2:0 10-bit).
* **Référence sans compression (`Bypass` / `codec=default`) :** 3 exécutions ($8$ trames `skip 1` à $768\times 432$, inférence directe sans encodage ni décodage VTM).
* **Phase 1 — Validation de l'échantillonnage temporel et des presets :** configuration `LowDelay` par défaut, résolution $768\times 432$, comparaison entre $16$ trames ($10\text{ fps}$) et $8$ trames (`skip 1`, $5\text{ fps}$) pour $\text{QP} \in \{22, 32, 42\}$ ($18$ exécutions), complétée par l'évaluation des presets encodeur (`medium`, `slow`).
* **Phase 2 — Grille multiparamètre en mode `skip 1` ($5\text{ fps}$) :** croisement de $3$ structures de codage (`LowDelay`, `RandomAccess` via `RA_inner.ini` avec `intra_period=16`, `AllIntra` via `AI_e2e.ini` avec `intra_period=1`) $\times$ $2$ résolutions ($768\times 432$ et $384\times 216$) $\times$ $3$ niveaux de quantification ($\text{QP} \in \{22, 32, 42\}$) sur les $3$ séquences ($21$ points de fonctionnement distincts, soit $63$ exécutions compressées).

### 5.2 Mesure et recalage énergétique (HWiNFO / WSL)
1. **Traçage par processus :** chaque exécution exporte les horodatages précis de début et de fin de chaque étape (`encode`, `decode`, `nn_task`) dans le fichier désigné par la variable d'environnement `VCM_ENERGY_CSV`.
2. **Acquisition matérielle :** enregistrement continu de la puissance instantanée `CPU Package Power [W]` via **HWiNFO** côté Windows (`cpu_power_log.csv`).
3. **Recalage temporel Windows / WSL et intégration :** le script `scripts/compute_component_energy.py` applique une correction horaire de **$-1\text{ heure}$** pour aligner l'horloge WSL sur les relevés Windows HWiNFO, soustrait la puissance statique de repos (`--idle 1.80` W, puissance plancher mesurée à $1{,}74\text{ W}$) et intègre la puissance nette par la **méthode des trapèzes**.

---

## 6. Guide de reproductibilité (de l'installation à l'extraction des résultats)

### 6.1 Étape 1 : Clonage des dépôts et installation de l'environnement
Clonez le moteur d'évaluation **`CompressAI-Vision`** ainsi que ce dépôt **`VCM-EnergyMap`**, puis configurez l'environnement virtuel Python `3.10.22` avec `detectron2` et `VCM-RS v0.12` :

```bash
# 1. Cloner CompressAI-Vision (pipeline VCMRS) et VCM-EnergyMap (scripts, configs, résultats)
git clone [https://github.com/InterDigitalInc/CompressAI-Vision.git](https://github.com/InterDigitalInc/CompressAI-Vision.git)
git clone [https://github.com/moncefsaih/VCM-EnergyMap--caracterisation-energetique.git](https://github.com/moncefsaih/VCM-EnergyMap--caracterisation-energetique.git) VCM-EnergyMap

# 2. Créer et activer l'environnement virtuel Python 3.10
python3.10 -m venv .venv-vcm
source .venv-vcm/bin/activate
pip install --upgrade pip

# 3. Installer les dépendances figées et le package CompressAI-Vision
pip install -r VCM-EnergyMap/requirements.txt
pip install -e CompressAI-Vision
```
*(Assurez-vous également que `detectron2` et les binaires `VTM` / `VCM-RS v0.12` sont compilés et référencés dans les chemins de configuration `codec.codec_paths`.)*

### 6.2 Étape 2 : Création et préparation des jeux de données
Placez les 3 séquences sources (`video_1`, `video_2`, `video_3` en `YUV 4:2:0 10-bit`, $16$ trames, $768\times 432$) et leurs annotations COCO de référence dans `CompressAI-Vision/data/testF/`, puis générez les variantes temporelles (`skip 1`) et spatiales (`384×216`) :

```bash
cd CompressAI-Vision

# 1. Sous-échantillonnage temporel (skip 1 : 16 -> 8 trames à 5 fps)
python ../VCM-EnergyMap/scripts/make_skip1_yuv.py
python ../VCM-EnergyMap/scripts/make_skip1_dataset.py

# 2. Sous-échantillonnage spatial (demi-résolution : 768x432 -> 384x216)
python ../VCM-EnergyMap/scripts/make_half_resolution_yuv.py
python ../VCM-EnergyMap/scripts/create_half_resolution_datasets.py
```

### 6.3 Étape 3 : Lancement des traitements VCMRS / VTM et relevé HWiNFO
Démarrez la journalisation **HWiNFO** (`CPU Package Power [W]`) côté Windows avant de lancer chaque campagne sous WSL via `compressai-remote-inference` (Hydra). L'ensemble des commandes exactes (référence sans compression, `LowDelay`, `skip 1`, presets `medium`/`slow`, demi-résolution, `RA_inner` et `AI_e2e`) est disponible dans [`config/run_vcm_commands.sh`](config/run_vcm_commands.sh).

* **Référence sans compression (`Bypass` / `codec=default`, `skip 1`, $768\times 432$) :**
```bash
export VCM_ENERGY_CSV=energy_results_video_1_skip1_uncmp_process_run.csv
export VCM_SEQUENCE=video_1_skip1
export VCM_QP=uncmp

HYDRA_FULL_ERROR=1 \
compressai-remote-inference \
  --config-name eval_remote_inference_example \
  codec=default \
  misc.device.nn_parts=cpu \
  ++evaluator.overwrite_results=True \
  codec.experiment=_video_1_skip1 \
  dataset.config.root=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_1_skip1 \
  dataset.config.dataset_name=video_1_skip1 \
  dataset.config.annotation_file=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_1_skip1/annotations.json \
  2>&1 | tee logs/video_1_skip1_uncmp_run1.log
```

* **Compression `LowDelay` (pleine cadence $16$ trames, `skip 1`, presets `medium`/`slow` ou demi-résolution) :**
```bash
export VCM_ENERGY_CSV=energy_results_video_1_qp22_skip1_half_process_run.csv
export VCM_SEQUENCE=video_1_skip1_half
export VCM_QP=22

HYDRA_FULL_ERROR=1 \
compressai-remote-inference \
  --config-name eval_remote_inference_example \
  codec=vcmrs \
  ++codec.device=cpu \
  misc.device.nn_parts=cpu \
  ++codec.encoder_config.descriptor_mode=generate \
  ++codec.encoder_config.descriptor_overwrite=True \
  ++evaluator.overwrite_results=True \
  codec.experiment=_video_1_qp22_skip1_half \
  ++codec.encoder_config.qp=22 \
  ++codec.encoder_config.preset=slow \
  dataset.config.root=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_1_skip1_half \
  dataset.config.dataset_name=video_1_skip1_half \
  dataset.config.annotation_file=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_1_skip1_half/annotations.json \
  2>&1 | tee logs/video_1_qp22_skip1_half_run10.log
```

* **Compression `RandomAccess` (`RA_inner.ini`, `intra_period=16`) :**
```bash
export VCM_ENERGY_CSV=energy_results_video_1_skip1_half_qp22_RA_inner_process_run.csv
export VCM_SEQUENCE=video_1_skip1_half
export VCM_QP=22

HYDRA_FULL_ERROR=1 \
compressai-remote-inference \
  --config-name eval_remote_inference_example \
  codec=vcmrs \
  ++codec.device=cpu \
  misc.device.nn_parts=cpu \
  codec.codec_paths.cfg_file=/home/mounssif/tools/VCM-RS-v0.12/VCM-RS-v0.12/Scripts/RA_inner.ini \
  codec.encoder_config.config=RA_inner \
  codec.encoder_config.intra_period=16 \
  ++codec.encoder_config.descriptor_mode=generate \
  ++codec.encoder_config.descriptor_overwrite=True \
  ++evaluator.overwrite_results=True \
  codec.experiment=_video_1_skip1_half_qp22_RA_inner \
  ++codec.encoder_config.qp=22 \
  dataset.config.root=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_1_skip1_half \
  dataset.config.dataset_name=video_1_skip1_half \
  dataset.config.annotation_file=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_1_skip1_half/annotations.json \
  2>&1 | tee logs/video_1_skip1_half_qp22_RA_inner_run1.log
```

* **Compression `AllIntra` (`AI_e2e.ini`, `intra_period=1`) :**
```bash
export VCM_ENERGY_CSV=energy_results_video_3_half_qp42_skip1_AI_e2e_process_run.csv
export VCM_SEQUENCE=video_3_skip1_half
export VCM_QP=42

HYDRA_FULL_ERROR=1 \
compressai-remote-inference \
  --config-name eval_remote_inference_example \
  codec=vcmrs \
  ++codec.device=cpu \
  misc.device.nn_parts=cpu \
  codec.codec_paths.cfg_file=/home/mounssif/tools/VCM-RS-v0.12/VCM-RS-v0.12/Scripts/AI_e2e.ini \
  codec.encoder_config.config=AI_e2e \
  codec.encoder_config.intra_period=1 \
  ++codec.encoder_config.descriptor_mode=generate \
  ++codec.encoder_config.descriptor_overwrite=True \
  ++evaluator.overwrite_results=True \
  codec.experiment=_video_3_half_qp42_skip1_AI_e2e \
  ++codec.encoder_config.qp=42 \
  dataset.config.root=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_3_skip1_half \
  dataset.config.dataset_name=video_3_skip1_half \
  dataset.config.annotation_file=/mnt/c/SDA/M3/TDM/projets-vcm/CompressAI-Vision/data/testF/video_3_skip1_half/annotations.json \
  2>&1 | tee logs/video_3_half_qp42_skip1_AI_e2e_run2.log
```

### 6.4 Étape 4 : Extraction des résultats et génération des figures
Une fois le journal `cpu_power_log.csv` exporté depuis HWiNFO, exécutez le pipeline d'extraction de précision, d'intégration énergétique et de tracé des courbes :

```bash
# 1. Extraire les métriques de précision COCO AP depuis les sorties d'évaluation
python ../VCM-EnergyMap/scripts/extract_accuracy_results.py

# 2. Calculer l'énergie par composant (recalage horaire -1 h + intégration trapézoïdale)
for seq in video_1 video_2 video_3; do
  for qp in 22 32 42; do
    python ../VCM-EnergyMap/scripts/compute_component_energy.py \
      --process energy_results_${seq}_skip1_half_qp${qp}_RA_inner_process_run.csv \
      --hwinfo cpu_power_log_${seq}_qp${qp}_run.csv \
      --output energy_results_${seq}_qp${qp}_energy_run.csv \
      --summary energy_results_${seq}_qp${qp}_energy_summary_run.csv \
      --date 2026-12-5 \
      --idle 1.80
  done
done

# 3. Consolider les tableaux CSV finaux et tracer les figures de l'article
python ../VCM-EnergyMap/scripts/combine_energy_summaries.py
python ../VCM-EnergyMap/scripts/create_final_component_results.py
python ../VCM-EnergyMap/scripts/plot_accuracy_vs_bitrate.py
python ../VCM-EnergyMap/scripts/plot_accuracy_vs_energy_per_image.py
python ../VCM-EnergyMap/scripts/plot_energy_decomposition.py
python ../VCM-EnergyMap/scripts/plot_time_decomposition.py
python ../VCM-EnergyMap/scripts/plot_power_profile.py
```

---

## 7. Synthèse des principaux résultats

* **Prépondérance de l'inférence neuronale :** sur CPU (`Intel Core i7-8650U`), l'étape de détection (`Faster R-CNN` ResNeXt-101-32x8d) représente la fraction majoritaire de l'énergie totale de la chaîne, devant l'encodage VTM et le décodage VTM.
* **Efficacité du sous-échantillonnage temporel (`skip 1`) :** le passage de $16$ à $8$ trames ($5\text{ fps}$) divise quasiment par deux le coût énergétique global (encodage, décodage et inférence) tout en maintenant une précision **COCO AP** quasi identique à la pleine cadence.
* **Impact conjoint du QP et de la résolution :** l'augmentation du `QP` ($22 \rightarrow 42$) réduit fortement le débit binaire et le temps d'encodage VTM, tandis que la réduction spatiale ($768\times 432 \rightarrow 384\times 216$) abaisse drastiquement l'énergie d'encodage et d'inférence au prix d'une baisse mesurable de la précision sur les petits objets.

---

## 8. Manuscrit et citation

Le manuscrit complet détaillant l'état de l'art, la formulation mathématique, les courbes débit–précision–énergie et l'analyse des compromis est disponible dans [`paper/VCM_EnergyMap.pdf`](paper/VCM_EnergyMap.pdf).

```bibtex
@techreport{saih_bahloul2026vcmenergymap,
  author      = {Saih, Bahloul},
  title       = {Caract{\'e}risation {\'e}nerg{\'e}tique et analyse multi-crit{\`e}res (d{\'e}bit--pr{\'e}cision--{\'e}nergie) d'une cha{\^i}ne Video Coding for Machines sous VCMRS/VTM},
  institution = {Master M3 TDM},
  year        = {2026},
  url         = {[https://github.com/moncefsaih/VCM-EnergyMap--caracterisation-energetique](https://github.com/moncefsaih/VCM-EnergyMap--caracterisation-energetique)}
}
```