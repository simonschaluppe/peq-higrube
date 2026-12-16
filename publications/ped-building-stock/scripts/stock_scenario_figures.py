"""Plot the notebook's national benchmarks and the four saved stock cases."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from stock_inputs import TARGET

PAPER = Path(__file__).resolve().parents[1]
MODEL = PAPER.parents[1] / "Berechnungen/gebaeudesektormodell"
FIGURES = PAPER / "results/figures"
cases = pd.read_csv(PAPER / "results/tables/stock_sensitivities_2040.csv").set_index("scenario")
cases = cases.loc[[TARGET, "Paper_2040_Effizienz",
                   "Paper_2040_Fernwaerme", "Paper_2040_Elektrifizierung"]]
labels = ["Model Transition", "Efficiency", "District heating", "Electrification"]
national = pd.read_csv(MODEL / "outputs/konsolidierung/szenarienvergleich.csv").set_index("Szenario")
assert np.isclose(national.loc["Bottom-up 2040", "Gebäudestrom"], cases.electricity_TWh_a.iloc[0])
national = national.loc[["transition_2040", "wem_2023", "wam_2023", "wem_2025", "wam_2025"]]
assert np.allclose(cases.pv_TWh_a-cases.electricity_TWh_a, cases.electricity_balance_TWh_a)
blue, teal, amber = "#275779", "#007669", "#AD610C"
plt.rcParams.update({"font.size": 10, "svg.fonttype": "none", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False})

def panel(ax, title, unit):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel(unit)
    ax.grid(axis="x", color="#dde3e5", linewidth=.7)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)

def save(fig, name):
    for extension in ["svg", "png"]:
        fig.savefig(FIGURES / f"{name}.{extension}", dpi=220, bbox_inches="tight")
    plt.close(fig)

fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.7), layout="constrained")
positions = [0,1,2,3,4,5.7,6.7,7.7,8.7]
for ax, title, benchmark, model, limits in zip(
        axes[:2], ["A   Building electricity", "B   Building final energy"],
        ["Gebäudestrom", "Endenergie Gebäude"], ["electricity_TWh_a", "final_TWh_a"],
        [(27,45),(60,119)]):
    panel(ax, title, "TWh per year")
    values = [*national[benchmark], *cases[model]]
    for j,(y,value) in enumerate(zip(positions,values)):
        ax.scatter(value,y,c=blue if j<5 else teal,marker="D" if j<5 else "o",s=34)
        ax.annotate(f"{value:.1f}",(value,y),xytext=(7,0),textcoords="offset points",va="center",fontsize=9)
    ax.axhline(4.85,color="#bac5c9",linewidth=.8)
    ax.set(ylim=(9.4,-.7),xlim=limits,yticks=positions)
    ax.set_yticklabels(["UBA Transition","WEM 2023","WAM 2023","WEM 2025","WAM 2025",*labels] if ax is axes[0] else [])
ax=axes[2]
panel(ax,"C   Building PV and demand","TWh per year")
for y,(_,row) in enumerate(cases.iterrows()):
    ax.plot([row.electricity_TWh_a,row.pv_TWh_a],[y,y],color="#75868a",lw=2)
    ax.scatter(row.electricity_TWh_a,y,c=teal,s=48,label="Demand" if y==0 else None)
    ax.scatter(row.pv_TWh_a,y,marker="|",s=190,linewidth=2.2,c=amber,label="PV" if y==0 else None)
    ax.text(43,y,f"{row.electricity_balance_TWh_a:+.2f}",va="center",ha="left",fontsize=9)
ax.text(43,-.65,"Net",fontsize=9)
ax.set(yticks=range(4),yticklabels=labels,ylim=(4,-1),xlim=(32,46.6),xticks=[32,35,38,41])
ax.legend(loc="lower left",frameon=False,ncol=2,fontsize=9)
save(fig,"stock_energy_balances")

fig,axes=plt.subplots(1,3,figsize=(11.2,3.3),sharey=True,layout="constrained")
for ax,title,metric in zip(axes,["A   New construction","B   Thermal renovation","C   Heat supply change"],
                           ["new_million_m2","renovated_million_m2","supply_switch_million_m2"]):
    panel(ax,title,"Million m² NFA")
    for y,value in enumerate(cases[metric]):
        ax.barh(y,value,height=.48,color=blue if y==0 else teal)
        ax.text(value+5,y,f"{value:.1f}",va="center",fontsize=9)
    ax.set(xlim=(0,435),xticks=[0,100,200,300,400],yticks=range(4),yticklabels=labels)
axes[0].invert_yaxis()
save(fig,"stock_transformation")
