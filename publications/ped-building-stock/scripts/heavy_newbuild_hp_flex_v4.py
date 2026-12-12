"""Allocate V4 heating and cooling flexibility to heavy new-build heat-pump NFA."""
from pathlib import Path
import pandas as pd

paper = Path(__file__).resolve().parents[1]
model = paper.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
pair = "Bestand_2024_v4_2red__Transition_2040_v4_2_HighDH"
new = pd.read_csv(model / "results/flaechenstroeme" / pair / "Neubau.csv", sep=";")
new = new.rename(columns=lambda c: c.removeprefix("post_"))
keys = ["geometry", "quality", "energy", "pv", "weather", "mass"]
eligible = new.loc[new.energy.str.startswith("WP_") & new.mass.eq("schwer") & new.NGF_m2.gt(0)]
assert eligible.flex.eq("noFlex").all()
area = eligible.groupby(keys).NGF_m2.sum()
metrics = ["QH", "EUIh_el", "QC", "EUIc_el", "EUIc_el_aux", "QC_flex_c", "QH_flex_c", "EUI_el_total"]
sim = pd.read_parquet(model / "data/simulation/scenarios_v4.parquet",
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
result.to_csv(paper / "results/tables/heavy_newbuild_hp_flex_v4.csv", index=False)
print(result.round(3).to_string(index=False))
