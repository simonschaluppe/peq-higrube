"""Export the paper sensitivities after notebook 04 and the reference flow run."""
from pathlib import Path
import json

import pandas as pd

PAPER = Path(__file__).resolve().parents[1]
MODEL = PAPER.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
BASE = "Bestand_2024_v4_2red"
CASES = ["Transition_2040_v4_2_HighDH", "Paper_2040_Effizienz",
         "Paper_2040_Fernwaerme", "Paper_2040_Elektrifizierung"]


def export():
    config = pd.read_excel(MODEL / "config/szenarien.xlsx").set_index("ID")
    simulated = pd.read_parquet(MODEL / "data/simulation/scenarios_v4.parquet",
                                columns=["scenario_name", "PEI_saldo_project", "PV_total", "EUI_el_total", "EUIev_el"]).set_index("scenario_name")
    records = []
    for case in CASES:
        folder = MODEL / "results/szenarien" / case
        flows = MODEL / "results/flaechenstroeme" / f"{BASE}__{case}"
        area = pd.read_csv(folder / "Verteilung.csv", sep=";").set_index("Archetype").NGF_m2
        pe = simulated.PEI_saldo_project.reindex(area.index)
        assert area.index.is_unique and pe.notna().all()
        electricity_balance = (simulated.PV_total - (simulated.EUI_el_total - simulated.EUIev_el)).reindex(area.index)
        assert electricity_balance.notna().all()
        rates = pd.read_csv(flows / "Massnahmenraten.csv", sep=";").set_index("Massnahme")
        energy = pd.read_csv(folder / "Kennwerte.csv", sep=";")
        energy = energy.loc[(energy.Bereich == "Gesamt") & (energy.Einheit == "GWh/a")]
        def twh(indicator, category=None):
            selected = energy.loc[energy.Kennwert == indicator]
            if category is not None:
                selected = selected.loc[selected.Kategorie == category]
            assert selected.Status.item() == "OK"
            return selected.Wert.item() / 1000
        row = config.loc[case]
        assert abs(area.sum() - row.Ziel_NGF_m2) < 1
        power = twh("Strom-Bruttobedarf ohne Mobilität")
        pv = twh("PV-Erzeugung")
        records.append(dict(
            scenario=case, state_id=json.loads((flows / "flussprotokoll.json").read_text(
                encoding="utf-8-sig"))["eingaben"]["B"]["zustand_id"],
            nfa_million_m2=area.sum()/1e6, new_million_m2=row.Neubau_Wert/1e6,
            demolished_million_m2=row.Abriss_Wert/1e6,
            renovated_million_m2=rates.loc["Thermische Sanierungsrate","Flaeche_m2"]/1e6,
            supply_switch_million_m2=rates.loc["Versorgungswechselrate","Flaeche_m2"]/1e6,
            switch_to_dh_million_m2=rates.loc["davon nach Fernwärme","Flaeche_m2"]/1e6,
            switch_to_hp_million_m2=rates.loc["davon nach Wärmepumpe","Flaeche_m2"]/1e6,
            hp_share=row.Versorgung_WP_gesamt, dh_share=row.Versorgung_DH, biomass_share=row.Versorgung_Bio,
            final_TWh_a=twh("Endenergie","SUMME ohne Umgebungswärme"),
            electricity_TWh_a=power, district_heat_TWh_a=twh("Endenergie","Fernwärme"),
            pv_TWh_a=pv, electricity_balance_TWh_a=pv-power,
            positive_electricity_area_pct=100*area[electricity_balance > 0].sum()/area.sum(),
            positive_primary_area_pct=100*area[pe > 0].sum()/area.sum(),
            primary_balance_TWh_a=(area*pe).sum()/1e9))
    table = pd.DataFrame(records)
    table.to_csv(PAPER / "results/tables/stock_sensitivities_2040.csv", index=False)
    print(table.drop(columns="state_id").round(2).to_string(index=False))


if __name__ == "__main__":
    export()
