"""Statistical views of the released catalogue and 48 matched experiments."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import to_rgb
import numpy as np
import pandas as pd
from figure_style import (BLUE, TEAL, ORANGE, PURPLE, INK, GRID, PV, SUPPLY, save, styled)
from paper_figures import GEOMETRIES, PRIMARY, table


def sheet(height):
    fig = plt.figure(figsize=(510/72, height/72))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 510), ylim=(height, 0))
    ax.axis("off")

    def text(x, y, value, size=8.3, align="left", colour=INK, bold=False):
        ax.text(x, y, value, fontsize=size, va="center", ha=align, color=colour,
                weight="bold" if bold else "regular")

    def line(x, y, x1, y1, col=GRID, lw=.65):
        ax.plot([x, x1], [y, y1], color=col, lw=lw, solid_capstyle="butt")
    return fig, ax, text, line


def tint(colour, fraction):
    return 1 - (1 - np.array(to_rgb(colour))) * fraction


@styled
def distributions(df, areas):
    """Two signed empirical distributions per geometry and a separate area denominator."""
    fig, ax, text, line = sheet(475)
    text(0, 9, "A   Catalogue   /   4,320 configurations per row", 10.1, bold=True)
    text(353, 9, "B   Stock   /   area share", 10.1, bold=True)
    text(0, 26, "Annual balance per m² of net floor area", 8.7)
    text(353, 26, "Type area with electricity surplus (%)", 8.0)
    line(0, 37, 344, 37)
    line(353, 37, 510, 37)
    text(0, 51, "Archetype", 8.4, bold=True)
    text(0, 64, "and storeys", 8.2)
    order = ["Reference", "Main", "Efficiency", "District heating", "Electrification"]
    matrix = areas.pivot(index="geometry", columns="stock", values="electricity_positive_area_pct")
    for j, lab in enumerate(["2024", "Main", "Eff.", "DH", "Elec."]):
        text(368+31.7*j, 65, lab, 7.8, "center", INK, True)
    text(94+333, 49, "2040 pathways", 8.1, bold=True)
    line(385, 56, 510, 56)
    configs = list(df.groupby("geometry"))
    work = []
    for x, name, label, colour, start, end, step in [
            (91, "electricity", "Electricity (kWh)", PURPLE, -560, 220, 20),
            (219, "primary", "Primary energy (kWh)", PRIMARY, -1120, 360, 40)]:
        text(x, 50, label, 7.9, colour=colour, bold=True)
        text(x+121, 50, ">0 %", 7.1, "right", colour, True)
        edges = np.arange(start, end+step, step)
        # Exact zeros count as balanced. Histogram edges are independent of the flag.
        for g, rows in configs:
            data = rows[name+"_balance"]
            counts = np.histogram(data, bins=edges)[0]
            assert counts.sum() == len(rows) == 4320
            work.append((x, colour, start, end, edges, g, counts, data.median(),
                         100*rows[name+"_positive"].mean()))
        for v in [start, 0, end]:
            text(x+89*(v-start)/(end-start), 65, str(v).replace("-", "−"), 7.1, "center")
    tallest = max(rec[6].max() for rec in work)
    for i, (g, label) in enumerate(GEOMETRIES.items()):
        y = 93 + 34*i
        c = BLUE if g.startswith("NiWo") else ORANGE
        shade = tint(c, .033+.017*int(g[-2]))
        ax.add_patch(Rectangle((0, y-16), 510, 32, color=shade, lw=0, zorder=-1))
        ax.add_patch(Rectangle((0, y-16), 2.2, 32, color=c, lw=0))
        text(5, y, label, 8.1)
        for j, v in enumerate(matrix.loc[g, order]):
            x = 368+31.7*j
            if pd.notna(v):
                ax.add_patch(Rectangle((x-14.9, y-11), 29.8, 22,
                                       color=tint(PURPLE, .02+.44*v/60), lw=0))
            text(x, y, f"{v:.1f}" if pd.notna(v) else "—", 8.25, "center", INK, j==1)
    for x, col, start, end, edges, g, counts, median, positive in work:
        y = 93 + 34*list(GEOMETRIES).index(g)
        coord = lambda v: x + 89*(v-start)/(end-start)
        line(x, y+12, x+89, y+12, "#8798A3")
        # A step outline preserves discrete concentrations without kernel smoothing.
        values = y+12-counts/tallest*26
        px = np.repeat(coord(edges), 2)[1:-1]
        ax.fill_between(px, y+12, np.repeat(values,2), color=col, alpha=.72, lw=0)
        ax.plot(px, np.repeat(values,2), color=col, lw=.48)
        line(coord(0), y-14, coord(0), y+13, "#445964", .65)
        ax.scatter(coord(median), y+11.8, facecolor=INK, edgecolor="white", s=14, lw=.45, zorder=4)
        text(x+121, y, f"{positive:.1f}", 8.25, "right", col, True)
    line(0, 421, 510, 421)
    text(0, 434, "●  Median      Vertical line  Zero      Height  Count per bin      —  No assigned area", 8.25)
    text(0, 449, f"Bin widths    Electricity 20 kWh     Primary energy 40 kWh        Full height = {tallest} configurations.", 8.05)
    text(0, 464, "Eff.  Efficiency       DH  District heating       Elec.  Electrification       Darker cells indicate larger shares.", 8.05)
    return save(fig, "catalogue_distributions")


@styled
def paired_sets():
    """A and B use identical factor ordering. Each group contains four matched sets."""
    from itertools import product
    from figure_style import TABLES

    data = table("detached_mapping")
    assert not data.duplicated(["mapping", "stock"]).any()
    ref, split = [data.loc[data.mapping.eq(m)].set_index("stock") for m in ["Baseline", "Split"]]
    demolition = {"A005": "0.05", "A010": "0.10", "A020": "0.20"}
    original = {"U00": "0", "U06": "6.4"}
    insulation = {"S55": "50:50", "S82": "80:20"}
    areas = {"NGRP": "998.3", "UBA": "960.1"}
    rows = list(product(demolition, original, insulation))
    series = list(product(("V1", "V2"), areas))
    keys = [[f"T2040_{area}_{a}_{u}_{s}_{mix}" for mix, area in series]
            for a, u, s in rows]
    # The three input PV allocations form one set. Neither panel ranks by output.
    expected = {key for group in keys for key in group}
    inputs = pd.read_csv(TABLES / "matrix_inputs.csv", sep=";")
    assert set(inputs.ID) == {key + "_" + suffix for key in expected
                              for suffix in ("P00", "P15", "P30")}
    assert len(inputs) == 144 and expected == set(ref.index) == set(split.index)
    for frame in (ref, split):
        np.testing.assert_allclose(frame.Tall - frame["Low-rise"], frame.difference_pp)
        assert frame.PV30_gap_TWh.between(-3, 3).all()
        assert frame.difference_pp.between(4, 8).all()
    assert (ref.PV30_gap_TWh < 0).all() and (split.PV30_gap_TWh > 0).all()
    assert (split.difference_pp > ref.difference_pp).all()

    fig, ax, text, line = sheet(548)
    text(0, 8, "Stock assumptions", 10, bold=True)
    text(144, 8, "A   30% of every roof", 10, bold=True)
    text(332, 8, "B   Fixed PV capacity", 10, bold=True)
    text(0, 25, "12 groups × 4 matched sets", 8.4)
    text(144, 25, "Annual electricity balance (TWh/year)", 8.3)
    text(332, 25, "Gain in surplus area (percentage points)", 8.3)
    text(0, 39, "25, 40 and 55% of NFA with PV", 8)
    text(144, 39, "Original loads for each mapping", 8.2)
    text(332, 39, "Tall first − low first at 30 TWh, 29.54 GWp", 8.1)
    line(0, 51, 510, 51)
    for x, name, unit in [(0, "Demolition", "(%/yr)"), (52, "Original", "class (%)"),
                          (97, "20 / 30", "cm split")]:
        text(x, 64, name, 8.1, bold=True)
        text(x, 76, unit, 8.1, bold=True)
    axis_a = lambda v: 149 + (v+3)*160/6
    axis_b = lambda v: 337 + (v-4)*167/4
    for axis, ticks in [(axis_a, range(-3, 4)), (axis_b, range(4, 9))]:
        for v in ticks:
            x = axis(v)
            text(x, 76, str(v).replace("-", "−"), 8.2, "center", INK, True)
            line(x, 85, x, 433, INK if v == 0 else GRID, .8 if v == 0 else .5)
    for x in (144, 332):
        text(x, 62, "Reference", 8, bold=True)
        text(x+165, 62, "Split", 8, "right", INK, True)
        ax.annotate("", (x+140, 62), (x+51, 62),
                    arrowprops=dict(arrowstyle="->", color=INK, lw=.7))
    line(135, 51, 135, 433)
    line(323, 51, 323, 433)
    line(0, 85, 510, 85, INK)
    for i, (a, u, s) in enumerate(rows):
        top = 85 + 29*i
        if i % 4 == 0:
            text(0, top+58, demolition[a], 9.2, bold=True)
        if i % 2 == 0:
            text(52, top+29, original[u], 8.8)
        text(97, top+14.5, insulation[s], 8.6)
        if i:
            start = 97 if i % 2 else 52 if i % 4 else 0
            line(start, top, 510, top, GRID if i % 4 else "#92A8B6")
        for j, (mix, area) in enumerate(series):
            key, y = keys[i][j], top+5.5+6*j
            col = SUPPLY[mix]
            for axis, field in [(axis_a, "PV30_gap_TWh"), (axis_b, "difference_pp")]:
                left, right = axis(ref.at[key, field]), axis(split.at[key, field])
                line(left, y, right, y, tint(col, .46), .77)
                ax.scatter([left, right], [y, y], marker="o" if area == "NGRP" else "s",
                           s=13, facecolor=col if area == "NGRP" else "white",
                           edgecolor=col, lw=.9, zorder=4)
    line(0, 433, 510, 433, INK)
    text(0, 447, "Top to bottom in each group", 8.5, bold=True)
    text(0, 460, "Heat mix and NFA (million m²)", 8.2)
    for j, (mix, area) in enumerate(series):
        x, col = 156 + j*91, SUPPLY[mix]
        ax.scatter(x, 452, marker="o" if area == "NGRP" else "s", s=22,
                   facecolor=col if area == "NGRP" else "white", edgecolor=col, lw=1)
        text(x+8, 452, f"{mix}   {areas[area]}", 8.5, colour=col, bold=True)
    line(0, 472, 510, 472)
    text(0, 486, "Median across 48 sets", 8.5, bold=True)
    for x, label in [(201, "Balance (A)"), (307, "Low first"), (389, "Tall first"), (507, "Paired gain (B)")]:
        text(x, 486, label, 8.2, "right", INK, True)
    line(0, 495, 510, 495)
    for i, (name, d) in enumerate([("Reference", ref), ("Split by height", split)]):
        y = 506 + i*16
        text(0, y, name, 8.6)
        for x, col, unit in [(201, "PV30_gap_TWh", " TWh"), (307, "Low-rise", "%"),
                             (389, "Tall", "%"), (507, "difference_pp", " pp")]:
            value = d[col].median()
            fmt = f"{value:+.2f}" if x == 201 else (f"{value:+.1f}" if x == 507 else f"{value:.1f}")
            text(x, y, fmt.replace("-", "−")+unit, 8.65, "right", INK, True)
    line(0, 531, 510, 531)
    text(0, 542, "Reference combines one- and two-storey detached houses. Split assigns a separate archetype to each height.", 8.1)
    return save(fig, "catalogue_mapping")


@styled
def demand_response(df):
    d = df.query("library == 'V7' and test == 'Uniform reduction'")
    groups = d.groupby("reduction_pct")
    assert (groups.size()==48).all() and len(groups)==5
    fig, axes = plt.subplots(1,2,figsize=(7.08,3.55),sharey=True)
    fig.subplots_adjust(left=.085,right=.93,bottom=.2,top=.75,wspace=.18)
    for ax, title, first, second in [
            (axes[0],"A   Area with an electricity surplus","fixed_mix_positive_pct","positive_pct"),
            (axes[1],"B   Area equipped with rooftop PV",None,"pv_equipped_pct")]:
        for field,col,marker,label in [(first,PURPLE,"o","Original PV allocation"),(second,TEAL,"s","PV reduced to restore balance")]:
            stats = groups[field or second].agg(["min","median","max"])
            if field is None:
                stats.iloc[:]=stats.iloc[0].values
            x=stats.index.to_numpy()
            ax.fill_between(x,stats["min"],stats["max"],color=col,alpha=.12,lw=0)
            ax.plot(x,stats["median"],color=col,marker=marker,ms=4,label=label,lw=1.5)
            ax.text(25.8,stats["median"].iloc[-1],f'{stats["median"].iloc[-1]:.1f}',va="center",color=col,fontsize=8)
        ax.set(ylim=(31,50),xlim=(-1,30),xticks=x,yticks=[32,36,40,44,48])
        ax.set_title(title, fontsize=9.1,loc="left")
        ax.grid(axis="y")
        ax.set_xlabel("Reduction in user electricity (%)",fontsize=8.7)
        ax.tick_params(labelsize=8)
    axes[0].set_ylabel("Net floor area (%)",fontsize=9)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=2,fontsize=9)
    return save(fig, "user_electricity_threshold")
