"""Wind-signal bookkeeping for matched types and stock-weighted balances."""
from pathlib import Path
import matplotlib.pyplot as plt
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
                      columns=["scenario_name",*metrics,*signals,"PV_total","EUI_el_total","EUIev_el"]).set_index("scenario_name")
assert sim.index.is_unique and sim[metrics].notna().all().all()
np.testing.assert_allclose(sim[parts].sum(axis=1), sim[total], atol=1e-8)
assert sim.FLEX_signal_name.nunique()==1, "Expected one flexibility signal"
print("signal", sim.FLEX_signal_name.iloc[0])
net = sim.PV_total - (sim.EUI_el_total-sim.EUIev_el)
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
plt.rcParams.update({"svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False})
fig,(ax,bx)=plt.subplots(1,2,figsize=(11,4.2),layout="constrained")
ordered=per_type.sort_values("signal_pct")
x=np.arange(1,len(ordered)+1)
ax.stackplot(x,ordered.flex_signal_pct,ordered.minimum_signal_pct,100-ordered.signal_pct,
             colors=["#007669","#dab674","#d9e2e8"],labels=["Signal: flexible load","Signal: minimum load","Ordinary imports"])
ax.set(xlabel="Flexible configurations, ranked by signal share",ylabel="Share of annual grid imports (%)",xlim=(1,len(x)),ylim=(0,100))
ax.set_title("A   Individual heat-pump configurations",loc="left")
ax.legend(loc="upper left",fontsize=8)
xx=np.arange(len(sector))
bx.bar(xx,sector.flex_signal_pct,color="#007669")
bx.bar(xx,sector.minimum_signal_pct,bottom=sector.flex_signal_pct,color="#dab674")
for j,v in enumerate(sector.signal_pct):
    bx.annotate(f"{v:.2f}%",(j,v),xytext=(0,4),textcoords="offset points",ha="center")
bx.set(xticks=xx,xticklabels=["0%","10%","20%","50%"],xlabel="Eligible floor area participating",ylabel="Signal-attributed share of sector imports (%)",ylim=(0,sector.signal_pct.max()*1.25))
bx.set_title("B   Austrian building stock, 2040",loc="left")
fig.savefig(figures/"wind_grid_imports.svg")
plt.close(fig)

rows=[]
for case,year in [(base,2024),(target,2040)]:
    w=stock(case)
    contribution=net.loc[w.index]*w/1e9
    group=contribution.index.str.split("|").str[0]
    grouped=pd.DataFrame({"surplus":contribution.clip(lower=0),"deficit":contribution.clip(upper=0)}).groupby(group).sum()
    # Cross-check against the stock run's own annual electricity balance.
    kennwerte = pd.read_csv(model/f"results/szenarien/{case}/Kennwerte.csv",sep=";")
    kennwerte = kennwerte.loc[kennwerte.Bereich.eq("Gesamt") & kennwerte.Einheit.eq("GWh/a") & kennwerte.Status.eq("OK")]
    reported = (kennwerte.loc[kennwerte.Kennwert.eq("PV-Erzeugung"),"Wert"].item()
                - kennwerte.loc[kennwerte.Kennwert.eq("Strom-Bruttobedarf ohne Mobilität"),"Wert"].item())/1000
    assert abs(grouped.to_numpy().sum()-reported)<.06, (case, grouped.to_numpy().sum(), reported)
    grouped.index.name="geometry"
    rows.append(grouped.assign(year=year).reset_index())
balance=pd.concat(rows)
balance.to_csv(tables/"electricity_by_geometry.csv",index=False)
fig,axes=plt.subplots(1,2,figsize=(9,4),sharex=True,sharey=True,layout="constrained")
for ax,(year,g) in zip(axes,balance.groupby("year")):
    ax.barh(g.geometry,g.deficit,color="#a65728",label="Deficit")
    ax.barh(g.geometry,g.surplus,color="#007669",label="Surplus")
    ax.axvline(0,color="#394349",lw=.8)
    ax.set(title=str(year),xlabel="Annual electricity balance (TWh)")
axes[0].legend()
fig.savefig(figures/"electricity_by_geometry.svg")
plt.close(fig)
