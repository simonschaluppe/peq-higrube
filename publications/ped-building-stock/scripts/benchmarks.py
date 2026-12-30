"""Annual comparisons. All energy flows in TWh/year, except explicit PJ inputs."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from figure_style import ROOT, TABLES, styled, save, PRIORITY, BLUE, ORANGE, TEAL, PURPLE, SITE, INK

from stock_inputs import MODEL, SIMULATION, PATHWAYS, TARGET as MAIN

MATRIX = "National matrix"
TRANSITION = "transition_2040"
KEY = ["family", "scenario"]
SITES = ["ground", "developed", "linear", "floating"]


def stock_mapping(snapshot):
    """Compare workbook priors with the effective weights saved in one stock run."""
    import hashlib
    import json

    run = json.loads((snapshot / "laufprotokoll.json").read_text(encoding="utf-8-sig"))
    config = run["wirksame_konfiguration"]
    source = run["excel_verteilungen"]
    workbook = snapshot / "eingaben" / ("excel_" + source["datei"])
    if hashlib.sha256(workbook.read_bytes()).hexdigest() != source["sha256"]:
        raise ValueError(f"Workbook differs from the recorded input for {snapshot.name}")
    weights = config["verteilungen"]
    periods = {(row["Baujahr_von"], row["Baujahr_bis"]): row["anteile"]
               for row in weights["qualitaet_nach_baujahr"]}
    geometry = weights["geometrie_nach_nutzung_geschoss"]
    supply = weights["versorgung_nach_geometrie_qualitaet"]
    sheets = pd.read_excel(workbook, sheet_name=["Geometrie", "Qualitaet", "Versorgung"])
    rows = []
    for sheet, frame in sheets.items():
        # The first two columns identify a cohort. Global targets are separate.
        for keys, values in frame.set_index(list(frame.columns[:2])).iterrows():
            a, b = keys
            if a == "ZIEL":
                continue
            if sheet == "Qualitaet":
                effective = periods[int(a), int(b)]
            else:
                lookup = geometry if sheet == "Geometrie" else supply
                effective = lookup[a][b]
            prior = values[list(effective)].astype(float)
            fitted = pd.Series(effective, dtype=float)
            for vector in (prior, fitted):
                if vector.isna().any() or (vector < 0).any() or abs(vector.sum() - 1) > 1e-9:
                    raise ValueError(f"Invalid allocation in {sheet} {keys}")
            if (fitted[prior == 0] > 0).any():
                raise ValueError(f"Structural zero changed in {sheet} {keys}")
            for target in effective:
                rows.append((snapshot.name, sheet, a, b, target, prior[target], fitted[target]))
    return pd.DataFrame(rows, columns=["stock", "mapping", "key_1", "key_2", "target",
                                       "input_share", "effective_share"])


def national():
    """Published PJ rows in the order demand, national total, PV, final energy."""
    pj = pd.DataFrame.from_dict({
        "wem_2023": [134, 367, 54, 393],
        "wam_2023": [122, 407, 107, 347],
        TRANSITION: [108, 450, 149, 300],
        "wem_2025": [132, 376, 53, 364],
        "wam_2025": [123, 394, 107, 348],
    }, orient="index", columns=["Gebäudestrom", "Österreich", "PV national", "Endenergie Gebäude"])
    path = ROOT / "../../Berechnungen/gebaeudesektormodell/outputs/konsolidierung/szenarienvergleich.csv"
    data = pd.read_csv(path, index_col="Szenario").loc[pj.index, pj.columns]
    np.testing.assert_allclose(data * 3.6, pj)
    return data.rename_axis("Szenario").reset_index()


def compare(ledger):
    """Preserve existing case labels and export schema for the electricity ledger."""
    assert not ledger.duplicated(KEY).any()
    np.testing.assert_allclose(ledger.rooftop_TWh - ledger.demand_TWh, ledger.balance_TWh, atol=1e-8)
    data = ledger.merge(national()[["Szenario", "Gebäudestrom", "PV national"]], how="cross")
    data["gross_demand_difference_TWh"] = data.demand_TWh - data["Gebäudestrom"]
    data["remaining_national_PV_TWh"] = data["PV national"] - data.rooftop_TWh
    return data


def reconcile(pairs, uses):
    data = pairs.merge(national()[["Szenario", "Österreich", "Endenergie Gebäude"]],
                       on="Szenario", validate="m:1")
    matrix = data[data.family.eq(MATRIX)]
    np.testing.assert_allclose(matrix.demand_TWh, uses.loc[matrix.scenario, "electricity"], atol=1e-5)
    data["final_TWh"] = data.scenario.map(uses.final)
    data["final_gap_TWh"] = data.final_TWh - data["Endenergie Gebäude"]
    data["substituted_national_demand_TWh"] = data["Österreich"] + data.gross_demand_difference_TWh
    data["roof_fraction"] = data.rooftop_TWh / data["PV national"]
    data["required_other_TWh"] = data.remaining_national_PV_TWh.clip(lower=0)
    data["roof_excess_TWh"] = (-data.remaining_national_PV_TWh).clip(lower=0)
    data["alternative_residual_TWh"] = np.where(data.Szenario.eq("wem_2025"),
        51/3.6 - data.rooftop_TWh, np.nan)
    data["alternative_final_gap_TWh"] = np.where(data.Szenario.eq(TRANSITION),
        data.final_TWh - 301/3.6, np.nan)
    return data


def allocate(data):
    """S4 inverse calculation and forward site tests. No 2023 stock added to 2040 totals."""
    sites = pd.read_csv(ROOT / "inputs/pv_sites.csv")
    sites["known_total"] = sites[SITES + ["sealed_built", "unsealed"]].sum(axis=1, min_count=1)
    sites["rounding"] = sites.other_total - sites.known_total
    assert sites.rounding.dropna().abs().max() < 0.11
    cols = KEY + ["pv", "Szenario", "PV national", "rooftop_TWh", "remaining_national_PV_TWh"]
    out = data[cols].merge(sites, how="cross")
    # Keep reported totals for UBA. FHTW rows omit floating and unallocated legacy PV.
    other = out.other_total.fillna(out.known_total)
    out["roof_needed_signed"] = out["PV national"] - other
    out["roof_needed"] = out.roof_needed_signed.clip(lower=0)
    out["gap"] = out.remaining_national_PV_TWh - other
    out["potential_total"] = out.other_total + out.building_potential
    out["potential_gap"] = out["PV national"] - out.potential_total
    out["roof_minus_building_potential"] = out.rooftop_TWh - out.building_potential
    # Ground and land equivalents remain undefined for the distinct 2026 categories.
    out["ground_signed"] = out.remaining_national_PV_TWh - (other - out.ground)
    out["ground_needed"] = out.ground_signed.clip(lower=0)
    out["ground_margin"] = out.ground - out.ground_needed
    # Conditional site equivalent, not new land uptake. Schönkirchen, 2022.
    out["site_MWp"] = out.ground_needed * 1000 / (15.84 / 15.32)
    out["site_ha"] = out.site_MWp / (15.32 / 13.3)
    np.testing.assert_allclose(out.gap, out.roof_needed_signed - out.rooftop_TWh, atol=1e-9)
    land = out.loc[out.ground.notna()]
    np.testing.assert_allclose(land.gap, land.ground_signed - land.ground, atol=1e-9)
    assert len(out) == len(sites) * len(data) and not out.duplicated(KEY + ["Szenario", "case"]).any()
    return out


def summary(data):
    matrix = data[data.family.eq(MATRIX)].copy()
    matrix["demand_le"] = matrix.gross_demand_difference_TWh <= 0
    matrix["roof_le"] = matrix.remaining_national_PV_TWh >= 0
    matrix["both"] = matrix.demand_le & matrix.roof_le
    assert len(matrix) == 720 and matrix.final_TWh.notna().all()
    return matrix.groupby("Szenario").agg(
        n=("scenario", "size"), demand_le=("demand_le", "sum"), roof_le=("roof_le", "sum"),
        both=("both", "sum"), min_demand_gap=("gross_demand_difference_TWh", "min"),
        max_demand_gap=("gross_demand_difference_TWh", "max"),
        min_final_gap=("final_gap_TWh", "min"), max_final_gap=("final_gap_TWh", "max"))


@styled
def pathways(data):
    """Gross demand and roof production share the same annual boundary in both panels."""
    cases = data[data.Szenario.eq(TRANSITION)]
    named = cases[cases.family.eq("National pathway")].set_index("scenario")
    tests = pd.read_csv(TABLES / "pv_heat_sensitivity.csv")
    ref = national().set_index("Szenario")
    sites = pd.read_csv(ROOT / "inputs/pv_sites.csv").set_index("case")
    target = ref.loc[TRANSITION, "PV national"]
    residual = target - sites.loc[sites.study.eq("UBA 2023"), "other_total"]
    additions = sites.loc[sites.basis.eq("increment"), SITES].sum(axis=1)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.6, 9.5), sharex=True, sharey=True)
    fig.subplots_adjust(left=.075, right=.985, bottom=.436, top=.92, wspace=.06)
    for ax, title in zip((a, b), ("A   Four pathways and 144 stock variants",
                                  "B   40 heating and PV allocation tests")):
        ax.set_title(title, loc="left", pad=32)
        ax.set(xlim=(29, 40), ylim=(8, 47), xticks=range(30, 41, 2), yticks=range(10, 46, 5))
        ax.grid(axis="y", alpha=.55)
        ax.axhspan(residual.min(), residual.max(), color="#DDF1E6", zorder=-3)
        ax.plot([29, 40], [29, 40], lw=1.5, color=INK, zorder=1)
        ax.text(30.42, 29.8, "Annual balance", rotation=13, va="top", fontsize=9)
        for key, x in ref.Gebäudestrom.items():
            ax.axvline(x, color=PURPLE if key == TRANSITION else "#9AABBA",
                       lw=1.25 if key == TRANSITION else .9, ls="--", zorder=0)
        for text, keys in [("Transition", [TRANSITION]), ("WAM", ["wam_2023","wam_2025"]),
                           ("WEM", ["wem_2023","wem_2025"])]:
            x = ref.loc[keys, "Gebäudestrom"].mean()
            ax.text(x, 47.7, text, fontsize=9, ha="center", color=PURPLE if key == TRANSITION else INK)
        ax.set_xlabel("Gross building electricity demand (TWh/year)", labelpad=7)
    a.set_ylabel("Rooftop PV generation (TWh/year)", labelpad=7)
    for code, mark, colour, share in [("P00","o",TEAL,55), ("P15","s",ORANGE,40), ("P30","^",PURPLE,25)]:
        g = cases[cases.family.eq(MATRIX) & cases.pv.eq(code)]
        assert len(g) == 48
        a.scatter(g.demand_TWh, g.rooftop_TWh, c=colour, marker=mark, s=27, alpha=.75,
                  label=f"{share}% equipped")
    labels = [(33.65,44.5), (31.2,34.8), (36.1,44.5), (38.65,44.5)]
    for (key, name), pos in zip(PATHWAYS.items(), labels):
        xy = named.loc[key, ["demand_TWh","rooftop_TWh"]].astype(float)
        a.scatter(*xy, marker="D", s=56, c="white", edgecolor=INK, lw=1.5, zorder=5)
        a.annotate(name, xy, xytext=pos, fontsize=9, weight="bold", ha="center", va="center",
                   bbox=dict(facecolor="white", edgecolor="none", pad=1),
                   arrowprops=dict(arrowstyle="-", lw=.9, color=INK), zorder=6)
    # Magnify demand only. Both points have the same roof production.
    detail = a.inset_axes([.018, .79, .34, .195], zorder=9)
    detail.set(xlim=(35.44, 35.59), ylim=(0, 1), xticks=[], yticks=[])
    for spine in detail.spines.values():
        spine.set_visible(True)
    detail.text(.5, .82, "Demand detail (TWh/year)", transform=detail.transAxes,
                ha="center", va="center", fontsize=8)
    for key, name in PATHWAYS.items():
        if name in ("Main", "District heating"):
            x = named.loc[key, "demand_TWh"]
            detail.scatter(x, .41, marker="D", s=28, c=INK)
            detail.text(x, .55, "Main" if name == "Main" else "District heat", ha="center", fontsize=8.4)
            detail.text(x, .09, f"{x:.2f}", ha="center", fontsize=8, weight="bold")
    for _, pair in tests.groupby(["pv_path", "dense_target_pct", "house_target_pct"]):
        pair = pair.set_index("pathway").loc[["Efficiency", "Main"]]
        b.plot(pair.demand_TWh, pair.pv_TWh, lw=.85, color="#879BA9", alpha=.78, zorder=2)
    for name, colour, marker in [("Main", BLUE, "o"), ("Efficiency", ORANGE, "s")]:
        g = tests[tests.pathway.eq(name)]
        b.scatter(g.demand_TWh, g.pv_TWh, color=colour, marker=marker, s=34,
                  linewidths=.6, edgecolors="white", zorder=4, label=name + " stock")
    for path, group in tests.groupby("pv_path"):
        y = group.pv_TWh.mean() if path != "Reference" else 42.6
        if path.startswith("Stress"):
            y += 1.0 if "+" in path else -1.2
        b.text(39.8, y, path, fontsize=9, ha="right", va="center")
    a.text(30.28, 12.2, f"REP-0874 · Building requirement\n{residual.min():.1f}–{residual.max():.1f} TWh/year",
           color="#165B46", fontsize=9.5, weight="bold",
           bbox=dict(facecolor="#DDF1E6", edgecolor="none", pad=2))
    for ax, n in [(a,3),(b,2)]:
        ax.legend(loc="upper center", bbox_to_anchor=(.5,-.145), ncol=n, handletextpad=.3,
                  columnspacing=1.25)
    _site_panels(fig, sites, target, additions)
    return save(fig, "electricity_pathways")


def _site_panels(fig, sites, target, additions):
    """Treat reported totals and partial additions separately."""
    c = fig.add_axes([.19, .054, .415, .198])
    fig.text(.075, .301, "C   Building PV to meet Transition (TWh/year)", weight="bold", fontsize=11)
    totals = sites.loc[["UBA21", "UBAtrend", "UBAfast", "AITLow", "AITMedium", "AITHigh"]]
    required = target - totals.other_total
    potential = totals.building_potential
    y = np.array([0, 1, 2, 3.5, 4.5, 5.5])
    c.grid(axis="x")
    c.axhline(2.75, color="#C8D6DE", lw=.9)
    c.hlines(y, required, potential, lw=2, color="#AABBC5")
    for x, colour, marker, label in [(required, PURPLE, "D", "Required from buildings"),
                                      (potential, TEAL, "o", "Realisable on roofs and façades")]:
        c.scatter(x, y, color=colour, marker=marker, s=56 if x is required else 38,
                  edgecolor="white", linewidth=.5, zorder=3, label=label)
        for pos, value, other in zip(y, x, potential if x is required else required):
            left = value < other
            c.text(value + (-.82 if left else .82), pos, f"{value:.2f}", ha="right" if left else "left",
                   va="center", color=colour, weight="bold", fontsize=9)
    c.set(yticks=y, yticklabels=["2023 · 2021 conditions", "2023 · Trend", "2023 · Accelerated",
                               "2026 · Low", "2026 · Medium", "2026 · High"],
          xlim=(6,42), ylim=(6.1,-.6), xticks=[10,20,30,40])
    c.legend(loc="lower center", bbox_to_anchor=(.39,.988), ncol=2, handletextpad=.2, columnspacing=1.1)

    fig.text(.65, .301, "D   FHTW additions (TWh/year)", weight="bold", fontsize=11)
    for x, text in [(.65,"Case"), (.8,"Other sites"), (.906,"Remainder")]:
        fig.text(x, .258, text, fontsize=9.5, weight="bold")
    for i, (key, label) in enumerate(zip(["S1", "S2", "S3"], ["Full", "Reduced", "Half"])):
        pos = .219 - i*.044
        fig.text(.65, pos, f"{key}   {label}", fontsize=10)
        fig.text(.875, pos, f"{additions[key]:.2f}", ha="right", fontsize=10, color=BLUE)
        fig.text(.976, pos, f"{target-additions[key]:.2f}", ha="right", fontsize=10, weight="bold")
    fig.text(.65, .052, f"Remainder = {target:.2f} minus additions.\nIncludes buildings, surviving non-building\nsystems and unquantified additions.",
             fontsize=9.4, linespacing=1.4)


@styled
def allocation_plot(out):
    """Matched allocations at the anchor, no averaging of unlike stock cases."""
    g = out[out.Szenario.eq(TRANSITION) & out.scenario.str.startswith(
        "T2040_NGRP_A020_U06_S55_V1_") & out.case.isin(["S1", "S2", "S3"])].sort_values(["pv", "case"])
    assert len(g) == 9
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    y = np.arange(9) + np.repeat([0, .45, .90], 3)
    left = np.zeros(9)
    for field, label, colour in zip(["rooftop_TWh", "ground", "developed", "linear"],
            ["Roof", "Open land", "Developed sites", "Linear infrastructure"],
            SITE):
        ax.barh(y, g[field], left=left, color=colour, height=.73, label=label)
        left += g[field].to_numpy()
    target = g["PV national"].unique().item()
    ax.axvline(target, color="#182c37", ls="--", lw=1.4)
    for pos, gap in zip(y, g.gap):
        ax.text(76, pos, f"{-gap:+.1f}", va="center", ha="right", fontsize=9)
    ax.text(76, -.93, "Δ (TWh/year)", ha="right", fontsize=9)
    ax.text(target + 1, -.93, f"Transition   {target:.1f}", ha="left", fontsize=9)
    labels = {"S1":"Full", "S2":"Reduced", "S3":"Half"}
    ax.set_yticks(y, [f"{pct}%    {s}  {labels[s]}" for pct, s in zip(np.repeat([45, 60, 75], 3), g.case)])
    ax.set(xlim=(0, 77), ylim=(10.5, -1.4), xlabel="Annual PV generation (TWh/year)",
           ylabel="Floor area without PV   /   site case")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, 1.12), ncol=4, frameon=False, fontsize=9)
    return save(fig, "pv_site_balance")


def export(data, uses, out):
    for name, frame in {"national_comparison": data, "matrix_end_uses": uses.reset_index(),
                        "national_screen": summary(data).reset_index()}.items():
        frame.to_csv(TABLES / (name + ".csv"), index=False, float_format="%.8f")
    out.to_csv(TABLES / "pv_site_balance.csv.gz", index=False, float_format="%.8f",
               compression={"method": "gzip", "mtime": 0})
    return pathways(data), allocation_plot(out)


def configuration_rates():
    """Annual V7 intensities per m² NFA. Mobility is outside the electricity boundary."""
    cols = ["scenario_name", "PV_total", "EUI_el_total", "EUIev_el", "EUI_plugAuxLight",
            "EUIh_el", "EUIc_el", "EUIdhw_el", "EUIv_el", "EUI_district_heating",
            "EUI_natural_gas", "EUI_biomass", "EUI_other"]
    sim = pd.read_parquet(SIMULATION, columns=cols).set_index("scenario_name")
    sim.index = sim.index.str.replace(" ", "", regex=False)
    assert sim.index.is_unique and sim.notna().all().all()
    sim["demand"] = sim.EUI_el_total - sim.EUIev_el
    net = sim.PV_total - sim.demand
    sim["surplus"] = net.clip(lower=0)
    sim["deficit"] = (-net).clip(lower=0)
    sim["positive"] = (net > 0).astype(float)
    sim["area"] = 1.
    return sim.drop(columns=["EUI_el_total", "EUIev_el"])


def weights(case):
    base = MODEL / "results"
    retry = base / "szenarienlaeufe/matrix/precision_retry/szenarien" / case / "Verteilung.csv"
    file = retry if retry.exists() else base / "szenarien" / case / "Verteilung.csv"
    w = pd.read_csv(file, sep=";", usecols=["Archetype", "NGF_m2"], index_col="Archetype").NGF_m2
    w.index = w.index.str.replace(" ", "", regex=False)
    assert w.index.is_unique and w.notna().all() and w.min() >= -1e-6
    return w[w > 0]


def roof_depth(areas):
    """Uniform uptake needed at each single coverage level, ignoring transition constraints."""
    cases = areas.filter(regex=r"^T2040_.*_P00$")
    keys = cases.index.str.replace(r"\|PV\d+\|", "|PV0|", regex=True)
    weights = cases.groupby(keys).sum()
    rates = configuration_rates()
    base = rates.loc[weights.index]
    demand = weights.T @ base.demand / 1e9
    rows = []
    for coverage in [30, 70, 90]:
        ids = weights.index.str.replace("|PV0|", f"|PV{coverage}|", regex=False)
        equipped = rates.loc[ids].set_axis(weights.index)
        np.testing.assert_allclose(equipped.demand, base.demand, atol=1e-8)
        generation = weights.T @ equipped.PV_total / 1e9
        rows.append(pd.DataFrame(dict(stock=weights.columns.str.removesuffix("_P00"),
                    coverage_pct=coverage, demand_TWh=demand.values,
                    all_equipped_TWh=generation.values, required_pct=100*demand.values/generation.values)))
    return pd.concat(rows, ignore_index=True)


def by_geometry(sim, w):
    rates = sim.loc[w.index]
    area = rates.mul(w, axis=0).groupby(w.index.str.split("|").str[0]).sum() / 1e9
    area["area"] *= 1000  # million square metres
    area["positive"] *= 1000
    area["sector"] = np.where(area.index.str.startswith("NiWo"), "Non-residential", "Residential")
    return area.rename_axis("geometry").reset_index()


def stock_diagnostics(ledger, areas):
    sim = configuration_rates()
    parts = [by_geometry(sim, w[w > 0]).assign(scenario=case) for case, w in areas.items()]
    geometry = pd.concat(parts, ignore_index=True)
    total = geometry.groupby("scenario").sum(numeric_only=True)
    total["positive_pct"] = 100 * total.positive / total.area
    total["gap"] = total.surplus - total.deficit
    stock = ledger.rename(columns={"area":"area_code"}).join(total, on="scenario", validate="1:1")
    np.testing.assert_allclose(stock.gap, stock.balance_TWh, atol=1e-8)
    return geometry, stock


def ventilation_and_cooling():
    """Active V7 services by NFA. The fan test changes annual electricity only."""
    from stock_inputs import BASE

    months = [f"cooling_month{i}" for i in range(1, 13)]
    fields = ["scenario_name", "NFA_total", "NFA_mechvent", "preset_recorded_ventilation_system",
              "EUIv_el", "EUIc_el", "EUI_el_total", "EUIev_el", "PV_total"]
    sim = pd.read_parquet(SIMULATION, columns=fields + months).set_index("scenario_name")
    sim.index = sim.index.str.replace(" ", "", regex=False)
    mechanical = sim.NFA_mechvent / sim.NFA_total
    recovery = mechanical * sim.preset_recorded_ventilation_system.eq("Mech. Lüftung mit WRG")
    cooling = sim[months].gt(0).any(axis=1)
    housing = ~sim.index.to_series().str.startswith("NiWo")
    balance = sim.PV_total - (sim.EUI_el_total - sim.EUIev_el)
    rows = []
    for case, name in {BASE: "2024", **PATHWAYS}.items():
        area = weights(case)
        def mean(values, subset=None):
            w = area if subset is None else area[subset.loc[area.index]]
            return w.dot(values.loc[w.index].astype(float)) / w.sum()

        fan = mean(sim.EUIv_el)
        rows.append(dict(
            pathway=name, mechanical_pct=100 * mean(mechanical), recovery_pct=100 * mean(recovery),
            cooling_pct=100 * mean(cooling), housing_cooling_pct=100 * mean(cooling, housing),
            other_cooling_pct=100 * mean(cooling, ~housing),
            housing_recovery_pct=100 * mean(recovery, housing),
            ventilation_kWh_m2=fan, cooling_kWh_m2=mean(sim.EUIc_el),
            ventilation_TWh=fan * area.sum() / 1e9,
            fan25_saving_TWh=.25 * fan * area.sum() / 1e9,
            positive_pct=100 * mean(balance > 0),
            fan25_positive_pct=100 * mean(balance + .25 * sim.EUIv_el > 0)))
    result = pd.DataFrame(rows)
    for name in ("Main", "Efficiency"):
        cohorts = pd.read_parquet(TABLES / f"cohorts_v7_{name.lower()}.parquet")
        flats = cohorts.loc[cohorts.cohort.eq("New") & cohorts.geometry.str.startswith(("MFH", "GWB"))]
        share = flats.loc[flats.quality.eq("Neu_30cm"), "NGF_m2"].sum() / flats.NGF_m2.sum()
        result.loc[result.pathway.eq(name), "new_multifamily_recovery_pct"] = 100 * share
    return result


def electricity_scope(stock):
    """Compare gross electricity excluding cooling. Keep each study's own area."""
    paths = stock.set_index("scenario").loc[list(PATHWAYS)].rename(index=PATHWAYS)
    result = pd.DataFrame(index=paths.index)
    result["year"] = 2040
    result["GFA_Mm2"] = paths.area / 0.8
    result["excl_cooling_TWh"] = paths.demand - paths.EUIc_el
    # Tosatto et al. (2026), Table 12 summed heated areas and §4.1 demand.
    result.loc["BAU"] = [2050, 883.118372, 33.4]
    result.loc["BEST"] = [2050, 883.051206, 21.8]
    result["kWh_m2_GFA"] = 1000 * result.excl_cooling_TWh / result.GFA_Mm2
    # Common area for arithmetic comparison only. No change in use mix.
    result["TWh_at_883_1_Mm2"] = result.kWh_m2_GFA * 883.1 / 1000
    return result


def break_even(stock, low="P15"):
    """Convex mixture of two complete area allocations. Signed stock balance is linear."""
    keys = ["area_code", "demolition", "untreated", "envelope", "supply"]
    matrix = stock[stock.family.eq(MATRIX)].set_index(keys + ["pv"])
    if low == "adjacent":
        left, mid, right = [matrix.xs(x, level="pv").sort_index() for x in ("P30", "P15", "P00")]
        assert left.index.equals(mid.index) and mid.index.equals(right.index)
        below = mid.gap < 0
        a, b = mid.where(below, left), right.where(below, mid)
        start = np.where(below, 60., 75.)
        end = start - 15
    else:
        a, b = [matrix.xs(x, level="pv").sort_index() for x in (low, "P00")]
        start, end = {"P15": 60, "P30": 75}[low], 45
    assert len(a) > 0 and a.index.equals(b.index) and (a.gap < 0).all() and (b.gap >= 0).all()
    np.testing.assert_allclose(a.area, b.area)
    fraction = -a.gap / (b.gap - a.gap)
    out = pd.DataFrame(dict(low=a.scenario, high=b.scenario, high_weight=fraction))
    for col in ["positive_pct", "surplus", "deficit", "demand", "PV_total"]:
        out[col] = a[col] + fraction * (b[col] - a[col])
    out["no_pv_pct"] = start + (end - start) * fraction
    np.testing.assert_allclose(out.surplus, out.deficit)
    np.testing.assert_allclose(out.demand, out.PV_total)
    return out.reset_index()


def nonresidential(stock, areas):
    """Annual load-only counterfactuals. Split the office fraction before classifying NFA."""
    from stock_inputs import BASE
    cohorts = pd.read_csv(MODEL / "results/szenarien" / BASE / "Herkunftskohorten.csv", sep=";")
    group = cohorts[cohorts.geometry.eq("NiWo_3G")]
    office_share = group.loc[group.use.eq("Bürogebäude"), "ngf"].sum() / group.ngf.sum()
    rates = configuration_rates()
    types = rates.loc[areas.index]
    net = types.PV_total - types.demand
    nw = types.index.str.startswith("NiWo_")
    school = types.index.str.startswith("NiWo_3G|")
    office_keys = types.index.str.replace("NiWo_3G|", "NiWo_2G|", regex=False)
    office_delta = rates.loc[office_keys, "EUI_plugAuxLight"].to_numpy() - types.EUI_plugAuxLight
    old = pd.read_parquet(SIMULATION.with_name("scenarios_v5.parquet"),
                          columns=["scenario_name", "EUI_plugAuxLight"]).set_index("scenario_name")
    old.index = old.index.str.replace(" ", "", regex=False)
    old_delta = old.loc[types.index, "EUI_plugAuxLight"] - types.EUI_plugAuxLight
    nonres = types.EUI_plugAuxLight.where(nw, 0)
    tests = [
        ("V7", nonres * 0, 1.0),
        ("Non-residential -20%", -.2 * nonres, 1.0),
        ("Non-residential +20%", .2 * nonres, 1.0),
        ("Office share", office_delta.where(school, 0), office_share),
        ("All three-storey as office", office_delta.where(school, 0), 1.0),
        ("Three-storey V5 user loads", old_delta.where(school, 0), 1.0),
    ]
    outputs, crossings = [], []
    w = areas.T
    for name, delta, fraction in tests:
        changed = net - delta
        def weighted(fn):
            return w @ ((1 - fraction) * fn(net) + fraction * fn(changed))
        frame = stock.set_index("scenario").loc[w.index].copy()
        frame["change_TWh"] = fraction * (w @ delta) / 1e9
        frame["demand"] += frame.change_TWh
        frame["gap"] = frame.PV_total - frame.demand
        frame["positive_pct"] = 100 * weighted(lambda x: x.gt(0)) / w.sum(axis=1)
        frame["surplus"] = weighted(lambda x: x.clip(lower=0)) / 1e9
        frame["deficit"] = weighted(lambda x: (-x).clip(lower=0)) / 1e9
        np.testing.assert_allclose(frame.surplus - frame.deficit, frame.gap, atol=1e-8)
        frame = frame.rename_axis("scenario").reset_index()
        fields = KEY + ["pv", "change_TWh", "demand", "gap", "positive_pct"]
        outputs.append(frame[fields].assign(test=name, fraction=fraction))
        # Never extrapolate beyond 25–55% equipped NFA.
        matrix = frame[frame.family.eq(MATRIX)].copy()
        key = matrix.scenario.str[:-4]
        bounds = matrix.groupby(key).gap.agg(["min", "max"])
        valid = bounds.index[(bounds["min"] < 0) & (bounds["max"] >= 0)]
        if len(valid):
            cross = break_even(matrix[key.isin(valid)], "adjacent")
            crossings.append(cross.assign(test=name, equipped_pct=100-cross.no_pv_pct))
    return pd.concat(outputs, ignore_index=True), pd.concat(crossings, ignore_index=True)


def user_electricity(stock):
    """Scale user loads only, with original V7 end uses held fixed otherwise."""
    target = national().set_index("Szenario").at[TRANSITION, "Gebäudestrom"]
    cases = stock[KEY + ["library", "demand", "EUI_plugAuxLight", "PV_total"]].copy()
    cases = cases.rename(columns={"demand": "base_TWh", "EUI_plugAuxLight": "user_TWh",
                                  "PV_total": "roof_TWh"})
    assert not cases.duplicated(KEY + ["library"]).any()
    assert (cases.user_TWh > 0).all() and (cases.base_TWh >= cases.user_TWh).all()
    cases["other_TWh"] = cases.base_TWh - cases.user_TWh
    cases["target_TWh"] = target
    cases["required_pct"] = 100 * (cases.base_TWh - target) / cases.user_TWh
    changes = pd.DataFrame({"reduction_pct": [0, 10, 15, 20, 25]})
    data = cases.merge(changes, how="cross")
    data["adjusted_user_TWh"] = data.user_TWh * (1 - data.reduction_pct / 100)
    data["demand_TWh"] = data.other_TWh + data.adjusted_user_TWh
    data["gap_TWh"] = data.demand_TWh - target
    data["balance_TWh"] = data.roof_TWh - data.demand_TWh
    data["within_target"] = data.gap_TWh <= 0
    np.testing.assert_allclose(data.base_TWh - data.demand_TWh,
                               data.user_TWh * data.reduction_pct / 100, atol=1e-10)
    np.testing.assert_allclose(cases.other_TWh + cases.user_TWh * (1 - cases.required_pct / 100), target)
    matrix = data[data.family.eq(MATRIX)]
    summary = matrix.groupby(["library", "reduction_pct"]).agg(
        n=("scenario", "size"), within=("within_target", "sum"),
        low_TWh=("demand_TWh", "min"), high_TWh=("demand_TWh", "max"),
        required_min_pct=("required_pct", "min"), required_max_pct=("required_pct", "max"))
    assert summary.n.eq(144).all() and len(summary) == 5
    return data, summary


def user_balance_thresholds(stock, sensitivity, areas):
    """Reclassify each configuration after changing user loads, then mix matched stocks."""
    fields = KEY + ["area_code", "demolition", "untreated", "envelope", "supply", "pv"]
    meta = stock[fields].set_index("scenario")
    area = areas[meta.index].to_numpy().T
    totals = area.sum(axis=1)
    np.testing.assert_allclose(totals / 1e6, stock.area)
    records, thresholds = [], []
    label = "V7"
    rates = configuration_rates().loc[areas.index]
    base = (rates.PV_total - rates.demand).to_numpy()
    user = rates.EUI_plugAuxLight.to_numpy()
    cases = sensitivity[sensitivity.library.eq(label)]
    tests = list(cases.groupby("reduction_pct"))
    for reduction, group in tests + [(None, cases[cases.reduction_pct.eq(0)])]:
        expected = group.set_index("scenario").loc[meta.index].copy()
        if reduction is None:
            # Match projected demand separately for each set of three PV allocations.
            pct = expected.required_pct.to_numpy()
            expected["demand_TWh"] = expected.target_TWh
            expected["balance_TWh"] = expected.roof_TWh - expected.target_TWh
            test = "Transition demand"
        else:
            pct = np.full(len(expected), reduction, dtype=float)
            test = "Uniform reduction"
        net = base[None, :] + user[None, :] * pct[:, None] / 100
        # One positive-area indicator per type. A zero balance earns no credit.
        positive = np.einsum("ij,ij->i", area, net > 0)
        surplus = np.einsum("ij,ij->i", area, np.maximum(net, 0))
        deficit = np.einsum("ij,ij->i", area, np.maximum(-net, 0))
        frame = meta.assign(positive_pct=100 * positive / totals, area=totals / 1e6,
                            surplus=surplus / 1e9, deficit=deficit / 1e9,
                            gap=(surplus - deficit) / 1e9, demand=expected.demand_TWh,
                            PV_total=expected.roof_TWh).reset_index()
        np.testing.assert_allclose(frame.gap, expected.balance_TWh, atol=1e-8)
        cross = break_even(frame, "adjacent")
        check = break_even(frame, "P30")
        cross["chord_delta_pp"] = cross.positive_pct - check.positive_pct
        cross["pv_equipped_pct"] = 100 - cross.no_pv_pct
        if reduction == 0:
            reference = stock
            np.testing.assert_allclose(frame.positive_pct, reference.set_index("scenario").loc[meta.index, "positive_pct"])
            np.testing.assert_allclose(cross.positive_pct, break_even(reference).positive_pct)
            initial = cross
        # Separate reclassification at the original mix from subsequent PV reallocation.
        shares = frame.set_index("scenario").positive_pct
        fixed = (shares.loc[initial.low].to_numpy() * (1 - initial.high_weight)
                 + shares.loc[initial.high].to_numpy() * initial.high_weight)
        cross["fixed_mix_positive_pct"] = fixed
        cross["reclassified_pp"] = fixed - initial.positive_pct
        cross["reallocation_pp"] = cross.positive_pct - fixed
        rates_by_case = pd.Series(pct, index=meta.index)
        np.testing.assert_allclose(rates_by_case.loc[cross.low], rates_by_case.loc[cross.high])
        records.append(frame.assign(library=label, test=test, reduction_pct=pct))
        thresholds.append(cross.assign(library=label, test=test,
                                       reduction_pct=rates_by_case.loc[cross.low].to_numpy()))
    return pd.concat(records, ignore_index=True), pd.concat(thresholds, ignore_index=True)


@styled
def user_threshold_figure(crossings):
    """Show positive area at an unchanged PV mix and at the revised zero balance."""
    fig, ax = plt.subplots(figsize=(7, 3.8), layout="constrained")
    groups = crossings[crossings.test.eq("Uniform reduction")].groupby("reduction_pct")
    for field, colour, marker, label in [
            ("fixed_mix_positive_pct", PURPLE, "s", "Original PV allocation"),
            ("positive_pct", TEAL, "o", "Rebalanced PV allocation")]:
        band = groups[field].agg(["min", "median", "max"])
        ax.fill_between(band.index, band["min"], band["max"], color=colour, alpha=.14)
        ax.plot(band.index, band["median"], marker=marker, color=colour, label=label)
    ax.set(xticks=band.index, xlabel="Reduction in user electricity (%)",
           ylabel="Floor area with electricity surplus (%)")
    ax.grid(axis="y", alpha=.2)
    ax.legend(loc="upper left")
    return save(fig, "user_electricity_threshold")


def _priority_mix(capacity, target, score):
    """Fill higher-scoring geometries first. Equal scores share a common fraction."""
    assert capacity.min() > 0 and 0 <= target <= capacity.sum() + 1e-8
    ahead = (score[:, None] < score[None, :]) @ capacity
    tied = (score[:, None] == score[None, :]) @ capacity
    fraction = np.clip((target - ahead) / tied, 0, 1)
    np.testing.assert_allclose(fraction @ capacity, target, atol=1e-8)
    return fraction


def geometry_tests(areas, ref=None):
    """Reallocate PV within each geometry's P30–P00 segment, with the saved matrix weights."""
    cases = pd.read_csv(TABLES / "stock_surplus.csv")
    cases = cases[cases.family.eq(MATRIX)]
    if ref is None:
        ref = pd.read_csv(TABLES / "user_electricity_threshold.csv")
    # P30 = 25% equipped, P00 = 55%. Compare full distributions, not average types.
    low = sorted(k for k in cases.scenario if k.endswith("P30"))
    high = [k[:-3] + "P00" for k in low]
    assert len(low) == 48 and set(high).issubset(cases.scenario)
    w = areas[low + high]
    groups = w.index.str.replace(r"\|PV[0-9]+\|", "|", regex=True)
    by_type = w.groupby(groups).sum().to_numpy()
    np.testing.assert_allclose(by_type[:, :48], by_type[:, 48:], atol=1e-6)
    geom = w.index.str.split("|").str[0]
    names = np.array(sorted(set(geom)))
    parts = [np.flatnonzero(geom == n) for n in names]
    by_case = w.to_numpy().T
    sizes = np.column_stack([by_case[:, j].sum(axis=1) for j in parts])
    equipped = ~w.index.str.contains(r"\|PV0\|")
    eq_area = np.column_stack([by_case[:, j] @ equipped[j] for j in parts])
    np.testing.assert_allclose(eq_area[:48], .25 * sizes[:48], atol=1e-5)
    np.testing.assert_allclose(eq_area[48:], .55 * sizes[48:], atol=1e-5)
    residential = (~np.char.startswith(names, "NiWo")).astype(float)
    storeys = np.array([int(n.split("_")[1][:-1]) for n in names])
    rows, drivers = [], []
    label = "V7"
    rates = configuration_rates().loc[w.index]
    base = rates.demand.to_numpy()
    user = rates.EUI_plugAuxLight.to_numpy()
    pv = rates.PV_total.to_numpy()
    generation = np.column_stack([by_case[:, j] @ pv[j] for j in parts]) / 1e9
    r = ref[ref.library.eq(label)].copy()
    r["key"] = r.low.str[:-3]
    r["setting"] = np.where(r.test.eq("Uniform reduction"), r.reduction_pct.astype(str), "Transition")
    for setting, block in r.groupby("setting"):
        block = block.set_index("key").loc[[k[:-3] for k in low]]
        cuts = np.tile(block.reduction_pct.to_numpy(), 2) / 100
        load = base[None, :] - cuts[:, None] * user[None, :]
        demand = np.einsum("ij,ij->i", by_case, load) / 1e9
        np.testing.assert_allclose(demand[:48], demand[48:], atol=1e-7)
        np.testing.assert_allclose(demand[:48], block.demand, atol=1e-7)
        positive = pv[None, :] > load
        plus = np.column_stack([np.einsum("ij,ij->i", by_case[:, j], positive[:, j])
                                for j in parts])
        for i, key in enumerate(block.index):
            total = sizes[i].sum()
            initial = generation[i].sum()
            increment = generation[i+48] - generation[i]
            area_step = eq_area[i+48] - eq_area[i]
            pos_step = plus[i+48] - plus[i]
            intensity = increment * 1e9 / area_step
            need = demand[i] - initial
            share = need / increment.sum()
            start_pos = plus[i].sum()
            for n, a, y, p in zip(names, sizes[i], intensity, pos_step / area_step):
                drivers.append((label, key.rstrip("_"), setting, n, a/1e6, y, 100*p))
            scores = {"Uniform": np.zeros_like(intensity), "High yield": intensity,
                      "Low yield": -intensity, "Residential": residential,
                      "Low-rise": -storeys, "Tall": storeys,
                      "Non-residential": -residential, "Min positive": -pos_step/increment,
                      "Max positive": pos_step/increment}
            for strategy, score in scores.items():
                mix = _priority_mix(increment, need, score)
                same_area = _priority_mix(area_step, share * area_step.sum(), score)
                rows.append(dict(library=label, stock=key.rstrip("_"), setting=setting,
                    reduction_pct=cuts[i]*100, strategy=strategy, demand_TWh=demand[i],
                    positive_pct=100*(start_pos+mix@pos_step)/total,
                    equipped_pct=100*(eq_area[i].sum()+mix@area_step)/total,
                    fixed_area_gap_TWh=initial+same_area@increment-demand[i],
                    **{n:25+30*f for n, f in zip(names,mix)}))
        uniform = pd.DataFrame(rows[-48*len(scores):]).query("strategy == 'Uniform'")
        np.testing.assert_allclose(uniform.positive_pct, block.positive_pct, atol=3e-5, rtol=0)
        np.testing.assert_allclose(uniform.equipped_pct, block.pv_equipped_pct, atol=3e-5, rtol=0)
    result = pd.DataFrame(rows)
    assert len(result) == 48*r.setting.nunique()*9 and not result.duplicated(["library","stock","setting","strategy"]).any()
    return result, pd.DataFrame(drivers, columns=["library","stock","setting","geometry",
        "million_m2","kWh_per_equipped_m2","positive_per_equipped_pct"])


@styled
def geometry_figure(results):
    """Show paired comparisons at annual balance and unchanged equipped NFA."""
    data = results.query("library=='V7' and setting=='Transition'")
    order = ["Low-rise", "Non-residential", "Uniform", "Residential", "Tall"]
    names = ["Fewest storeys first", "Non-residential first", "Uniform", "Residential first",
             "Most storeys first"]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True, layout="constrained")
    y = np.arange(len(order))[::-1]
    for ax, field, title in zip(axes, ["positive_pct","equipped_pct","fixed_area_gap_TWh"],
            ["A   Positive floor area (%)", "B   PV-equipped floor area (%)", "C   Annual balance (TWh)"]):
        band = data.groupby("strategy")[field].agg(["min","median","max"]).loc[order]
        ax.axvline(band.loc["Uniform","median"], color="#9d9d9d", lw=.9, ls="--")
        ax.hlines(y, band["min"], band["max"], color=[PRIORITY.get(k, INK) for k in order], lw=2)
        ax.scatter(band["median"], y, c=[PRIORITY.get(k, INK) for k in order], zorder=4)
        ax.set_yticks(y, names)
        ax.set_title(title, fontsize=11, loc="left")
        ax.set_ylim(-.6,4.6)
        ax.grid(axis="x", alpha=.15)
        ax.set_xlabel("Fixed equipped NFA" if field=="fixed_area_gap_TWh" else "Balanced stock")
    return save(fig, "geometry_priority")


def capacity_check(areas):
    """Independently recover installed stock capacity and panel area from type-level fields."""
    allocations = pd.read_csv(TABLES / "geometry_priority.csv", dtype={"setting": str})
    keys = sorted(allocations.stock.unique())
    endpoints = [k + suffix for k in keys for suffix in ("_P30", "_P00")]
    w = areas[endpoints].loc[lambda a: a.max(axis=1) > 0]
    assert w.index.str.contains(r"\|noFlex\|").all()
    geom = w.index.str.split("|").str[0]
    names = sorted(set(geom))
    columns = ["scenario_name", "NFA_total", "PV_efficiency", "PV_kWp", "PV_module_area", "PV_total",
               "PV_total_direct", "PV_total_flex", "PV_to_Egrid", "EUI_el_total",
               "EUIev_el", "EUI_plugAuxLight"]
    outputs = []
    rates = pd.read_parquet(SIMULATION, columns=columns).set_index("scenario_name")
    rates.index = rates.index.str.replace(" ", "", regex=False)
    rates = rates.loc[w.index]
    assert rates.NFA_total.gt(0).all()
    np.testing.assert_allclose(rates.PV_module_area, 5 * rates.PV_kWp)
    np.testing.assert_allclose(rates.PV_total, rates.PV_total_direct + rates.PV_total_flex +
                               rates.PV_to_Egrid, atol=1e-8)
    np.testing.assert_allclose(rates.loc[rates.PV_kWp.gt(0), "PV_efficiency"], .9)
    specific = rates.PV_kWp / rates.NFA_total
    annual_yield = rates.PV_total[specific.gt(0)] / specific[specific.gt(0)]
    np.testing.assert_allclose(annual_yield, annual_yield.median(), atol=1e-6)
    pv = rates.PV_total.to_numpy()
    demand = (rates.EUI_el_total - rates.EUIev_el).to_numpy()
    user = rates.EUI_plugAuxLight.to_numpy()
    physical = np.column_stack([specific, rates.PV_module_area / rates.NFA_total, pv,
                                rates.PV_total_direct, rates.PV_to_Egrid])
    for i, key in enumerate(keys):
        cases = allocations[(allocations.library == "V7") &
                            (allocations.stock == key)].copy()
        assert len(cases) == 54
        lo, hi = w.iloc[:, 2*i:2*i+2].to_numpy().T
        fractions = (cases[names].to_numpy() - 25) / 30
        assert fractions.min() >= -1e-8 and fractions.max() <= 1+1e-8
        # Reconstruct the complete type distributions. Convert m² to building equivalents
        # via specific kWp and module m² per m² of NFA, never via annual generation.
        idx = pd.Index(names).get_indexer(geom)
        area = lo + fractions[:, idx] * (hi-lo)
        np.testing.assert_allclose(area.sum(axis=1), lo.sum(), atol=1e-4)
        values = area @ physical
        cases["GWp"] = values[:, 0] / 1e6
        cases["module_km2"] = values[:, 1] / 1e6
        cases["generation_TWh"] = values[:, 2] / 1e9
        cases["yield_kWh_kWp"] = annual_yield.median()
        adjusted = demand - cases.reduction_pct.to_numpy()[:, None] * user / 100
        net = pv - adjusted
        def aggregate(x):
            return np.einsum("ij,ij->i", area, x)
        cases["surplus_TWh"] = aggregate(net.clip(min=0)) / 1e9
        cases["deficit_TWh"] = aggregate((-net).clip(min=0)) / 1e9
        np.testing.assert_allclose(aggregate(net > 0) * 100 / lo.sum(), cases.positive_pct, atol=1e-6)
        np.testing.assert_allclose(cases.surplus_TWh, cases.deficit_TWh, atol=1e-7)
        np.testing.assert_allclose(cases.generation_TWh, cases.demand_TWh, atol=1e-7)
        # Original hourly self-use indicators apply only to unmodified loads.
        original = cases.reduction_pct.eq(0)
        cases["direct_TWh"] = np.where(original, values[:, 3]/1e9, np.nan)
        cases["export_TWh"] = np.where(original, values[:, 4]/1e9, np.nan)
        cases["direct_pct"] = 100 * cases.direct_TWh / cases.generation_TWh
        np.testing.assert_allclose((cases.direct_TWh+cases.export_TWh)[original],
                                   cases.generation_TWh[original], atol=1e-7)
        outputs.append(cases.drop(columns=names+["fixed_area_gap_TWh"]))
    out = pd.concat(outputs, ignore_index=True)
    by_set = out.groupby(["library","stock","setting"])[["GWp","module_km2","generation_TWh"]]
    assert (by_set.max() - by_set.min()).to_numpy().max() < 1e-6
    return out

def balance_curves():
    """Invert the saved V7 allocations at common sector balances, then take quantiles.

    Each stock starts at P30 (25% equipped). Reconstruct the path towards P00
    (55%) from its eight marginal yields and positive-area increments. The
    ordering and ties follow geometry_tests. Never extrapolate a stock.
    """
    drivers = pd.read_csv(TABLES / "geometry_margins.csv").query("library == 'V7'")
    saved = pd.read_csv(TABLES / "geometry_priority.csv").query("library == 'V7'")
    areas = pd.read_csv(TABLES / "user_electricity_area.csv")
    areas = areas.query("library == 'V7' and family == @MATRIX").copy()
    areas["stock"] = areas.scenario.str.rsplit("_", n=1).str[0]
    areas["setting"] = areas.reduction_pct.astype(str).where(areas.test.eq("Uniform reduction"), "Transition")
    areas = areas.set_index(["setting", "stock", "pv"])
    targets = np.linspace(-4, 4, 81)
    samples = []
    for setting, strategies in [("0.0", ["Uniform"]), ("Transition", list(PRIORITY))]:
        for stock, g in drivers[drivers.setting.eq(setting)].groupby("stock"):
            start, end = [areas.loc[setting, stock, pv] for pv in ("P30", "P00")]
            np.testing.assert_allclose(g.million_m2.sum(), start.area)
            extra = .30 * g.million_m2.to_numpy()
            energy = extra * g.kWh_per_equipped_m2.to_numpy() / 1000
            positive = extra * g.positive_per_equipped_pct.to_numpy() / start.area
            np.testing.assert_allclose([start.gap + energy.sum(), start.positive_pct + positive.sum()],
                                       [end.gap, end.positive_pct], atol=1e-6)
            storeys = g.geometry.str.extract(r"_(\d+)G$", expand=False).astype(int).to_numpy()
            scores = {"Uniform": np.zeros_like(storeys), "Low-rise": -storeys, "Tall": storeys}
            if start.gap > targets.min() or end.gap < targets.max():
                raise ValueError(f"{stock}: balance outside modelled interval")
            for strategy in strategies:
                # The same-storey group receives one common fraction of its increment.
                levels = np.unique(scores[strategy])[::-1]
                groups = levels[:, None] == scores[strategy]
                y = start.gap + np.r_[0, np.cumsum(groups @ energy)]
                x = start.positive_pct + np.r_[0, np.cumsum(groups @ positive)]
                if not (np.diff(y) > 0).all():
                    raise ValueError(f"{stock}: non-increasing PV output")
                expected = saved.loc[(saved.stock == stock) & (saved.setting == setting)
                                     & (saved.strategy == strategy), "positive_pct"].item()
                np.testing.assert_allclose(np.interp(0, y, x), expected, atol=1e-6, rtol=0)
                samples.extend((setting, strategy, value, share)
                               for value, share in zip(targets, np.interp(targets, y, x)))
    frame = pd.DataFrame(samples, columns=["setting", "strategy", "balance_TWh", "positive_pct"])
    groups = frame.groupby(["setting", "strategy", "balance_TWh"]).positive_pct
    if len(groups) != 4*len(targets) or not groups.size().eq(48).all():
        raise ValueError("Expected 48 stocks at every plotted balance")
    result = groups.agg(["min", "median", "max"]).reset_index()
    result.to_csv(TABLES / "balance_curves_v7.csv", index=False, float_format="%.8f")
    return result


@styled
def balance_figure(curves):
    """Median surplus-producing NFA at a given balance, not a fit to pooled points."""
    fig = plt.figure(figsize=(11.8, 8.6), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], hspace=.1, wspace=.06)
    axes = [fig.add_subplot(grid[0, i]) for i in range(2)]
    panels = [
        ("A   Uniform rooftop PV allocation", [
            ("Transition", "Uniform", "Adjusted to 30 TWh/year", TEAL, "o", "-"),
            ("0.0", "Uniform", "Original V7 loads", PURPLE, "s", "--")]),
        ("B   Building demand of 30 TWh/year", [
            ("Transition", k, label, PRIORITY[k], mark, line)
            for k, label, mark, line in zip(PRIORITY, ["Low-rise first", "Uniform", "Taller buildings first"],
                                            ["^", "o", "s"], ["--", "-", "-."])])]
    for ax, (title, series) in zip(axes, panels):
        ax.set_title(title, loc="left")
        ax.axhline(0, color=INK, lw=1.15)
        ax.text(.018, .515, "Balance", transform=ax.transAxes, fontsize=9, va="bottom")
        ax.grid(axis="y")
        ax.set(ylim=(-4.2, 4.2), yticks=range(-4, 5, 2), xlim=(25, 45),
               xticks=range(25, 46, 5))
        for setting, strategy, label, color, marker, ls in series:
            s = curves[(curves.setting == setting) & (curves.strategy == strategy)]
            x = s.loc[s.balance_TWh.eq(0), "median"].item()
            ax.fill_betweenx(s.balance_TWh, s["min"], s["max"], color=color, alpha=.19, lw=0)
            ax.plot(s["median"], s.balance_TWh, color=color, lw=2.1, ls=ls, label=label)
            ax.scatter(x, 0, c=color, marker=marker, s=60, edgecolors="white", zorder=5)
            ax.annotate(f"{x:.1f}%", (x, 0), xytext=(0, 10 if strategy != "Uniform" else -18),
                        textcoords="offset points", ha="center", color=color, weight="bold",
                        bbox=dict(boxstyle="round,pad=.15", facecolor="white", edgecolor="none"))
        ax.legend(loc="upper left", handlelength=2.1, fontsize=9)
    axes[0].set_ylabel("Annual electricity balance (TWh/year)")
    for ax in axes:
        ax.set_xlabel("Net floor area with an electricity surplus (%)")

    thresholds = pd.read_csv(TABLES / "user_electricity_threshold.csv")
    original = thresholds[thresholds.reduction_pct.eq(0)]
    depth = pd.read_csv(TABLES / "roof_depth.csv")
    ax = fig.add_subplot(grid[1, 0])
    ax.set_title("C   Equipped area at original demand", loc="left")
    ax.axvspan(100, 114, color="#F8E9E1")
    ax.axvline(100, ls="--", color=ORANGE, lw=1.2)
    ax.grid(axis="x")
    for j, level in enumerate([30, None, 70, 90]):
        values = (original.pv_equipped_pct if level is None else
                  depth.loc[depth.coverage_pct.eq(level), "required_pct"])
        mid = values.median()
        colour = ORANGE if mid > 100 else PURPLE if level is None else BLUE
        ax.barh(j, mid, height=.42, color=colour, alpha=.19)
        ax.plot([values.min(), values.max()], [j, j], color=colour, lw=3)
        ax.scatter(mid, j, s=52, color=colour, zorder=3)
        ax.text(mid-(10 if mid>100 else 4), j, f"{mid:.1f}%", ha="right", va="center", weight="bold", color=INK)
        if mid > 100:
            ax.text(4, j, "Full uptake falls short", va="center", color=ORANGE, weight="bold")
    ax.set(yticks=range(4), yticklabels=["30%", "Mix", "70%", "90%"], ylim=(3.6,-.6),
           ylabel="Roof coverage", xlabel="Required net floor area with PV (%)",
           xlim=(0,114), xticks=range(0,101,20))

    # At zero annual balance, rooftop output equals gross building demand for each stock.
    ax = fig.add_subplot(grid[1, 1])
    ax.set_title("D   Model minus projection at annual balance", loc="left")
    ref = national().set_index("Szenario").loc[[TRANSITION, "wam_2023", "wam_2025", "wem_2023", "wem_2025"]]
    ax.axvline(0, ymax=.85, lw=1, color=INK)
    ax.grid(axis="x")
    for field, offset, colour, marker, name in [
            ("Gebäudestrom", -.16, PURPLE, "s", "Building demand"),
            ("PV national", .16, TEAL, "o", "Rooftop PV vs national PV")]:
        for j, reference in enumerate(ref[field]):
            delta = original.demand - reference
            y = j + offset
            ax.plot([delta.min(),delta.max()], [y,y], color=colour, lw=2)
            ax.scatter(delta.median(), y, color=colour, marker=marker, s=40,
                       label=name if j==0 else None, zorder=4)
            ax.text(delta.max()+.55, y, f"{delta.median():+.2f}", va="center", color=colour,
                    weight="bold", fontsize=9, bbox=dict(facecolor="white",edgecolor="none",pad=.4))
    ax.set(yticks=range(5), yticklabels=["Transition", "WAM 2023", "WAM 2025", "WEM 2023", "WEM 2025"],
           xlim=(-10,27), ylim=(4.55,-1.18), xlabel=f"Difference (TWh/year)  ·  Median demand = PV = {original.demand.median():.2f} TWh/year")
    ax.legend(loc="upper left", ncol=2, columnspacing=.7, handletextpad=.3, frameon=True, facecolor="white", framealpha=1, edgecolor="none")
    return save(fig, "balance_curves_v7")

def detached_mapping(areas, snapshot):
    """Split the detached proxy within each identical V7 stratum, without refitting stocks."""
    cohorts = pd.read_csv(snapshot / "Herkunftskohorten.csv", sep=";")
    houses = cohorts[cohorts.geometry.eq("EFH_2G")]
    assert houses.use.eq("Wohngebäude mit einer Wohnung").all()
    one = houses.loc[houses.storey.eq("1 Geschoß"), "ngf"].sum()
    fraction = one / houses.ngf.sum()
    original = areas.filter(regex="^T2040_").copy()
    # Include historical configurations no longer present in any future allocation.
    original = pd.concat([original,
                          weights(snapshot.name).rename("reference")], axis=1).fillna(0)
    detached = original.index.str.startswith("EFH_2G|")
    assert not original.index.str.startswith("EFH_1G|").any()
    moved = original.loc[detached] * fraction
    np.testing.assert_allclose(moved.reference.sum(), one, rtol=0, atol=.01)
    split = original.copy()
    split.loc[detached] -= moved
    split = pd.concat([split, moved.rename(index=lambda k: k.replace("EFH_2G|", "EFH_1G|"))])
    np.testing.assert_allclose(original.sum(), split.sum(), rtol=0, atol=.01)
    rates = configuration_rates()
    pv = pd.read_parquet(SIMULATION, columns=["scenario_name", "PV_kWp", "NFA_total"])
    pv.index = pv.scenario_name.str.replace(" ", "", regex=False)
    capacity = pv.PV_kWp / pv.NFA_total
    meta = pd.read_csv(TABLES / "electricity_ledger.csv").query("family == @MATRIX")
    outputs = []
    for name, frame in [("Baseline", original), ("Split", split)]:
        w = frame.drop(columns="reference")
        values = rates.loc[w.index]
        ledger = meta.copy()
        ledger["balance_TWh"] = ledger.scenario.map(w.T @ (values.PV_total-values.demand) / 1e9)
        _, stock = stock_diagnostics(ledger.drop(columns=["demand_TWh", "rooftop_TWh"]), w)
        tests, _ = user_electricity(stock)
        _, crossings = user_balance_thresholds(stock, tests, w)
        ref = crossings[crossings.reduction_pct.eq(0) | crossings.test.eq("Transition demand")]
        priority, _ = geometry_tests(w, ref)
        result = priority.query("setting == 'Transition'").pivot(
            index="stock", columns="strategy", values="positive_pct")[["Tall", "Low-rise"]]
        result["difference_pp"] = result.Tall - result["Low-rise"]
        point = ref[ref.reduction_pct.eq(0)].set_index(ref[ref.reduction_pct.eq(0)].low.str[:-4])
        result = result.join(point[["demand", "pv_equipped_pct", "positive_pct"]])
        full = roof_depth(w).query("coverage_pct == 30").set_index("stock")
        result["PV30_gap_TWh"] = full.all_equipped_TWh - full.demand_TWh
        result["reference_GWp"] = frame.reference @ capacity.loc[frame.index] / 1e6
        result["reference_PV_TWh"] = frame.reference @ rates.loc[frame.index].PV_total / 1e9
        result["P00_GWp"] = (w.T @ capacity.loc[w.index] / 1e6).reindex(result.index+"_P00").values
        result["redistributed_million_m2"] = moved.sum().reindex(result.index+"_P00").values / 1e6 if name=="Split" else 0
        outputs.append(result.assign(mapping=name).reset_index())
    return pd.concat(outputs, ignore_index=True).rename(columns={"demand":"demand_TWh"})
