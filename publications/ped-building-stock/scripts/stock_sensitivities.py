"""Annual V7 stock balances from the five saved runs, independent of flow reconstruction."""
import numpy as np
import pandas as pd
from stock_inputs import BASE, TARGET, PATHWAYS, MODEL, PAPER, SIMULATION


def export():
    columns = ["scenario_name", "PEI_saldo_project", "PV_total", "EUI_el_total",
               "EUIev_el", "NFA_total", "PV_kWp", "PV_module_area", "EUI_plugAuxLight"]
    sim = pd.read_parquet(SIMULATION, columns=columns).set_index("scenario_name", verify_integrity=True)
    demand = sim.EUI_el_total - sim.EUIev_el
    balance = sim.PV_total - demand
    primary = sim.PEI_saldo_project
    records, geometry = [], []
    for case, label in {BASE: "2024", **PATHWAYS}.items():
        folder = MODEL / "results/szenarien" / case
        stock = pd.read_csv(folder / "Verteilung.csv", sep=";").set_index("Archetype", verify_integrity=True)
        area = stock.NGF_m2.reindex(sim.index)
        if len(area) != len(stock) or area.isna().any():
            raise ValueError(f"Unmatched configuration keys in {case}")
        energy = pd.read_csv(folder / "Kennwerte.csv", sep=";")
        energy = energy.loc[(energy.Bereich == "Gesamt") & (energy.Einheit == "GWh/a") & (energy.Status == "OK")]

        def twh(indicator, category=None):
            selected = energy.loc[energy.Kennwert == indicator]
            if category is not None:
                selected = selected.loc[selected.Kategorie == category]
            return selected.Wert.item() / 1000

        power = twh("Strom-Bruttobedarf ohne Mobilität")
        pv = twh("PV-Erzeugung")
        np.testing.assert_allclose([power, pv], [area @ demand / 1e9, area @ sim.PV_total / 1e9])
        contribution = area * balance / 1e9
        split = pd.DataFrame({"surplus": contribution.clip(lower=0), "deficit": contribution.clip(upper=0)})
        if case in (BASE, TARGET):
            grouped = split.groupby(stock.geometry).sum()
            geometry.append(grouped.assign(year=stock.Jahr.iloc[0]).reset_index())
        records.append(dict(
            scenario=case, pathway=label, state_id=energy.Zustand_ID.unique().item(),
            nfa_million_m2=area.sum()/1e6, occupied=(area > 0).sum(), configurations=len(area),
            final_TWh_a=twh("Endenergie", "SUMME ohne Umgebungswärme"),
            electricity_TWh_a=power, district_heat_TWh_a=twh("Endenergie", "Fernwärme"),
            gas_TWh_a=twh("Endenergie", "Erdgas"), biomass_TWh_a=twh("Endenergie", "Biomasse"),
            oil_TWh_a=twh("Endenergie", "Heizöl"), pv_TWh_a=pv,
            user_TWh_a=area @ sim.EUI_plugAuxLight / 1e9,
            capacity_GWp=area @ (sim.PV_kWp / sim.NFA_total) / 1e6,
            modules_km2=area @ (sim.PV_module_area / sim.NFA_total) / 1e6,
            electricity_balance_TWh_a=contribution.sum(), surplus_TWh_a=split.surplus.sum(),
            deficit_TWh_a=split.deficit.sum(), primary_balance_TWh_a=area @ primary / 1e9,
            positive_electricity_area_pct=100*area[balance > 0].sum()/area.sum(),
            positive_primary_area_pct=100*area[primary > 0].sum()/area.sum(),
            both_pct=100*area[(balance > 0) & (primary > 0)].sum()/area.sum()))
    tables = PAPER / "results/tables"
    totals = pd.DataFrame(records)
    totals.to_csv(tables / "stock_v7.csv", index=False)
    pd.concat(geometry).to_csv(tables / "electricity_by_geometry.csv", index=False)
    return totals


def compare_libraries():
    """Paired differences at fixed main-pathway weights for the supplement."""
    folder = MODEL / "results/szenarien" / TARGET
    stock = pd.read_csv(folder / "Verteilung.csv", sep=";").set_index("Archetype")
    changes = {}
    for version, path in [(5, SIMULATION.with_name("scenarios_v5.parquet")), (7, SIMULATION)]:
        keys = ["scenario_name", "EUI_el_total", "EUIev_el", "EUI_plugAuxLight", "UED_dhw"]
        data = pd.read_parquet(path, columns=keys).set_index("scenario_name", verify_integrity=True)
        changes[version] = pd.DataFrame({
            "electricity": data.EUI_el_total - data.EUIev_el,
            "user": data.EUI_plugAuxLight, "dhw": data.UED_dhw,
        }).loc[stock.index]
    delta = changes[7] - changes[5]
    by_type = delta.groupby(stock.geometry).median().add_suffix("_median_delta_kWh_m2")
    by_type["area_million_m2"] = stock.NGF_m2.groupby(stock.geometry).sum()/1e6
    by_type["electricity_delta_TWh"] = (delta.electricity * stock.NGF_m2).groupby(stock.geometry).sum()/1e9
    by_type.to_csv(PAPER / "results/tables/profile_effects_v5_v7.csv")
    return by_type


if __name__ == "__main__":
    print(export().drop(columns="state_id").round(3).to_string(index=False))
