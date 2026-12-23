"""Build the common electricity ledger and paper figures from validated model runs."""
from matrix_runs import paper, tables, model, runtime
import sys
import pandas as pd
from benchmarks import MAIN, compare

import paper_figures as plots


rows = pd.read_csv(tables / "matrix_inputs.csv", sep=";")
records = []
energy_details = []
def add(family, case, demand, generation, **meta):
    records.append(dict(family=family, scenario=case, demand_TWh=demand,
                        rooftop_TWh=generation, balance_TWh=generation-demand, **meta))

def energy(case, target_area=None, expected_state=None):
    retry = runtime / "precision_retry/szenarien" / case / "Kennwerte.csv"
    source = retry if retry.exists() else model / "results/szenarien" / case / "Kennwerte.csv"
    data = pd.read_csv(source, sep=";")
    if expected_state is not None:
        assert data.Zustand_ID.eq(expected_state).all(), f"State mismatch in {case}"
    if target_area is not None:
        floor_area = data.loc[data.Bereich.eq("Gesamt") & data.Kennwert.eq("NGF") & data.Gruppe.eq("Fläche") & data.Status.eq("OK"), "Wert"].item()
        assert abs(floor_area-target_area) <= 1, f"Floor-area mismatch in {case}"
    values = data.loc[data.Bereich.eq("Gesamt") & data.Einheit.eq("GWh/a") & data.Status.eq("OK")]
    if expected_state is not None:
        energy_details.append(values[["Szenario_ID","Zustand_ID","Kennwert","Kategorie","Wert","Einheit"]])
    return tuple(values.loc[values.Kennwert.eq(k), "Wert"].item()/1000
                 for k in ["Strom-Bruttobedarf ohne Mobilität", "PV-Erzeugung"])

main = pd.read_csv(tables / "stock_sensitivities_2040.csv")
for row in main.itertuples():
    add("National pathway", row.scenario, row.electricity_TWh_a, row.pv_TWh_a)
for case in ["Paper_2040_AreaOnly", "Paper_2040_EnvelopeOnly"]:
    add("Area/envelope contrast", case, *energy(case))
for row in pd.read_csv(tables / "pv_heat_sensitivity.csv").itertuples():
    name = f"{row.pathway} / {row.pv_path} / DH {row.dense_target_pct:g} / HP {row.house_target_pct:g}"
    add("Cohort PV and heat supply", name, row.demand_TWh, row.pv_TWh)
# Match the stored matrix to its own pathway and operating exports.
if rows.Basis.eq("Bestand_2024_v4_2red").all():
    target, flex_table = MAIN, tables / "heavy_newbuild_hp_flex_v4.csv"
else:
    from stock_inputs import BASE, TARGET, FLEX_TABLE
    if not rows.Basis.eq(BASE).all():
        raise ValueError("Matrix and configured stock use different starting states.")
    target, flex_table = TARGET, FLEX_TABLE
if target not in set(main.scenario):
    raise ValueError(f"Missing stock pathway {target}. Rebuild matching inputs before reporting.")
flex = pd.read_csv(flex_table).set_index("participation_pct")
ref = main.set_index("scenario").loc[target]
for participation, delta in (flex.EUI_el_total_GWh_a-flex.loc[0,"EUI_el_total_GWh_a"]).items():
    add("Heat-pump operation", f"Participation {participation:g}%", ref.electricity_TWh_a+delta/1000, ref.pv_TWh_a)
status = pd.concat([pd.read_csv(runtime / case / "outcome.csv") for case in rows.ID if (runtime / case / "outcome.csv").exists()])
if "--preview" not in sys.argv and set(status.Szenario_ID) != set(rows.ID):
    raise ValueError("Incomplete matrix. Use --preview for an explicitly partial local review.")
status["Hinweis"] = status.Hinweis.str.replace(str(model), "<model>", regex=False)
status.to_csv(tables / "matrix_status.csv", index=False)
targets = rows.set_index("ID").Ziel_NGF_m2
verified = status.loc[status.Rekonstruktionsstatus.eq("MACHBAR") & status.Status.ne("FEHLER")]
for case, state_id in verified[["Szenario_ID","Zustand_ID"]].itertuples(index=False,name=None):
    _, area, demolition, untreated, envelope, supply, pv = case.split("_")
    anchor_controls = (untreated, envelope, supply) == ("U06", "S55", "V1")
    anchor_setting = (area, demolition, pv) == ("NGRP", "A020", "P00")
    near_anchor = sum([untreated != "U06", envelope != "S55", supply != "V1"]) == 1
    tier = "Core 21" if anchor_controls or (anchor_setting and near_anchor) else "Extended 123"
    add("National matrix", case, *energy(case, targets[case], state_id), tier=tier, area=area, demolition=demolition,
        untreated=untreated, envelope=envelope, supply=supply, pv=pv)
pd.concat(energy_details).to_csv(tables / "matrix_annual_energy.csv.gz", index=False,
                                 compression={"method":"gzip","mtime":0})
ledger = pd.DataFrame(records)
assert not ledger.duplicated(["family","scenario"]).any()
ledger.to_csv(tables / "electricity_ledger.csv", index=False)
compare(ledger).to_csv(tables / "electricity_benchmarks.csv", index=False)
matrix = ledger.loc[ledger.family.eq("National matrix")]
print(matrix.groupby("pv")[["balance_TWh","demand_TWh","rooftop_TWh"]].agg(["min","max"]))
print(matrix[matrix.scenario.eq("T2040_NGRP_A020_U06_S55_V1_P00")].to_string(index=False))
 
# Matched contrasts fix every factor except the one in the first column.
factors = ["area", "demolition", "untreated", "envelope", "supply", "pv"]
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
pairs = pd.DataFrame(contrasts)
pairs.to_csv(tables / "matrix_paired_contrasts.csv",index=False)
if len(pairs):
    plots.matrix_grid(matrix)
    plots.contrasts(pairs)
