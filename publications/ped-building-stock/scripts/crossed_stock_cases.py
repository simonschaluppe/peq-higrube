"""Run the two crossed area/envelope cases with notebook 04's batch engine."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import pandas as pd
from stock_inputs import TARGET, EFFICIENCY

paper = Path(__file__).resolve().parents[1]
model = paper.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
sys.path.insert(0, str(model / "modell"))
import szenariolauf as sl

project = sl.gs.lade_projekt(model)
table = pd.read_excel(model / "config/szenarien.xlsx").set_index("ID")
ref = table.loc[TARGET]
eff = table.loc[EFFICIENCY]
cross = pd.DataFrame([ref.copy(),ref.copy()], index=["Paper_2040_AreaOnly_v7","Paper_2040_EnvelopeOnly_v7"])
area = ["Ziel_NGF_m2","Neubau_Wert","Abriss_Wert"]
quality = list(table.filter(regex="^Qualitaet_").columns)
cross.loc[cross.index[0],area] = eff[area]
cross.loc[cross.index[1],quality] = eff[quality]
cross["Beschreibung"] = ["Reduced stock growth; reference envelope targets","Reference stock growth; enhanced envelope targets"]
cross.index.name = "ID"
if "--export-only" not in sys.argv:
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "crossed.xlsx"
        cross.to_excel(path, sheet_name="Szenarien")
        project["konfiguration"]["szenario_tabelle"] = path
        run = sl.szenarienlauf(project,szenarien=list(cross.index),energie=True,ersetzen=False)
        print(run["status"].to_string(index=False))
    
# Read the validated reconstructions and the same final-energy boundary for all four cells.
import json
cases = [(ref.name, "Reference", "Reference"),
         (cross.index[0], "Reduced", "Reference"),
         (cross.index[1], "Reference", "Enhanced"),
         (eff.name, "Reduced", "Enhanced")]
records = []
for case, growth, envelope in cases:
    folder = model / "results/flaechenstroeme" / f"{ref.Basis}__{case}"
    protocol = json.loads((folder/"flussprotokoll.json").read_text(encoding="utf-8-sig"))
    assert protocol["status"] == "MACHBAR"
    data = pd.read_csv(model/"results/szenarien"/case/"Kennwerte.csv", sep=";")
    energy = data.loc[(data.Bereich=="Gesamt") & (data.Kennwert=="Endenergie") &
                      (data.Kategorie=="SUMME ohne Umgebungswärme") & (data.Einheit=="GWh/a")]
    assert energy.Status.item()=="OK"
    records.append(dict(scenario=case, growth=growth, envelope=envelope,
                        final_TWh_a=energy.Wert.item()/1000, feasibility=protocol["status"]))
pd.DataFrame(records).to_csv(paper/"results/tables/crossed_stock_cases_v7.csv", index=False)
