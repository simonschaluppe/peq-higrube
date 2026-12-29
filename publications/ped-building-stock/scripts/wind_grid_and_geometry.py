"""Wind-signal bookkeeping for matched types and stock-weighted balances."""
from pathlib import Path
import paper_figures as plots
import numpy as np
import pandas as pd
from stock_inputs import BASE, TARGET, SIMULATION

paper = Path(__file__).resolve().parents[1]
model = paper.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
tables = paper / "results/tables"
figures = paper / "results/figures"
base = BASE
target = TARGET
parts = ["Grid_to_min","VRGrid_to_min","VRGrid_to_flex"]
total = "Grid_total_flexandnotflex"
metrics = parts + [total]
signals = ["FLEX_signal_name","flex_signal_ratio"]
sim = pd.read_parquet(SIMULATION,
                      columns=["scenario_name",*metrics,*signals]).set_index("scenario_name")
assert sim.index.is_unique and sim[metrics].notna().all().all()
np.testing.assert_allclose(sim[parts].sum(axis=1), sim[total], atol=1e-8)
assert sim.FLEX_signal_name.nunique()==1, "Expected one flexibility signal"
print("signal", sim.FLEX_signal_name.iloc[0])

new = pd.read_csv(model / f"results/flaechenstroeme/{base}__{target}/Neubau.csv",sep=";")
eligible = new.loc[new.post_energy.str.startswith("WP_") & new.post_mass.eq("schwer") & new.NGF_m2.gt(0)]
assert eligible.post_flex.eq("noFlex").all()
# Reconstruction keys trim the whitespace retained in some simulation weather labels.
def normalise(key):
    return "|".join(part.strip() for part in key.split("|"))
lookup = sim[metrics].copy()
lookup.index = lookup.index.map(normalise)
assert lookup.index.is_unique
area = eligible.groupby("Ziel_Typ").NGF_m2.sum()
ref = lookup.loc[area.index]
flex = lookup.loc[area.index.str.replace("|noFlex|","|Flex|",regex=False)].copy()
per_type = flex.copy()
per_type["eligible_NGF_m2"] = area.to_numpy()
def shares(frame):
    frame["minimum_signal_pct"] = 100*frame.VRGrid_to_min/frame[total]
    frame["flex_signal_pct"] = 100*frame.VRGrid_to_flex/frame[total]
    frame["signal_pct"] = frame.minimum_signal_pct + frame.flex_signal_pct
shares(per_type)
per_type.to_csv(tables/"wind_grid_types.csv",index_label="type")
flex.index = area.index
def weighted(frame):
    return frame.mul(area,axis=0).sum()/1e6
def stock(case):
    return pd.read_csv(model/f"results/szenarien/{case}/Verteilung.csv",sep=";").set_index("Archetype").NGF_m2
weights = stock(target)
assert (weights.index.isin(sim.index)).all()
base_grid = sim.loc[weights.index,metrics].mul(weights,axis=0).sum()/1e6
delta = weighted(flex)-weighted(ref)
records = []
for p in [0,.1,.2,.5]:
    records.append(dict(participation_pct=p*100,**(base_grid+p*delta).to_dict()))
sector = pd.DataFrame(records)
shares(sector)
sector.to_csv(tables/"wind_grid_sector.csv",index=False)
pool=weighted(flex)
print('flex cohort',pool.to_dict(),'signal fraction',sim.flex_signal_ratio.unique())
print(per_type[['flex_signal_pct','signal_pct']].agg(['min','max']))
print(sector.round(4).to_string(index=False))
plots.wind(per_type, sector)
