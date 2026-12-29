"""Evaluate the verified 144 floor-area allocations with the V7 building library."""
import numpy as np
import pandas as pd
from benchmarks import MATRIX, TABLES, compare, configuration_rates, weights
from stock_inputs import MODEL, PATHWAYS


def collect_weights():
    """Package verified NFA columns from the original stock runs, including precision retries."""
    status = pd.read_csv(TABLES / "matrix_status.csv").set_index("Szenario_ID")
    inputs = pd.read_csv(TABLES / "matrix_inputs.csv", sep=";").set_index("ID")
    columns = {}
    for case, target in inputs.Ziel_NGF_m2.items():
        folder = MODEL / "results/szenarienlaeufe/matrix/precision_retry/szenarien" / case
        if not (folder / "Verteilung.csv").exists():
            folder = MODEL / "results/szenarien" / case
        run = pd.read_csv(folder / "Kennwerte.csv", sep=";", nrows=1)
        if (status.at[case, "Rekonstruktionsstatus"] != "MACHBAR" or
                run.Zustand_ID.item() != status.at[case, "Zustand_ID"]):
            raise ValueError(f"Unverified stock {case}")
        w = weights(case)
        np.testing.assert_allclose(w.sum(), target, rtol=0, atol=1)
        columns[case] = w
    frame = pd.concat(columns, axis=1).fillna(0)
    frame.to_parquet(TABLES / "matrix_nfa.parquet", compression="zstd")
    return frame


def stock_areas():
    """Columns are stock scenarios, rows are configuration keys, entries are m² NFA."""
    matrix = pd.read_parquet(TABLES / "matrix_nfa.parquet")
    paths = pd.concat({case: weights(case) for case in PATHWAYS}, axis=1)
    return pd.concat([paths, matrix], axis=1).fillna(0)


def analyse(areas):
    sim = configuration_rates().loc[areas.index]
    # Same end-use and carrier boundaries as the stock model's Kennwerte.csv.
    uses = pd.DataFrame(dict(user=sim.EUI_plugAuxLight, heating=sim.EUIh_el, cooling=sim.EUIc_el,
                             dhw=sim.EUIdhw_el, ventilation=sim.EUIv_el, electricity=sim.demand))
    np.testing.assert_allclose(uses.iloc[:, :5].sum(axis=1), uses.electricity, atol=1e-8)
    uses["final"] = sim.demand + sim.EUI_district_heating + sim.EUI_natural_gas + sim.EUI_biomass + sim.EUI_other
    totals = (areas.T @ uses / 1e9).rename_axis("scenario")
    paths = pd.read_csv(TABLES / "stock_v7.csv", index_col="scenario").loc[list(PATHWAYS)]
    np.testing.assert_allclose(totals.loc[paths.index, "final"], paths.final_TWh_a)
    np.testing.assert_allclose(totals.loc[paths.index, "electricity"], paths.electricity_TWh_a)

    frame = pd.DataFrame({"demand_TWh": totals.electricity, "rooftop_TWh": areas.T @ sim.PV_total / 1e9})
    frame["balance_TWh"] = frame.rooftop_TWh - frame.demand_TWh
    frame["family"] = np.where(frame.index.isin(PATHWAYS), "National pathway", MATRIX)
    ids = frame.index[frame.family.eq(MATRIX)]
    fields = ["area", "demolition", "untreated", "envelope", "supply", "pv"]
    frame.loc[ids, fields] = [key.split("_")[1:] for key in ids]
    frame["library"] = "V7"
    ledger = frame.rename_axis("scenario").reset_index()
    matrix = ledger[ledger.family.eq(MATRIX)]
    pairs = paired_changes(matrix, fields)
    ledger.to_csv(TABLES / "electricity_ledger.csv", index=False)
    pairs.to_csv(TABLES / "matrix_paired_contrasts.csv", index=False)
    comparison = compare(ledger)
    comparison.to_csv(TABLES / "electricity_benchmarks.csv", index=False)
    return ledger, totals, comparison


def paired_changes(matrix, factors):
    """Match stocks on the five unchanged factors."""
    contrasts = []
    for factor, base, alternative in [
        ("area","NGRP","UBA"), ("demolition","A020","A005"), ("untreated","U06","U00"),
        ("envelope","S55","S82"), ("supply","V1","V2"), ("pv","P00","P15"), ("pv","P00","P30")
    ]:
        keys = [k for k in factors if k != factor]
        paired = matrix[matrix[factor].eq(alternative)].merge(matrix[matrix[factor].eq(base)],on=keys,
                                                                suffixes=("_alt","_base"),validate="one_to_one")
        for record in paired.to_dict("records"):
            contrasts.append(dict(factor=factor, base=record["scenario_base"], alternative=record["scenario_alt"],
                                  **{measure:record[measure+"_alt"]-record[measure+"_base"]
                                     for measure in ["demand_TWh","rooftop_TWh","balance_TWh"]}))
    return pd.DataFrame(contrasts)


if __name__ == "__main__":
    analyse(stock_areas())
