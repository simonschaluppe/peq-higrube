"""Notebook 03. Compare the archived Austrian stock cases and external site estimates."""
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from benchmarks import MATRIX, TRANSITION
from catalogue_views import sheet
from figure_style import (BLUE, GRID, INK, ORANGE, PURPLE, ROOT, SITE, TABLES,
                          TEAL, pathway_icon, save, styled)
from stock_inputs import PATHWAYS

# Descending order puts the highest output at the top in both panels.
GROUPS = (("P00", 55, TEAL), ("P15", 40, BLUE), ("P30", 25, ORANGE))
ADDITIONS = (("S1", "Full"), ("S2", "Reduced"), ("S3", "Half"))
SIZES = (("UBA", "960.1", "s", "white"), ("NGRP", "998.3", "o", INK))
SITE_FIELDS = ["rooftop_TWh", "ground", "developed", "linear"]


def signed(value):
    return f"{value:+.2f}".replace("-", "−")


def area_marker(ax, x, y, marker, face, size=17):
    ax.scatter(x, y, s=size, marker=marker, edgecolor=INK, facecolor=face, lw=.85, zorder=6)


def roof_panel(fig, ax, text, line, data, refs, height):
    text(0, 9, "A   On-site PV generation and gross building electricity demand in 2040", 10.45, bold=True)
    text(509, 9, "TWh/year", 9, "right", bold=True)
    line(0, 21, 510, 21)
    # Keep exact positions including the nearly coincident Main and district heat points.
    x0, x1, t, b = 36, 380, 65, 285
    xmin, xmax, ymin, ymax = 29, 39.5, 15, 48.5
    plot = fig.add_axes([x0 / 510, 1 - b / height, (x1 - x0) / 510, (b - t) / height])
    plot.set(xlim=(xmin, xmax), ylim=(ymin, ymax), xticks=range(30, 40),
             yticks=range(15, 46, 5))
    plot.tick_params(labelsize=8.3)
    plot.set_xlabel("Gross building electricity demand (TWh/year)", fontsize=8.8)
    plot.set_ylabel("On-site PV generation (TWh/year)", fontsize=8.8)
    plot.grid(axis="y", alpha=.85)
    plot.plot([xmin, xmax], [xmin, xmax], color=INK, lw=1.15)
    angle = np.degrees(np.arctan((b - t) / (ymax - ymin) / ((x1 - x0) / (xmax - xmin))))
    plot.text(31.48, 31.48, "On-site PV = building demand", fontsize=8.3, rotation=angle,
              ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1), zorder=5)

    text(0, 33, "Projected building demand", 8.6, bold=True)
    # Each callout terminates at the actual projected demand, including both WAM vintages.
    for key, label, px in [("transition_2040", "Transition 2040", 69),
                           ("wam_2023", "WAM 2023", 154), ("wam_2025", "WAM 2025", 216),
                           ("wem_2025", "WEM 2025", 277), ("wem_2023", "WEM 2023", 341)]:
        value = refs.at[key, "Gebäudestrom"]
        colour = PURPLE if key == TRANSITION else "#687F91"
        plot.axvline(value, ls=(0, (3, 3)), color=colour, lw=.9, zorder=.7)
        px0 = x0 + (x1 - x0) * (value - xmin) / (xmax - xmin)
        text(px, 46, label, 8.3, "center", colour, True)
        line(px, 53, px0, t, colour, .8)

    text(393, 33, "144 sensitivity cases", 8.85, bold=True)
    text(393, 47, "48 per PV uptake level", 8.3)
    for i, (_, label, shape, face) in enumerate(SIZES):
        area_marker(ax, 397, 61+13*i, shape, face)
        text(405, 61+13*i, label + " million m²", 8.3)
    text(393, 91, "Balance range", 8.4, bold=True)
    matrix = data[data.family == MATRIX]
    for code, pct, colour in GROUPS:
        group = matrix[matrix.pv == code]
        assert len(group) == 48 and group.scenario.is_unique
        if pct == 40:
            # The same uptake group is shaded in both panels.
            plot.axhspan(group.rooftop_TWh.min() - 1, group.rooftop_TWh.max() + 1,
                         fc="#E6EFF9", lw=0, zorder=-2)
        for area, _, symbol, fill in SIZES:
            subset = group[group.area == area]
            assert len(subset) == 24
            plot.scatter(subset.demand_TWh, subset.rooftop_TWh, s=14, alpha=.84,
                         facecolors="none" if fill == "white" else colour, edgecolors=colour,
                         linewidths=.7, marker=symbol, zorder=3)
        py = b - (group.rooftop_TWh.mean() - ymin) / (ymax - ymin) * (b - t)
        if pct == 40:
            ax.add_patch(Rectangle((389, py - 17), 121, 34, fc="#E6EFF9", lw=0, zorder=-2))
        line(392, py - 17, 510, py - 17)
        ax.add_patch(Rectangle((394, py-8), 6, 6, fc=colour, lw=0))
        text(405, py - 5, f"{pct}% NFA with PV", 8.4, colour=colour, bold=True)
        text(393, py + 9, f"{signed(group.balance_TWh.min())} to {signed(group.balance_TWh.max())}", 9)
    named = data.set_index("scenario").loc[list(PATHWAYS)]
    labels = {"Main": (32.85, 45.37), "District heating": (35.47, 45.37),
              "Efficiency": (31.46, 40.55), "Electrification": (38.38, 45.37)}
    # Offsets in typographic points leave room for the four Table 2 icons.
    offsets = {"Main": 19, "District heating": 45, "Efficiency": 30, "Electrification": 41}
    for key, name in PATHWAYS.items():
        row = named.loc[key]
        point = row.demand_TWh, row.rooftop_TWh
        plot.scatter(*point, marker="D", s=22, linewidths=1.05, edgecolor=INK,
                     facecolor="none", zorder=6)
        lx, ly = labels[name]
        ix = lx - offsets[name] * (xmax - xmin) / (x1 - x0)
        iy = ly + 5 * (ymax - ymin) / (b - t)
        plot.scatter(ix, iy, s=144, marker="s", color="white", lw=0, zorder=7)
        pathway_icon(plot, ix, iy, name, size=10)
        plot.annotate(f"{name}\n{row.demand_TWh:.2f}", xy=point, xytext=labels[name],
                      ha="center", va="center", fontsize=8.3, weight="bold", zorder=7,
                      bbox=dict(fc="white", ec="none", pad=.5),
                      arrowprops=dict(arrowstyle="-", color=INK, shrinkB=2, lw=.8))
    area_marker(ax, 396, 294, "D", "white", 25)
    text(405, 294, "4 stock scenarios", 8.35, bold=True)
    text(393, 307, "Labels give demand", 8.3)


def national_panel(ax, text, line, sites, target):
    line(0, 326, 510, 326)
    text(0, 341, "B   Building PV plus reported additions at other sites in 2040", 10.45, bold=True)
    text(509, 341, "TWh/year", 9, "right", bold=True)
    for x, label, colour in zip([0, 91, 183, 314], ["On-site PV", "Open land", "Developed sites",
                                                     "Linear infrastructure"], SITE):
        ax.add_patch(Rectangle((x, 354), 8, 8, fc=colour, lw=0))
        text(x + 12, 358, label, 8.3)
    text(0, 376, "Stock NFA", 8.4, bold=True)
    for i, (_, label, shape, face) in enumerate(SIZES):
        x = 70 + 115 * i
        area_marker(ax, x, 376, shape, face)
        text(x + 8, 376, label + " million m²", 8.3)
    text(509, 376, "Δ = total minus projection", 8.3, "right")
    line(0, 387, 510, 387)
    x0, width = 98, 299
    scale = width / 70
    target_x = x0 + target * scale
    text(target_x, 399, f"Transition 2040  ·  all PV sites  ·  {target:.2f} TWh/year",
         8.3, "center", PURPLE, True)
    text(0, 414, "With PV", 8.3, bold=True)
    text(46, 414, "Addition", 8.3, bold=True)
    for i, (_, label, shape, face) in enumerate(SIZES):
        x = 452 + 56 * i
        text(x, 414, "Δ " + label, 8.3, "right", bold=True)
        area_marker(ax, x - 40, 414, shape, face, 14)
    for value in range(0, 71, 10):
        x = x0 + value * scale
        text(x, 414, str(value), 8.3, "center")
        line(x, 422, x, 617, GRID, .65)

    rows = sites[(sites.family == MATRIX) & (sites.Szenario == TRANSITION)
                 & sites.case.isin(dict(ADDITIONS))].copy()
    assert len(rows) == 432 and not rows.duplicated(["scenario", "case"]).any()
    assert rows.basis.eq("increment").all() and rows.floating.isna().all()
    rows["area"] = rows.scenario.str.split("_").str[1]
    rows["total"] = rows[SITE_FIELDS].sum(axis=1)
    np.testing.assert_allclose(rows.total - target, -rows.gap, atol=1e-7)
    assert rows.total.round(6).nunique() == 18

    for j, (code, pct, colour) in enumerate(GROUPS):
        mid = 452 + 68 * j
        if pct == 40:
            ax.add_patch(Rectangle((0, mid - 32), 510, 64, color="#E6EFF9", lw=0, zorder=-2))
        line(0, mid - 32, 510, mid - 32)
        ax.add_patch(Rectangle((3, mid - 3), 6, 6, fc=colour, lw=0))
        text(14, mid, f"{pct}%", 8.5, colour=colour, bold=True)
        for k, (case, name) in enumerate(ADDITIONS):
            cy = mid + (k - 1) * 20
            text(46, cy, name, 8.3, bold=(pct == 40 and case == "S3"))
            group = rows[(rows.pv == code) & (rows.case == case)]
            for i, (area, _, marker, face) in enumerate(SIZES):
                series = group[group.area == area]
                assert len(series) == 24 and series.total.nunique() == 1
                row = series.iloc[0]
                x, y = x0, cy - 3.65 + 7.3 * i
                for field, bar_colour in zip(SITE_FIELDS, SITE):
                    w = row[field] * scale
                    ax.add_patch(Rectangle((x, y - 3.15), w, 6.3, fc=bar_colour, ec="white", lw=.32, zorder=3))
                    x += w
                area_marker(ax, x, y, marker, face, 13)
                text(452 + i * 56, cy, signed(row.total - target), 8.6, "right",
                     bold=(pct == 40 and case == "S3"))
    for colour, lw in [("white", 2.4), (PURPLE, 1.15)]:
        ax.plot([target_x, target_x], [405, 617], color=colour, lw=lw, zorder=5)
    line(0, 620, 510, 620)
    text(0, 633, "Reported additions (TWh/year)", 8.3, bold=True)
    for x, (case, label) in zip([171, 279, 416], ADDITIONS):
        volume = rows[rows.case == case].iloc[0][SITE_FIELDS[1:]].sum()
        text(x, 633, f"{label}   {volume:.2f}", 8.4)
    text(0, 648, "Blue shading marks cases where buildings with PV account for 40% of net floor area (NFA).", 8.3)


@styled
def transition(data, sites, refs):
    height = 658
    fig, ax, text, line = sheet(height)
    roof_panel(fig, ax, text, line, data[data.Szenario == TRANSITION], refs, height)
    national_panel(ax, text, line, sites, refs.at[TRANSITION, "PV national"])
    return save(fig, "catalogue_transition")


@styled
def cohorts(data):
    """Show identical heat targets in each row and preserve all 40 annual balances."""
    assert len(data) == 40 and (data.balance_TWh > 0).sum() == 8
    np.testing.assert_allclose(data.pv_TWh - data.demand_TWh, data.balance_TWh)
    fig, ax, text, line = sheet(490)
    text(0, 9, "Cohort PV allocations and residential heat supply in 2040", 10.6, bold=True)
    text(509, 9, "TWh/year", 9, "right", bold=True)
    line(0, 22, 510, 22)
    text(0, 35, "PV allocation", 8.8, bold=True)
    text(92, 35, "Targets", 8.8, "center", bold=True)
    text(166, 35, "On-site PV", 8.8, "center", bold=True)
    text(266, 35, "Building demand", 8.8, "center", bold=True)
    text(421, 35, "Annual electricity balance", 8.8, "center", bold=True)
    text(78, 52, "DH", 8.8, "center")
    text(106, 52, "HP", 8.8, "center")
    series = [("Main", BLUE, "o", 138), ("Efficiency", ORANGE, "s", 190)]
    for name, colour, marker, x in series:
        for xx in (x, x + 105):
            pathway_icon(ax, xx-(12 if name == "Main" else 23), 52, name, size=10, colour=colour)
            text(xx+7, 52, name, 8.8, "center", colour, True)
    scale = lambda v: 341 + (v + 25) * 5.2
    for v in range(-25, 6, 5):
        x = scale(v)
        text(x, 52, str(v).replace("-", "−"), 8.8, "center", INK, v == 0)
        line(x, 62, x, 422, GRID if v else INK, .65 if v else 1.05)
    keys = ["Reference", "Moderate", "Low", "Stress + retrofit", "Stress"]
    assert set(keys) == set(data.pv_path)
    for i, key in enumerate(keys):
        top = 62 + i * 72
        if i % 2 == 0:
            ax.add_patch(Rectangle((0, top), 510, 72, fc="#F3F7FA", ec="none", zorder=-2))
        text(0, top + 36, key.replace(" + ", " +\n"), 8.8, bold=True)
        line(0, top, 510, top)
        for j, ((dh, hp), pair) in enumerate(data[data.pv_path == key].groupby(
                ["dense_target_pct", "house_target_pct"])):
            y = top + 9 + j * 18
            text(78, y, f"{dh:.0f}%", 8.8, "center")
            text(106, y, f"{hp:.0f}%", 8.8, "center")
            pair = pair.set_index("pathway")
            assert len(pair) == 2 and pair.index.is_unique
            x0, x1 = [scale(pair.at[name, "balance_TWh"]) for name, *_ in series]
            line(x0, y - 2.75, x1, y + 2.75, "#718797", 1.05)
            for name, colour, marker, x in series:
                row = pair.loc[name]
                text(x, y, f"{row.pv_TWh:.2f}", 8.8, "center", colour)
                text(x + 105, y, f"{row.demand_TWh:.2f}", 8.8, "center", colour)
                py = y - 2.75 if name == "Main" else y + 2.75
                ax.scatter(scale(row.balance_TWh), py, marker=marker, edgecolor=colour, lw=1.05,
                           facecolor=colour if name == "Main" else "white", s=18, zorder=5)
    line(0, 422, 510, 422)
    for i, (name, colour, marker, _) in enumerate(series):
        x = 5 + i * 72
        ax.scatter(x, 437, s=22, marker=marker, edgecolor=colour, lw=1.1,
                   facecolor=colour if i == 0 else "white")
        pathway_icon(ax, x + 13, 437, name, size=10, colour=colour)
        text(x + 22, 437, name, 8.8, colour=colour, bold=True)
    text(509, 437, "Balance = on-site PV minus gross building electricity demand", 8.8, "right")
    text(0, 456, "DH    District heat target for four- to seven-storey residential buildings", 8.8)
    text(0, 473, "HP    Heat pump target for single-dwelling buildings outside district heating", 8.8)
    return save(fig, "cohort_comparison")


@styled
def potentials(inputs, target):
    """Keep the UBA and AIT totals separate from the FHTW additions."""
    fig, ax, text, line = sheet(301)
    text(0, 10, "PV on roofs and façades in 2040", 10.6, bold=True)
    text(509, 10, "TWh/year", 9, "right", bold=True)
    text(0, 29, f"Required from buildings = {target:.2f} TWh/year in Transition minus the full potential at other sites", 8.8)
    line(0, 42, 510, 42)
    text(0, 55, "Study and case", 8.8, bold=True)
    text(130, 55, "Other", 8.8, "center", bold=True)
    text(130, 67, "sites", 8.8, "center", bold=True)
    text(275, 55, "Contribution from buildings", 8.8, "center", bold=True)
    text(423, 55, "Total", 8.8, "center", bold=True)
    text(423, 67, "potential", 8.8, "center", bold=True)
    text(484, 55, "Δ vs", 8.8, "center", bold=True)
    text(484, 67, "Transition", 8.8, "center", bold=True)
    scale = lambda value: 162 + value * 5.6
    for v in range(0, 41, 10):
        text(scale(v), 69, str(v), 8.8, "center")
        line(scale(v), 78, scale(v), 254)
    cases = [("UBA21", "2021 conditions"), ("UBAtrend", "Current trends"),
             ("UBAfast", "Accelerated"), ("AITLow", "Low"),
             ("AITMedium", "Medium"), ("AITHigh", "High")]
    for j, heading in enumerate(["UBA 2023", "AIT et al. 2026"]):
        y = 78 + j * 88
        line(0, y, 510, y)
        text(0, y + 10, heading, 8.8, bold=True)
        if j == 0:
            ax.add_patch(Rectangle((0, y), 510, 88, fc="#F3F7FA", ec="none", zorder=-2))
    for i, (key, name) in enumerate(cases):
        row = inputs.loc[key]
        assert row.basis == "total"
        y = 109 + 88 * (i // 3) + (i % 3) * 22
        required, potential = target - row.other_total, row.building_potential
        total = row.other_total + potential
        text(4, y, name, 8.8)
        text(130, y, f"{row.other_total:.2f}", 8.8, "center")
        text(423, y, f"{total:.2f}", 8.8, "center")
        text(505, y, signed(total - target), 8.8, "right", bold=True)
        dy = 3.2 if abs(potential - required) < 1.2 else 0
        line(scale(required), y - dy, scale(potential), y + dy, "#8296A3", 1.6)
        for v, other, marker, colour in [(required, potential, "D", PURPLE), (potential, required, "o", TEAL)]:
            x = scale(v)
            py = y - dy if marker == "D" else y + dy
            ax.scatter(x, py, marker=marker, s=27, c=colour, lw=.5, edgecolors="white", zorder=6)
            side = -1 if v < other else 1
            text(x + 5.2 * side, y, f"{v:.2f}", 8.8, "right" if side < 0 else "left", colour, True)
    line(0, 254, 510, 254)
    for x, label, colour, marker in [(5, "Required from buildings", PURPLE, "D"),
                                      (169, "Realisable on roofs and façades", TEAL, "o")]:
        ax.scatter(x, 268, marker=marker, s=27, c=colour)
        text(x + 9, 268, label, 8.8, colour=colour, bold=True)
    text(0, 287, "Δ = total potential across all sites minus the Transition projection. Positive values indicate excess potential.", 8.8)
    return save(fig, "site_potentials")


def draw():
    data = pd.read_csv(TABLES / "national_comparison.csv")
    sites = pd.read_csv(TABLES / "pv_site_balance.csv.gz")
    refs = data.groupby("Szenario")[["PV national", "Gebäudestrom"]]
    assert refs.nunique().eq(1).all().all()
    refs = refs.first()
    return {
        "catalogue_transition": transition(data, sites, refs),
        "cohort_comparison": cohorts(pd.read_csv(TABLES / "pv_heat_sensitivity.csv")),
        "site_potentials": potentials(pd.read_csv(ROOT / "inputs/pv_sites.csv").set_index("case"),
                                      refs.at[TRANSITION, "PV national"]),
    }
