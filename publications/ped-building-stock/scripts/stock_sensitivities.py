"""Annual V7 balances and optional flow reconstruction from saved states."""
import numpy as np
import pandas as pd
from stock_inputs import BASE, TARGET, PATHWAYS, MODEL, PAPER, SIMULATION


def primary_balance(sim, heating=1.72, dhw=1.72):
    """Adjust the exported balance per m². V5 and V7 both charge FW_erneu DHW at 0.33."""
    selected = sim.index.str.split("|").str[2] == "FW_erneu"
    adjustment = ((heating - 1.72) * sim.EUIh_district_heating
                  + (dhw - .33) * sim.EUIdhw_district_heating)
    return sim.PEI_saldo_project - adjustment.where(selected, 0)


def configuration_balances():
    """Use the model's reporting functions on in-memory copies with paper factors."""
    import sys
    import matplotlib.pyplot as plt
    from figure_style import library_style, save
    sys.path.insert(0, str(MODEL / "modell"))
    import gebaeudepool as gp

    def load(file):
        fields = gp.BILANZ_SPALTEN + list(gp.VERGLEICH_KENNWERTE)
        data = gp.lade_parquet(file, fields + ["EUIh_district_heating", "EUIdhw_district_heating"])
        data = data.set_index("scenario_name", verify_integrity=True)
        data["PEI_saldo_project"] = primary_balance(data)
        return data.reset_index()

    current = load(SIMULATION)
    bil = gp.bilanzdaten(current)
    categories = gp.bilanz_kategorien(bil)
    effects = gp.gepaarte_effekte(bil)
    minimum = gp.pv_mindestbelegung(bil)
    thresholds = pd.concat({
        group: gp.pv_mindestbelegung_tabelle(minimum, group).rename_axis(["kriterium", "auspraegung"])
        for group in ("huelle", "versorgung", "preset_recorded_geometry")}, names=["gruppierung"])
    pairs = gp.vergleich_paaren(load(SIMULATION.with_name("scenarios_v5.parquet")), current, "v5", "v7")
    comparison = gp.vergleich_kennwerte(pairs).set_index(["kennwert", "gruppierung", "auspraegung"])
    for name, table, fig in [
        ("energy_balances_by_archetype", categories, gp.abbildung_bilanzen(bil)),
        ("positive_energy_determinants", effects, gp.abbildung_einflussgroessen(bil)),
        ("positive_energy_shares", gp.anteil_matrizen(bil), None),
        ("pv_minimum_coverage", thresholds, None),
        ("energy_demand_and_pv_v5_v7", comparison, None),
    ]:
        gp.exportiere(PAPER / "results", tabelle=table, name=name, ersetzen=True)
        if fig is not None:
            size = (9.6, 8.0) if name == "positive_energy_determinants" else (10.4, 4.4)
            save(library_style(fig, size), name, png=True)
            plt.close(fig)
    return categories, effects


def export():
    columns = ["scenario_name", "PEI_saldo_project", "PV_total", "EUI_el_total",
               "EUIh_district_heating", "EUIdhw_district_heating", "EUIev_el", "NFA_total", "PV_kWp", "PV_module_area", "EUI_plugAuxLight"]
    sim = pd.read_parquet(SIMULATION, columns=columns).set_index("scenario_name", verify_integrity=True)
    demand = sim.EUI_el_total - sim.EUIev_el
    balance = sim.PV_total - demand
    primary = primary_balance(sim)
    records, geometry, attainment = [], [], []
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
            for criterion, mask in {
                "both": (balance > 0) & (primary > 0),
                "electricity_only": (balance > 0) & (primary <= 0),
                "primary_energy_only": (balance <= 0) & (primary > 0),
                "neither": (balance <= 0) & (primary <= 0),
            }.items():
                attainment.append(dict(year=stock.Jahr.iloc[0], criteria_met=criterion,
                    library_size=len(mask), configuration_count=mask.sum(), represented_nfa_m2=area[mask].sum(),
                    stock_nfa_m2=area.sum(), stock_nfa_pct=100*area[mask].sum()/area.sum()))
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
    pd.DataFrame(attainment).to_csv(tables / "annual_balance_attainment.csv", index=False)
    totals = pd.DataFrame(records)
    totals.to_csv(tables / "stock_v7.csv", index=False)
    pd.concat(geometry).to_csv(tables / "electricity_by_geometry.csv", index=False)
    return totals


def district_heat_accounting():
    """Reprice FW_erneu heat only. Keep all simulated energy flows and areas fixed."""
    fields = ["scenario_name", "PEI_saldo_project", "EUIh_district_heating", "EUIdhw_district_heating"]
    sim = pd.read_parquet(SIMULATION, columns=fields).set_index("scenario_name")
    rows = []
    for case, label in {BASE: "2024", **PATHWAYS}.items():
        file = MODEL / "results/szenarien" / case / "Verteilung.csv"
        area = pd.read_csv(file, sep=";").set_index("Archetype").NGF_m2.loc[sim.index]
        for basis, heating, dhw in [("paper", 1.72, 1.72), ("export", 1.72, .33), ("Vienna", .33, .33)]:
            net = primary_balance(sim, heating, dhw)
            rows.append(dict(pathway=label, basis=basis, space_factor=heating, dhw_factor=dhw,
                             primary_TWh_a=area.dot(net)/1e9,
                             positive_NFA_pct=100*area[net > 0].sum()/area.sum()))
    results = pd.DataFrame(rows)
    results.to_csv(PAPER / "results/tables/district_heat_factors_v7.csv", index=False)
    return results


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


def reconstruct():
    """Reconstruct saved V7 states in memory using the model's batch inputs."""
    import sys
    from stock_inputs import PAIR
    sys.path.insert(0, str(MODEL / "modell"))
    import gebaeudesektor as gs
    import flaechenstroeme as fs
    import bestandsbilanz as bb
    import massnahmen as ms
    import szenariolauf as sl

    project = gs.lade_projekt(MODEL)
    inputs = {r["ID"]: r for r in sl.lies_szenariotabelle(project)}
    inventory = bb.lade_bestandsentwicklung(project)
    definitions = ms.lade_definition(project)
    for case, label in PATHWAYS.items():
        row = inputs[case]
        assert row["Basis"] == BASE
        cfg = fs.lade_rekonstruktion(PAIR, project)
        cfg.update(szenario_b="results/szenarien/" + case, rekonstruktion_id=BASE+"__"+case)
        a, b = fs.lade_zustaende_geprueft(cfg, project)
        entries = pd.DataFrame([dict(Groesse=k, Eingabeart=row[k+"_Eingabeart"], Wert=row[k+"_Wert"])
                                for k in ("Neubau", "Abriss")])
        totals = [state["df"].NGF_m2.sum() for state in (a, b)]
        np.testing.assert_allclose(totals, [row["Basis_NGF_m2"], row["Ziel_NGF_m2"]], rtol=0, atol=.01)
        balance = bb.bilanz(entries, *totals, a["jahr"], b["jahr"], inventory["bilanztoleranz_m2"])
        balance.update(freigabe_neubau=bb.freigaben(inventory,"Neubau"),
                       freigabe_abriss=bb.freigaben(inventory,"Abriss"),
                       quelle={"datei":"config/szenarien.xlsx","sha256":fs.sha(project["konfiguration"]["szenario_tabelle"])})
        if balance["status"] != bb.BILANZ_OK:
            raise ValueError(balance["meldung"])
        result = fs.rekonstruiere(a, b, cfg, extern=bb.extern_fuer(balance))
        if result["status"] != fs.MACHBAR:
            raise ValueError(result["meldung"])
        checks = fs.pruefe_fluesse(result, a, b, cfg)
        if checks.Status.eq("FEHLER").any():
            raise ValueError(checks[checks.Status.eq("FEHLER")])
        yield label, result, ms.massnahmenraten(result, definitions), ms.merkmale(result, definitions).Sanierung


def intervention_areas(result):
    """Disjoint surviving areas by envelope, supply and PV change, in m²."""
    flows = result["fluesse"]
    columns = ["pre_quality", "post_quality", "pre_energy", "post_energy", "pv_upgrade"]
    return (flows.assign(pv_upgrade=flows.pre_pv.ne(flows.post_pv))
            .groupby(columns, as_index=False).NGF_m2.sum())


def export_flows():
    """Retain the measure table and the two allocations needed for cohort tests."""
    tables = PAPER / "results/tables"
    summaries = []
    for label, result, rates, renovated in reconstruct():
        summaries.append(rates.assign(pathway=label, stage2=result["zielwerte"]["stufe2_geloest"]))
        if label == "Main":
            intervention_areas(result).to_csv(tables/"interventions_v7_main.csv", index=False)
        if label in ("Main", "Efficiency"):
            old = result["fluesse"].copy()
            old["cohort"] = "Other existing"
            old.loc[renovated, "cohort"] = "Renovated"
            new = result["neubau"].assign(cohort="New", pre_energy="New", pre_pv="PV0")
            fields = ["geometry","quality","energy","pv","flex","weather","mass"]
            keys = ["post_"+k for k in fields] + ["pre_energy","pre_pv","cohort"]
            data = pd.concat([old, new], ignore_index=True)
            data = data.groupby(keys, as_index=False).NGF_m2.sum()
            data = data.loc[data.NGF_m2 > 0].rename(columns=lambda c:c.removeprefix("post_"))
            data["energy"] = data.energy.where(data.energy.ne("DH"), data.weather.map({"Wien":"FW_Wien","Innsbruck":"FW_erneu"}))
            data.to_parquet(tables / f"cohorts_v7_{label.lower()}.parquet", index=False)
        print(label, rates.loc[rates.Ebene.eq("Rate"),"Flaeche_m2"].round().tolist())
    frame = pd.concat(summaries, ignore_index=True)
    frame.to_csv(tables/"measures_v7.csv", index=False)
    return frame


def new_build():
    """Main-pathway construction with normalised V7 simulation keys."""
    data = pd.read_parquet(PAPER / "results/tables/cohorts_v7_main.parquet")
    return data.loc[data.cohort.eq("New")].copy()


def crossed_controls():
    """Revalue all four original factorial cells with one set of V7 intensity factors."""
    from benchmarks import configuration_rates, TABLES
    design = pd.read_csv(TABLES/"crossed_stock_cases.csv").drop(columns="final_TWh_a")
    rates = configuration_rates()
    final = rates.demand + rates.EUI_district_heating + rates.EUI_natural_gas + rates.EUI_biomass + rates.EUI_other
    areas = pd.read_parquet(TABLES/"crossed_nfa.parquet")
    design["final_TWh_a"] = (areas[design.scenario].T @ final.loc[areas.index]).to_numpy() / 1e9
    design.to_csv(TABLES/"crossed_v7.csv", index=False)
    return design


if __name__ == "__main__":
    print(export().drop(columns="state_id").round(3).to_string(index=False))
