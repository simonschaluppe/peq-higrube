"""Compare annual space-heating inputs for the four saved national pathways."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from stock_inputs import TARGET

paper = Path(__file__).resolve().parents[1]
stocks = paper.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/results/szenarien"
cases = {TARGET:"Transition", "Paper_2040_Effizienz":"Efficiency",
         "Paper_2040_Fernwaerme":"District heating", "Paper_2040_Elektrifizierung":"Electrification"}
records = []
for case, label in cases.items():
    data = pd.read_csv(stocks / case / "Kennwerte.csv", sep=";")
    heat = data.loc[data.Bereich.eq("Gesamt") & data.Kennwert.eq("Endenergie Heizen") &
                    data.Status.eq("OK") & data.Einheit.eq("GWh/a")].set_index("Kategorie").Wert / 1000
    total = heat["SUMME ohne Umgebungswärme"]
    power = heat["Strom ohne Mobilität"]
    assert 0 <= power <= total
    records.append((label,total,power))
values = pd.DataFrame(records,columns=["pathway","space_heat_final_TWh","space_heat_electricity_TWh"]).set_index("pathway")
change = values.subtract(values.loc["Transition"])
pd.concat([values,change.add_prefix("change_")],axis=1).to_csv(paper/"results/tables/space_heat_changes.csv")
fig, ax = plt.subplots(figsize=(8,2.4),layout="constrained")
for offset,column,label,color in [(-.16,"space_heat_final_TWh","All delivered energy","#275779"),
                                    (.16,"space_heat_electricity_TWh","Electricity component","#ad610c")]:
    y = np.arange(3)+offset
    series = change[column].iloc[1:]
    ax.scatter(series,y,color=color,label=label,zorder=3)
    for x,pos in zip(series,y):
        ax.annotate(f"{x:+.1f}",(x,pos),xytext=(7,0),textcoords="offset points",va="center",fontsize=9)
ax.axvline(0,color="0.5",lw=.8)
ax.set_yticks(range(3),values.index[1:])
ax.invert_yaxis()
ax.set_xlim(change.min().min()-1,change.max().max()+2)
ax.legend(loc="lower center",bbox_to_anchor=(.5,1),ncol=2,frameon=False)
ax.set_xlabel("Change from Transition in annual space-heating energy (TWh/year)")
fig.savefig(paper/"results/figures/space_heat_changes.svg")
