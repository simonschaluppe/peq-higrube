"""Annual comparisons. All energy flows in TWh/year, except explicit PJ inputs."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
FIGURES = ROOT / "results/figures"
MATRIX = "National matrix"
TRANSITION = "transition_2040"
KEY = ["family", "scenario"]
SITES = ["ground", "developed", "linear", "floating"]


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


def save(fig, name):
    with plt.rc_context({"svg.hashsalt": name, "svg.fonttype": "none"}):
        fig.savefig(FIGURES / (name + ".svg"), metadata={"Date": None}, bbox_inches="tight")
    path = FIGURES / (name + ".svg")
    lines = path.read_text(encoding="utf8").splitlines()
    path.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf8")
    return fig


def pathways(data):
    """Projections enter as separate constraints on the two axes."""
    fig, ax = plt.subplots(figsize=(9, 5.5), layout="constrained")
    ref = national()
    cases = data[data.Szenario.eq(TRANSITION)]
    symbols = {"P00": ("o", "#006e75", "45%"), "P15": ("s", "#995200", "60%"),
               "P30": ("^", "#455bab", "75%")}
    for code, (mark, colour, label) in symbols.items():
        g = cases[cases.pv.eq(code)]
        ax.scatter(g.demand_TWh, g.rooftop_TWh, c=colour, marker=mark, s=22, alpha=.68,
                   label=label + " without PV")
    named = cases[cases.family.eq("National pathway")].set_index("scenario")
    for case, label, offset in [
        ("Transition_2040_v4_2_HighDH", "Main", (-40, 13)),
        ("Paper_2040_Effizienz", "Efficiency", (10, -5)),
        ("Paper_2040_Fernwaerme", "District heat", (10, -25)),
        ("Paper_2040_Elektrifizierung", "Heat pumps", (-32, 13))]:
        point = named.loc[case, ["demand_TWh", "rooftop_TWh"]].astype(float)
        ax.scatter(*point, marker="D", s=38, c="white", edgecolor="black", zorder=5)
        ax.annotate(label, point, xytext=offset, textcoords="offset points", fontsize=9,
                    arrowprops=dict(arrowstyle="-", lw=.65), zorder=6)
    for name, demand, _, pv, _ in ref.itertuples(index=False, name=None):
        ax.axvline(demand, color="#939ca3", lw=.85, ls=":", zorder=0)
        ax.text(demand, 6, name.replace("_", " ").replace("transition", "Transition").upper(),
                fontsize=8, rotation=90, ha="right", color="#3d4851")
    limits = pd.read_csv(ROOT / "inputs/pv_sites.csv").other_total.dropna()
    target = ref.loc[ref.Szenario.eq(TRANSITION), "PV national"].item()
    ax.axhspan(target-limits.max(), target-limits.min(), color="#e1efe9", zorder=-2)
    ax.text(30.35, 19, "Transition residual\nfor buildings", fontsize=9, color="#215f55")
    ax.set(xlim=(29, 42.6), ylim=(5, 46), xlabel="Gross building electricity demand (TWh/year)",
           ylabel="Modelled rooftop generation (TWh/year)")
    ax.legend(loc="upper center", bbox_to_anchor=(.5, 1.12), ncol=3, frameon=False, fontsize=9)
    return save(fig, "electricity_pathways")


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
            ["#16697a", "#78aa88", "#f3bb64", "#795984"]):
        ax.barh(y, g[field], left=left, color=colour, height=.73, label=label)
        left += g[field].to_numpy()
    target = g["PV national"].unique().item()
    ax.axvline(target, color="#182c37", ls="--", lw=1.4)
    for pos, gap in zip(y, g.gap):
        ax.text(76, pos, f"{-gap:+.1f}", va="center", ha="right", fontsize=9)
    ax.text(76, -.93, "Δ", ha="right")
    ax.text(target + 1, -.93, f"Transition   {target:.1f}", ha="left", fontsize=9)
    ax.set_yticks(y, [f"{pct}%    {s}" for pct, s in zip(np.repeat([45, 60, 75], 3), g.case)])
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
