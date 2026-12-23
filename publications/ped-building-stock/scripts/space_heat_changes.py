"""Compare annual space-heating inputs for the four saved national pathways."""
from pathlib import Path
import paper_figures as plots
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
plots.space_heat(values.reset_index())
