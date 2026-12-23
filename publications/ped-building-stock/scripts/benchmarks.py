"""Annual comparisons. All energy flows in TWh/year, except explicit PJ inputs."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from figure_style import ROOT, TABLES, styled, save, PRIORITY, ORANGE, TEAL, PURPLE, SITE, INK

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


def end_uses():
    """Reconcile the five modelled electricity end uses for each matrix row."""
    data = pd.read_csv(TABLES / "matrix_annual_energy.csv.gz")
    names = {"Endenergie " + k: v for k, v in zip(
        ["Nutzerstrom", "Heizen", "Kühlen", "Warmwasser", "Lüftung"],
        ["user", "heating", "cooling", "dhw", "ventilation"])}
    el = data[data.Kategorie.eq("Strom ohne Mobilität") & data.Kennwert.isin(names)]
    final = data[data.Kategorie.eq("SUMME ohne Umgebungswärme") & data.Kennwert.eq("Endenergie")]
    assert el.Einheit.eq("GWh/a").all() and final.Einheit.eq("GWh/a").all()
    uses = el.pivot(index="Szenario_ID", columns="Kennwert", values="Wert").rename(columns=names) / 1000
    uses["electricity"] = uses.sum(axis=1)
    uses["final"] = final.set_index("Szenario_ID").Wert / 1000
    assert len(uses) == 144 and not uses.isna().any().any()
    return uses.rename_axis("scenario")


def reconcile(pairs, uses):
    data = pairs.merge(national()[["Szenario", "Österreich", "Endenergie Gebäude"]],
                       on="Szenario", validate="m:1")
    matrix = data[data.family.eq(MATRIX)]
    np.testing.assert_allclose(matrix.demand_TWh, uses.loc[matrix.scenario, "electricity"], atol=1e-5)
    totals = [uses.final]
    for file in ["stock_sensitivities_2040", "crossed_stock_cases"]:
        totals.append(pd.read_csv(TABLES / (file + ".csv"), index_col="scenario").final_TWh_a)
    final = pd.concat(totals)
    assert final.groupby(level=0).nunique().max() == 1
    data["final_TWh"] = data.scenario.map(final.groupby(level=0).first())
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
    sites["known_total"] = sites[SITES].sum(axis=1)
    sites["rounding"] = sites.other_total - sites.known_total
    assert sites.rounding.dropna().abs().max() < 0.11
    cols = KEY + ["pv", "Szenario", "PV national", "rooftop_TWh", "remaining_national_PV_TWh"]
    out = data[cols].merge(sites, how="cross")
    # Keep reported totals for UBA. FHTW rows omit floating and unallocated legacy PV.
    other = out.other_total.fillna(out.known_total)
    out["roof_needed_signed"] = out["PV national"] - other
    out["roof_needed"] = out.roof_needed_signed.clip(lower=0)
    out["gap"] = out.remaining_national_PV_TWh - other
    out["ground_signed"] = out.remaining_national_PV_TWh - (other - out.ground)
    out["ground_needed"] = out.ground_signed.clip(lower=0)
    out["ground_margin"] = out.ground - out.ground_needed
    # Conditional site equivalent, not new land uptake. Schönkirchen, 2022.
    out["site_MWp"] = out.ground_needed * 1000 / (15.84 / 15.32)
    out["site_ha"] = out.site_MWp / (15.32 / 13.3)
    np.testing.assert_allclose(out.gap, out.roof_needed_signed - out.rooftop_TWh, atol=1e-9)
    np.testing.assert_allclose(out.gap, out.ground_signed - out.ground, atol=1e-9)
    assert len(out) == 6 * len(data) and not out.duplicated(KEY + ["Szenario", "case"]).any()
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
    """Projections enter as separate constraints on the two axes."""
    fig, ax = plt.subplots(figsize=(9, 5.5), layout="constrained")
    ref = national()
    cases = data[data.Szenario.eq(TRANSITION)]
    symbols = {"P00": ("o", TEAL, "45%"), "P15": ("s", ORANGE, "60%"),
               "P30": ("^", PURPLE, "75%")}
    for code, (mark, colour, label) in symbols.items():
        g = cases[cases.family.eq(MATRIX) & cases.pv.eq(code)]
        assert len(g) == 48
        ax.scatter(g.demand_TWh, g.rooftop_TWh, c=colour, marker=mark, s=22, alpha=.68,
                   label=label + " without PV")
    named = cases[cases.family.eq("National pathway")].set_index("scenario")
    for case, label, offset in [
        ("Transition_2040_v4_2_HighDH", "Main", (-40, 13)),
        ("Paper_2040_Effizienz", "Efficiency", (10, -5)),
        ("Paper_2040_Fernwaerme", "District heat", (10, -25)),
        ("Paper_2040_Elektrifizierung", "Electrification", (-53, 13))]:
        point = named.loc[case, ["demand_TWh", "rooftop_TWh"]].astype(float)
        ax.scatter(*point, marker="D", s=38, c="white", edgecolor="black", zorder=5)
        ax.annotate(label, point, xytext=offset, textcoords="offset points", fontsize=9,
                    arrowprops=dict(arrowstyle="-", lw=.65), zorder=6)
    for name, demand, _, pv, _ in ref.itertuples(index=False, name=None):
        ax.axvline(demand, color="#939ca3", lw=.85, ls=":", zorder=0)
        ax.text(demand, 5.7, name.replace("_", " ").replace("transition", "Transition").upper(),
                fontsize=9, rotation=90, ha="right", color=INK)
    limits = pd.read_csv(ROOT / "inputs/pv_sites.csv").other_total.dropna()
    target = ref.loc[ref.Szenario.eq(TRANSITION), "PV national"].item()
    ax.axhspan(target-limits.max(), target-limits.min(), color="#e1efe9", zorder=-2)
    ax.text(30.35, 19, "Transition residual\nfor buildings", fontsize=9, color="#215f55")
    ax.set(xlim=(29, 42.6), ylim=(5, 46), xlabel="Gross building electricity demand (TWh/year)",
           ylabel="Modelled rooftop generation (TWh/year)")
    ax.scatter([], [], marker="D", s=38, c="white", edgecolor=INK, label="Four pathways")
    ax.plot([], [], ls=":", color=INK, label="National projections")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, 1.12), ncol=5, frameon=False, fontsize=8.5, columnspacing=1.1)
    return save(fig, "electricity_pathways")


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
    ax.text(76, -.93, "Δ", ha="right")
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


MODEL = ROOT / "../../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
LOADS = ["EUI_plugloads", "EUI_lighting", "EUI_auxiliary"]
MAIN = "Transition_2040_v4_2_HighDH"


def _simulation_source(version):
    from io import BytesIO
    import subprocess
    path = f"data/simulation/scenarios_v{version}.parquet"
    source = MODEL / path
    if version != 4:
        assert version in (5, 6)
        blob = "cca55ea:Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/" + path
        source = BytesIO(subprocess.check_output(["git", "show", blob], cwd=ROOT))
    return source


def configuration_rates(version=4):
    """Fixed simulation snapshots. Later versions are diagnostic reweightings only."""
    cols = ["scenario_name", "PV_total", "EUI_el_total", "EUIev_el", "EUI_plugAuxLight"] + LOADS
    sim = pd.read_parquet(_simulation_source(version), columns=cols).set_index("scenario_name")
    sim.index = sim.index.str.replace(" ", "", regex=False)
    assert sim.index.is_unique and sim.notna().all().all()
    np.testing.assert_allclose(sim[LOADS].sum(axis=1), sim.EUI_plugAuxLight, atol=1e-6)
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


def by_geometry(sim, w):
    rates = sim.loc[w.index]
    area = rates.mul(w, axis=0).groupby(w.index.str.split("|").str[0]).sum() / 1e9
    area["area"] *= 1000  # million square metres
    area["positive"] *= 1000
    area["sector"] = np.where(area.index.str.startswith("NiWo"), "Non-residential", "Residential")
    return area.rename_axis("geometry").reset_index()


def stock_diagnostics(ledger, uses, *, check_v6=False):
    """Audit the original stocks against the saved annual results before interpolation."""
    sim = configuration_rates()
    cases = ledger[ledger.family.isin([MATRIX, "National pathway"])]
    areas = pd.read_csv(TABLES / "matrix_inputs.csv", sep=";", index_col="ID").Ziel_NGF_m2
    parts = []
    alternate = []
    if check_v6:
        v6 = configuration_rates(6)
    for case in cases.scenario:
        w = weights(case)
        if case in areas:
            np.testing.assert_allclose(w.sum(), areas[case], rtol=0, atol=1)
        parts.append(by_geometry(sim, w).assign(scenario=case))
        if check_v6:
            alternate.append(by_geometry(v6, w).assign(scenario=case))
    geometry = pd.concat(parts, ignore_index=True)
    total = geometry.groupby("scenario").sum(numeric_only=True)
    total["positive_pct"] = 100 * total.positive / total.area
    total["gap"] = total.surplus - total.deficit
    stock = cases.rename(columns={"area":"area_code"}).join(total, on="scenario", validate="1:1")
    for x, y in [("demand", "demand_TWh"), ("PV_total", "rooftop_TWh"), ("gap", "balance_TWh")]:
        np.testing.assert_allclose(stock[x], stock[y], rtol=0, atol=1e-5)
    np.testing.assert_allclose(total.loc[uses.index, "EUI_plugAuxLight"], uses.user, atol=1e-5)
    if check_v6:
        alt = pd.concat(alternate, ignore_index=True).groupby("scenario").sum(numeric_only=True)
        alt["positive_pct"] = 100 * alt.positive / alt.area
        alt["gap"] = alt.surplus - alt.deficit
        fields = ["family","scenario","area_code","demolition","untreated","envelope","supply","pv"]
        alt = stock[fields].join(alt, on="scenario", validate="1:1")
        np.testing.assert_allclose(alt.area, stock.area)
        np.testing.assert_allclose(alt.PV_total, stock.PV_total, atol=1e-5)
        return geometry, stock, alt
    return geometry, stock


def version_check():
    """Compare configuration outputs for the same main V4 stock and same floor areas."""
    w = weights(MAIN)
    return pd.concat([by_geometry(configuration_rates(v), w).assign(version=v)
                      for v in (4, 5, 6)], ignore_index=True)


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
    assert len(a) == 48 and a.index.equals(b.index) and (a.gap < 0).all() and (b.gap >= 0).all()
    np.testing.assert_allclose(a.area, b.area)
    fraction = -a.gap / (b.gap - a.gap)
    out = pd.DataFrame(dict(low=a.scenario, high=b.scenario, high_weight=fraction))
    for col in ["positive_pct", "surplus", "deficit", "demand", "PV_total"]:
        out[col] = a[col] + fraction * (b[col] - a[col])
    out["no_pv_pct"] = start + (end - start) * fraction
    np.testing.assert_allclose(out.surplus, out.deficit)
    np.testing.assert_allclose(out.demand, out.PV_total)
    return out.reset_index()


def lower_pv():
    """Disjoint labels, four supply settings per path. Use actual cohort outputs."""
    c = pd.read_csv(TABLES / "pv_heat_sensitivity.csv")
    assert len(c) == 40 and not c.duplicated(list(c.columns[:4])).any()
    c["other_needed"] = 149 / 3.6 - c.pv_TWh
    c["building_range"] = c.pv_TWh.between(10.6, 16.5)
    c["other_range"] = c.other_needed.between(19.7, 30.5)
    c["trend_gap"] = c.other_needed - 28.3
    c["demand_gap"] = c.demand_TWh - 30
    return c


@styled
def balance_plot(stock, crossing, cohorts):
    """The shaded band shows the span of interpolated shares, not uncertainty."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.7), layout="constrained")
    m = stock[stock.family.eq(MATRIX)]
    for code, label, colour in zip(["P30", "P15", "P00"], ["75%", "60%", "45%"],
                                   [PURPLE, ORANGE, TEAL]):
        g = m[m.pv.eq(code)]
        a.scatter(g.positive_pct, g.gap, color=colour, label=label, s=18, alpha=.7)
    a.axhline(0, color="#3a454b", lw=.9, ls="--")
    a.axvspan(crossing.positive_pct.min(), crossing.positive_pct.max(), color="#e59348", alpha=.35)
    a.scatter(crossing.positive_pct, np.zeros(len(crossing)), s=15, color="#a12d13")
    a.set(xlabel="Floor area with annual electricity surplus (%)",
          ylabel="Rooftop PV less building demand (TWh/year)", ylim=(-23, 6))
    a.set_title("A   Annual building balance", loc="left")
    a.legend(title="Floor area without PV", fontsize=9, frameon=False, loc="upper left")
    a.annotate("38.75–39.19%", (39, 0), (32,-7), arrowprops={"arrowstyle":"->"}, fontsize=9)
    order = ["Stress", "Stress + retrofit", "Low", "Moderate", "Reference"]
    for path, marker, colour, offset in [("Main","o",TEAL,.12),("Efficiency","D",ORANGE,-.12)]:
        g = cohorts[cohorts.pathway.eq(path)].groupby("pv_path").pv_TWh.mean().reindex(order)
        b.scatter(g, np.arange(len(order))+offset, marker=marker, color=colour, label=path)
    b.axvspan(10.6, 16.5, color="#e1efe9", zorder=-1)
    b.axvline(149/3.6-28.3, color="#3a454b", ls=":", lw=1.1)
    b.set(yticks=np.arange(len(order)), yticklabels=order, xlabel="Rooftop PV (TWh/year)",
          ylim=(-.45, 4.65), xlim=(8,44))
    b.legend(frameon=False, loc="lower right", fontsize=9)
    b.set_title("B   Cohort allocations", loc="left")
    return save(fig, "annual_balance_threshold")


def diagnostic_exports(geometry, stock, versions, cohorts):
    crossings = pd.concat([break_even(stock, k).assign(interval=k) for k in ("P15", "P30")])
    for name, frame in {"stock_geometry_audit": geometry, "stock_surplus": stock,
                        "fixed_stock_versions": versions, "cohort_screen": cohorts,
                        "annual_balance_threshold": crossings}.items():
        frame.to_csv(TABLES / (name + ".csv"), index=False, float_format="%.9f")
    return balance_plot(stock, crossings[crossings.interval.eq("P15")], cohorts)

def profile_audit():
    """Paired V5/V6 configuration check, independent of stock weights."""
    fields = ["preset_recorded_plugloads", "preset_recorded_hulls",
              "preset_recorded_renovation", "preset_recorded_cooling_system",
              "Tsetheat_min", "Tsetcool_max", "UED_dhw", "EUI_plugAuxLight",
              "EUI_lighting", "PV_total"]
    old, new = [pd.read_parquet(_simulation_source(v), columns=["scenario_name"] + fields)
                .set_index("scenario_name", verify_integrity=True).sort_index() for v in (5, 6)]
    assert old.index.equals(new.index) and len(old) == 43200
    assert old.preset_recorded_plugloads.eq("Deklaration").all()
    assert new.preset_recorded_plugloads.eq("EAW-2025").all()
    changed = {}
    for key in fields:
        if key.startswith("preset_"):
            changed[key] = old[key].fillna("<none>").ne(new[key].fillna("<none>"))
        else:
            changed[key] = ~np.isclose(old[key], new[key], atol=1e-6, rtol=0)
    return pd.DataFrame(changed, index=new.index).groupby(
        new.index.str.split("|").str[0].rename("geometry")).sum()


def user_electricity(stock, alt):
    """Static 2040 user-load sensitivity for V4 and V6 at identical NFA weights."""
    target = national().set_index("Szenario").at[TRANSITION, "Gebäudestrom"]
    cols = KEY + ["demand", "EUI_plugAuxLight", "PV_total"]
    cases = pd.concat([frame[cols].assign(library=version)
                       for frame, version in [(stock, "V4"), (alt, "V6")]], ignore_index=True)
    cases = cases.rename(columns={"demand": "base_TWh", "EUI_plugAuxLight": "user_TWh",
                                  "PV_total": "roof_TWh"})
    assert not cases.duplicated(KEY + ["library"]).any()
    assert set(stock.scenario) == set(alt.scenario)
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
    assert summary.n.eq(144).all() and len(summary) == 10
    return data, summary


def user_balance_thresholds(stock, sensitivity, areas=None):
    """Reclassify each configuration after changing user loads, then mix matched stocks."""
    fields = KEY + ["area_code", "demolition", "untreated", "envelope", "supply", "pv"]
    meta = stock[fields].set_index("scenario")
    if areas is None:
        areas = pd.concat({k: weights(k) for k in meta.index}, axis=1).fillna(0)
    area = areas[meta.index].to_numpy().T
    totals = area.sum(axis=1)
    np.testing.assert_allclose(totals / 1e6, stock.area)
    records, thresholds = [], []
    for version in (4, 6):
        label = f"V{version}"
        rates = configuration_rates(version).loc[areas.index]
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
                reference = stock if version == 4 else pd.read_csv(TABLES / "fixed_stock_v6.csv")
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
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True, layout="constrained")
    fixed = crossings[crossings.test.eq("Uniform reduction")]
    for ax, version in zip(axes, ["V4", "V6"]):
        groups = fixed[fixed.library.eq(version)].groupby("reduction_pct")
        for field, colour, marker, label in [
            ("fixed_mix_positive_pct", PURPLE, "s", "Original PV allocation"),
            ("positive_pct", TEAL, "o", "Rebalanced PV allocation")]:
            band = groups[field].agg(["min", "median", "max"])
            ax.fill_between(band.index, band["min"], band["max"], color=colour, alpha=.14)
            ax.plot(band.index, band["median"], marker=marker, color=colour, label=label)
        ax.set(title=version, xticks=band.index, xlabel="Reduction in user electricity (%)")
        ax.grid(axis="y", alpha=.2)
    axes[0].set_ylabel("Floor area with annual electricity surplus (%)")
    axes[1].legend(frameon=False, loc="upper left", fontsize=9)
    return save(fig, "user_electricity_threshold")


def _priority_mix(capacity, target, score):
    """Fill higher-scoring geometries first. Equal scores share a common fraction."""
    assert capacity.min() > 0 and 0 <= target <= capacity.sum() + 1e-8
    ahead = (score[:, None] < score[None, :]) @ capacity
    tied = (score[:, None] == score[None, :]) @ capacity
    fraction = np.clip((target - ahead) / tied, 0, 1)
    np.testing.assert_allclose(fraction @ capacity, target, atol=1e-8)
    return fraction


def geometry_tests(areas=None):
    """Reallocate PV within each geometry's P30–P00 segment, with V4 stock weights."""
    cases = pd.read_csv(TABLES / "stock_surplus.csv")
    cases = cases[cases.family.eq(MATRIX)]
    ref = pd.read_csv(TABLES / "user_electricity_threshold.csv")
    if areas is None:
        areas = pd.concat({k: weights(k) for k in cases.scenario}, axis=1).fillna(0)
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
    for version in (4, 6):
        label = f"V{version}"
        rates = configuration_rates(version).loc[w.index]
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
    assert len(result) == 2*48*6*9 and not result.duplicated(["library","stock","setting","strategy"]).any()
    return result, pd.DataFrame(drivers, columns=["library","stock","setting","geometry",
        "million_m2","kWh_per_equipped_m2","positive_per_equipped_pct"])


@styled
def geometry_figure(results):
    """Show paired comparisons at annual balance and unchanged equipped NFA."""
    data = results.query("library=='V6' and setting=='Transition'")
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


def capacity_check(areas=None):
    """Independently recover installed stock capacity and panel area from type-level fields."""
    allocations = pd.read_csv(TABLES / "geometry_priority.csv", dtype={"setting": str})
    keys = sorted(allocations.stock.unique())
    endpoints = [k + suffix for k in keys for suffix in ("_P30", "_P00")]
    if areas is None:
        areas = pd.concat({k: weights(k) for k in endpoints}, axis=1).fillna(0)
    w = areas[endpoints].loc[lambda a: a.max(axis=1) > 0]
    assert w.index.str.contains(r"\|noFlex\|").all()
    geom = w.index.str.split("|").str[0]
    names = sorted(set(geom))
    columns = ["scenario_name", "NFA_total", "PV_efficiency", "PV_kWp", "PV_module_area", "PV_total",
               "PV_total_direct", "PV_total_flex", "PV_to_Egrid", "EUI_el_total",
               "EUIev_el", "EUI_plugAuxLight"]
    outputs = []
    for version in (4, 6):
        rates = pd.read_parquet(_simulation_source(version), columns=columns).set_index("scenario_name")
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
            cases = allocations[(allocations.library == f"V{version}") &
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
    """Invert the saved V6 allocations at common sector balances, then take quantiles.

    Each stock starts at P30 (25% equipped). Reconstruct the path towards P00
    (55%) from its eight marginal yields and positive-area increments. The
    ordering and ties follow geometry_tests. Never extrapolate a stock.
    """
    drivers = pd.read_csv(TABLES / "geometry_margins.csv").query("library == 'V6'")
    saved = pd.read_csv(TABLES / "geometry_priority.csv").query("library == 'V6'")
    areas = pd.read_csv(TABLES / "user_electricity_area.csv")
    areas = areas.query("library == 'V6' and family == @MATRIX").copy()
    areas["stock"] = areas.scenario.str.rsplit("_", n=1).str[0]
    areas["setting"] = areas.reduction_pct.astype(str).where(areas.test.eq("Uniform reduction"), "Transition")
    areas = areas.set_index(["setting", "stock", "pv"])
    targets = np.linspace(-5, 5, 101)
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
    result.to_csv(TABLES / "balance_curves_v6.csv", index=False, float_format="%.8f")
    return result


@styled
def balance_figure(curves):
    """Median surplus-producing NFA at a given balance, not a fit to pooled points."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.65), sharex=True, sharey=True,
                            layout="constrained")
    panels = [
        ("A   Uniform rooftop PV allocation", [
            ("Transition", "Uniform", "Adjusted to 30 TWh/year", TEAL, "o", "-"),
            ("0.0", "Uniform", "Original V6 loads", PURPLE, "s", "--")]),
        ("B   Building demand of 30 TWh/year", [
            ("Transition", k, label, PRIORITY[k], mark, line)
            for k, label, mark, line in zip(PRIORITY, ["Low-rise first", "Uniform", "Tall first"],
                                            ["^", "o", "s"], ["--", "-", "-."])])]
    for ax, (title, series) in zip(axes, panels):
        ax.set_title(title, loc="left")
        ax.axhline(0, color=INK, lw=1.15)
        ax.grid(axis="y")
        ax.set(ylim=(-5.2, 5.2), yticks=range(-4, 5, 2), xlim=(25, 45),
               xticks=range(25, 46, 5))
        for setting, strategy, label, color, marker, ls in series:
            s = curves[(curves.setting == setting) & (curves.strategy == strategy)]
            x = s.loc[s.balance_TWh.eq(0), "median"].item()
            ax.fill_betweenx(s.balance_TWh, s["min"], s["max"], color=color, alpha=.12, lw=0)
            ax.plot(s["median"], s.balance_TWh, color=color, lw=2.1, ls=ls, label=label)
            ax.scatter(x, 0, c=color, marker=marker, s=60, edgecolors="white", zorder=5)
            ax.annotate(f"{x:.1f}%", (x, 0), xytext=(0, 10 if strategy != "Uniform" else -18),
                        textcoords="offset points", ha="center", color=color, weight="bold",
                        bbox=dict(boxstyle="round,pad=.15", facecolor="white", edgecolor="none"))
        ax.legend(loc="upper left", handlelength=2.1, fontsize=9)
    axes[0].set_ylabel("Annual electricity balance (TWh/year)")
    fig.supxlabel("Net floor area with an annual electricity surplus (%)", fontsize=10)
    return save(fig, "balance_curves_v6")
