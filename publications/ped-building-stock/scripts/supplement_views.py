"""Supplementary V7 plots and leave-one-geometry-out regression diagnostics."""
from zipfile import ZipFile

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

from figure_style import (BLUE, ENVELOPE, INK, ORANGE, PALE, PURPLE, TABLES,
                          TEAL, styled, save)

# Paper-specific signal shades based on PEI_sub_flex in PEXL 1.13.1_dev.
# The separate final-energy fields VRGrid_to_min and VRGrid_to_flex have
# #FAF2BF and #FFFFFF in CHART_metadata.csv, respectively.
MINIMUM, FLEX = "#E6F283", "#647911"
PACKAGES = {"Neu_20cm": ("20 cm", ENVELOPE["20 cm"]), "Neu_30cm": ("30 cm", ENVELOPE["30 cm"])}
# Matplotlib normalises the longest dimension of each marker. Correct its
# area so equal NFA gives equal ink area even for triangles and diamonds.
PUMPS = {
    "WP_Luft": ("Air", BLUE, "o", np.pi / 4),
    "WP_Wasser": ("Groundwater", TEAL, "s", 1.0),
    "WP_Sole": ("Ground", ORANGE, "^", .5),
    "WP_Sole_fc": ("Ground + free cooling", PURPLE, "D", 1.0),
}


@styled
def balance_clouds(balances=None):
    """Use the V7 catalogue, or the same corrected columns from notebook 03."""
    if balances is None:
        with ZipFile(TABLES / "PED-catalogue-v7.zip") as archive:
            with archive.open("configurations.csv") as f:
                balances = pd.read_csv(f, float_precision="round_trip",
                                       usecols=["roof_pv", "electricity_balance", "primary_balance"])
        balances = balances.rename(columns={"electricity_balance": "strom_saldo",
                                             "primary_balance": "pe_saldo"})
        balances["PV_roof_share"] = balances.roof_pv.str[2:].astype(int) / 100
    assert len(balances) == 43200
    ref = pd.read_csv(TABLES / "energy_balances_by_archetype_summary.csv")
    totals = ref[ref.gruppierung == "PV_roof_share"].set_index("auspraegung")
    states = [("Both", TEAL), ("Electricity only", PURPLE),
              ("Primary only", "#A06A0D"), ("Neither", "#758A9C")]
    fig, axes = plt.subplots(2, 2, figsize=(7.1, 7.65), sharex=True, sharey=True)
    fig.subplots_adjust(left=.126, right=.987, top=.938, bottom=.088, hspace=.135, wspace=.105)
    limits = (-600, 350)
    ticks = [-600, -400, -200, 0, 200]
    # The sole omitted tail is below the lower y bound. Tally it without
    # moving observations onto the axes or excluding them from the counts.
    for i, (ax, coverage) in enumerate(zip(axes.flat, [0., .3, .7, .9])):
        group = balances[balances.PV_roof_share == coverage].sort_values(["strom_saldo", "pe_saldo"])
        x, y = group.strom_saldo, group.pe_saldo
        assert len(group) == 10800 and x.between(*limits).all() and y.le(limits[1]).all()
        outside = y.lt(limits[0])
        outcome = np.select([(x > 0) & (y > 0), x > 0, y > 0], [0, 1, 2], default=3)
        counts = np.bincount(outcome, minlength=4)
        np.testing.assert_array_equal(counts, totals.loc[str(coverage), [
            "n_beide", "n_nur Strom", "n_nur Primärenergie", "n_keines"]].to_numpy(dtype=int))
        ax.set(xlim=limits, ylim=limits, xticks=ticks, yticks=ticks, aspect="equal")
        ax.tick_params(labelsize=8, pad=3)
        ax.grid(lw=.45)
        for k in [3, 1, 0, 2]:
            show = (outcome == k) & ~outside
            ax.scatter(x[show], y[show], c=states[k][1], s=2.2, lw=0,
                       alpha=.62, rasterized=True, zorder=2)
        ax.axhline(0, color=INK, lw=.7)
        ax.axvline(0, color=INK, lw=.7)
        ax.set_title(f"{'ABCD'[i]}   {coverage:.0%} roof coverage", loc="left", fontsize=10, pad=7)
        ax.text(1, 1.035, f"{outside.sum():,} below −600", transform=ax.transAxes,
                ha="right", fontsize=8)
        # All four counts refer to the full group, including the tail.
        for j, (name, colour) in enumerate(states):
            ypos = .937 - j * .073
            ax.text(.036, ypos, name, color=INK, transform=ax.transAxes, fontsize=8)
            ax.text(.512, ypos, f"{counts[j]:,}", ha="right", color=colour, weight="bold",
                    transform=ax.transAxes, fontsize=8)
    fig.text(.554, .989, "Surplus counts include all 10,800 configurations in each panel",
             fontsize=9, ha="center", va="top", weight="bold")
    fig.text(.557, .027, "Electricity balance (kWh per m² NFA per year)", ha="center", fontsize=10)
    fig.text(.018, .515, "Primary energy balance (kWh of primary energy per m² NFA per year)",
             va="center", rotation=90, fontsize=10)
    with plt.rc_context({"savefig.dpi": 310}):
        return save(fig, "energy_balances_by_archetype", png=False)


def _observations(delta=None):
    if delta is None:
        delta = pd.read_csv(TABLES / "flex_pair_changes_v7.csv", index_col="type")
    grid = pd.read_csv(TABLES / "wind_grid_types.csv", index_col="type")
    assert len(delta) == len(grid) == 155 and set(delta.index) == set(grid.index)
    data = delta.join(grid, validate="one_to_one")
    parts = data.index.str.split("|")
    data["geometry"], data["envelope"] = parts.str[0], parts.str[1]
    assert data.geometry.nunique() == 8 and set(data.envelope) == set(PACKAGES)
    assert set(data.supply) == set(PUMPS) and data.supply.eq(parts.str[2]).all()
    np.testing.assert_allclose(data.NFA_m2, data.eligible_NGF_m2)
    data["x"] = data.EUIh_el + data.EUIc_el
    data["y"] = 100 * data.VRGrid_to_flex / data.Grid_total_flexandnotflex
    np.testing.assert_allclose(data.y, data.flex_signal_pct)
    return data


def _fits(data):
    """Ordinary least squares with one observation per configuration pair."""
    rows = []
    for key, g in data.groupby("envelope"):
        slope, intercept = np.polyfit(g.x, g.y, 1)
        error = g.y - (slope * g.x + intercept)
        rows.append(dict(envelope=key, n=len(g), slope=slope, intercept=intercept,
                         r2=1 - (error**2).sum() / ((g.y - g.y.mean())**2).sum(),
                         xmin=g.x.min(), xmax=g.x.max()))
    return pd.DataFrame(rows).set_index("envelope")


def regression_diagnostics():
    """Pool prediction errors across held-out geometries before computing RMSE."""
    data = _observations()
    data["all"] = "all"
    errors = []
    for group, degree in [("all", 1), ("supply", 1), ("envelope", 1), ("envelope", 2)]:
        predicted = pd.Series(index=data.index, dtype=float)
        for geometry, test in data.groupby("geometry"):
            train = data[data.geometry != geometry]
            for label, subset in test.groupby(group):
                g = train[train[group] == label]
                assert g.x.nunique() > degree
                predicted.loc[subset.index] = np.polyval(np.polyfit(g.x, g.y, degree), subset.x)
        assert predicted.notna().all()
        errors.append(dict(group=group, degree=degree, n=len(data), folds=data.geometry.nunique(),
                           rmse_pp=np.sqrt(((predicted - data.y)**2).mean())))
    return _fits(data), pd.DataFrame(errors)


@styled
def flex_scatter(delta=None):
    """Each point compares the two control modes for a single V7 configuration."""
    data = _observations(delta)
    fits = _fits(data)
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 4.1), sharex=True, sharey=True)
    fig.subplots_adjust(left=.105, right=.98, bottom=.167, top=.79, wspace=.098)
    for i, (ax, (key, (name, colour))) in enumerate(zip(axes, PACKAGES.items())):
        cases = data[data.envelope == key]
        fit = fits.loc[key]
        for supply, (_, c, marker, area) in PUMPS.items():
            g = cases[cases.supply == supply]
            ax.scatter(g.x, g.y, s=g.NFA_m2/(3550 * area), color=c, marker=marker,
                       alpha=.74, edgecolors="white", linewidths=.32, zorder=3)
        xs = np.array([fit.xmin, fit.xmax])
        ax.plot(xs, fit.slope * xs + fit.intercept, lw=1.5, color=INK, zorder=4)
        ax.set(ylim=(0, 40), xlim=(0, 3.75), xticks=np.arange(0, 3.6, .5),
               yticks=np.arange(0, 41, 5))
        ax.tick_params(labelsize=8.5)
        ax.grid(lw=.6)
        ax.set_title(f"{'AB'[i]}   {name} package", loc="left", fontsize=10, pad=22)
        ax.text(.995, 1.125, f"n = {int(fit.n)}", transform=ax.transAxes, ha="right", fontsize=9)
        ax.plot([.005, .045], [1.052]*2, color=colour, lw=5, clip_on=False, transform=ax.transAxes)
        ax.text(.078, 1.03, f"y = {fit.slope:.3f} x + {fit.intercept:.3f}     R² = {fit.r2:.3f}",
                transform=ax.transAxes, fontsize=8.7)
    axes[0].set_ylabel("Flexible signal load / grid imports (%)", fontsize=9.4)
    fig.text(.54, .039, "Change in heating and cooling electricity (kWh per m² NFA per year)",
             ha="center", fontsize=9.6)
    handles = [Line2D([], [], lw=0, marker=marker, markersize=6, color=colour, label=label)
               for label, colour, marker, _ in PUMPS.values()]
    fig.legend(handles=handles, loc="upper center", ncol=4, fontsize=9,
               handlelength=1, columnspacing=1.8)
    return save(fig, "flex_pair_changes_v7", png=False)


@styled
def signal_shares(per_type, sector):
    """Distinguish the two channels from the total grid-import denominator."""
    for frame in [per_type, sector]:
        np.testing.assert_allclose(frame.flex_signal_pct + frame.minimum_signal_pct, frame.signal_pct)
        np.testing.assert_allclose(frame.Grid_to_min + frame.VRGrid_to_min + frame.VRGrid_to_flex,
                                   frame.Grid_total_flexandnotflex)
    ordered = per_type.sort_values("signal_pct")
    sector = sector.sort_values("participation_pct")
    assert len(ordered) == 155
    np.testing.assert_array_equal(sector.participation_pct, [0, 10, 20, 50])
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.1, 3.9), width_ratios=(1.03, 1))
    fig.subplots_adjust(left=.1, right=.985, bottom=.173, top=.806, wspace=.37)
    x = np.arange(1, len(ordered)+1)
    layers = ax.stackplot(x, ordered.flex_signal_pct, ordered.minimum_signal_pct,
                          100-ordered.signal_pct, colors=[FLEX, MINIMUM, PALE],
                          labels=["Flexible load", "Minimum load", "Ordinary imports"])
    layers[1].set_hatch("///")
    layers[1].set_edgecolor("#67752D")
    ax.set(xlabel="Rank by share in signal hours", xlim=(1, len(x)), ylim=(0, 100),
           xticks=[1, 40, 80, 120, len(x)])
    ax.set_ylabel("Share of configuration imports (%)", fontsize=9.4)
    ax.set_title("A   Heat-pump configurations", loc="left", fontsize=9.9)
    fig.legend(handles=layers, loc="upper center", ncol=3, fontsize=9.5, columnspacing=2)
    xx = np.arange(len(sector))
    bx.bar(xx, sector.flex_signal_pct, color=FLEX, width=.83)
    bx.bar(xx, sector.minimum_signal_pct, bottom=sector.flex_signal_pct, width=.83,
           color=MINIMUM, hatch="///", edgecolor="#67752D", lw=.4)
    for j, (flexible, total) in enumerate(zip(sector.flex_signal_pct, sector.signal_pct)):
        if flexible > 0:
            bx.text(j, flexible / 2, f"{flexible:.3f}", va="center", ha="center",
                    color="white", fontsize=8.3, weight="bold")
        bx.annotate(f"{total:.3f}", (j, total), xytext=(0, 4), textcoords="offset points",
                    fontsize=8.7, ha="center", weight="bold")
    bx.set(xticks=xx, xticklabels=[f"{n:.0f}%" for n in sector.participation_pct],
           xlabel="Participating share of eligible NFA", ylim=(0, .28))
    bx.set_ylabel("Share of sector imports (%)", fontsize=9.4)
    bx.set_title("B   Austrian stock in 2040", loc="left", fontsize=9.9)
    bx.grid(axis="y")
    for a in (ax, bx):
        a.xaxis.label.set_size(9)
        a.tick_params(labelsize=8.5)
    return save(fig, "wind_grid_imports", png=False)
