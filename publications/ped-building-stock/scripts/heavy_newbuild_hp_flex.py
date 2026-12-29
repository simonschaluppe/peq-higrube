"""Allocate heating and cooling flexibility to heavy new-build heat-pump NFA."""
import pandas as pd
from stock_inputs import SIMULATION, FLEX_TABLE
from stock_sensitivities import new_build

new = new_build()
keys = ["geometry", "quality", "energy", "pv", "weather", "mass"]
eligible = new.loc[new.energy.str.startswith("WP_") & new.mass.eq("schwer") & new.NGF_m2.gt(0)]
assert eligible.flex.eq("noFlex").all()
area = eligible.groupby(keys).NGF_m2.sum()
metrics = ["QH", "EUIh_el", "QC", "EUIc_el", "EUIc_el_aux", "QC_flex_c", "QH_flex_c", "EUI_el_total"]
# Separate gross flexible supply from the net annual change in the paired runs.
metrics += ["PV_total_direct", "PV_total_flex", "PV_to_Eh_flex", "PV_to_Ec_flex",
            "VRGrid_to_min", "VRGrid_to_flex", "VRGrid_to_Eh_flex", "VRGrid_to_Ec_flex",
            "Grid_total_flexandnotflex", "QT_winter", "QV_winter", "QT_summer", "QV_summer"]
sim = pd.read_parquet(SIMULATION,
                      columns=["scenario_name", *metrics])
dims = ["geometry", "quality", "energy", "pv", "flex", "weather", "mass"]
sim[dims] = sim.scenario_name.str.split("|", expand=True).apply(lambda col: col.str.strip())
profiles = {}
for mode in ["noFlex", "Flex"]:
    matched = sim.loc[sim.flex.eq(mode)].set_index(keys)[metrics].reindex(area.index)
    assert matched.notna().all().all()
    profiles[mode] = matched
rows = []
for share in [0, 0.1, 0.2, 0.5]:
    weights = (1-share)*profiles["noFlex"] + share*profiles["Flex"]
    totals = weights.mul(area, axis=0).sum()/1e6
    rows.append({"participation_pct": 100*share, "eligible_NGF_m2": area.sum(),
                 "participating_NGF_m2": share*area.sum(),
                 **{f"{k}_GWh_a": v for k, v in totals.items()}})
result = pd.DataFrame(rows)
result["minimum_el_GWh_a"] = (result.EUI_el_total_GWh_a - result.PV_total_flex_GWh_a
                              - result.VRGrid_to_flex_GWh_a)
result.to_csv(FLEX_TABLE, index=False)
print(result[["participation_pct","EUI_el_total_GWh_a","minimum_el_GWh_a",
              "PV_total_flex_GWh_a","VRGrid_to_flex_GWh_a"]].round(3).to_string(index=False))
