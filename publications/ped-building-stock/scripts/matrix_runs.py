"""Run each matrix row through notebook 04, with isolated caches and restartable results."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import sys
import pandas as pd

paper = Path(__file__).resolve().parents[1]
tables = paper / "results/tables"
model = paper.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
runtime = model / "results/szenarienlaeufe/matrix"
sys.path.insert(0, str(model / "modell"))

def run(case):
    import szenariolauf as sl
    project = sl.gs.lade_projekt(model)
    project["ergebnisse"]["szenarienlauf"] = runtime / case
    previous = runtime / case / "outcome.csv"
    if previous.exists():
        outcome = pd.read_csv(previous).iloc[0]
        if outcome.Rekonstruktionsstatus == "MACHBAR":
            return
        if "chenanteile summieren" in str(outcome.Hinweis):
            # Preserve the original endpoint. Recompute the exported state with full precision.
            project["ergebnisse"]["szenarien"] = runtime / "precision_retry" / "szenarien"
            project["ergebnisse"]["szenarien"].mkdir(parents=True, exist_ok=True)
            import shutil
            base = "Bestand_2024_v4_2red"
            if not (project["ergebnisse"]["szenarien"] / base).exists():
                shutil.copytree(model / "results/szenarien" / base,
                                project["ergebnisse"]["szenarien"] / base, dirs_exist_ok=True)
    project["konfiguration"]["szenario_tabelle"] = runtime / "inputs.xlsx"
    status = sl.szenarienlauf(project, szenarien=[case], energie=True)["status"]
    status.to_csv(runtime / case / "outcome.csv", index=False)
    print(case, status.iloc[0]["Rekonstruktionsstatus"], status.iloc[0]["Hinweis"], flush=True)

if __name__ == "__main__":
    for key in ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"]:
        os.environ[key] = "1"
    rows = pd.read_csv(tables / "matrix_inputs.csv", sep=";")
    assert rows.ID.nunique() == len(rows) == 144
    runtime.mkdir(exist_ok=True, parents=True)
    rows.to_excel(runtime / "inputs.xlsx", sheet_name="Szenarien", index=False)
    cases = sorted(rows.ID, key=lambda x: ("U06_S55_V1" not in x, "NGRP_A020" not in x))
    with ProcessPoolExecutor(5) as pool:
        list(pool.map(run, cases))
