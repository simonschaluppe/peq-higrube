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
            (83, "electricity", "Electricity (kWh)", PURPLE, -560, 220, 20),
            (219, "primary", "Primary energy (kWh)", PRIMARY, -1120, 360, 40)]:
        text(x, 50, label, 8.2, colour=colour, bold=True)
        text(x+126, 50, ">0 %", 7.1, "right", colour, True)
        edges = np.arange(start, end+step, step)
        # Exact zeros count as balanced. Histogram edges are independent of the flag.
        for g, rows in configs:
            data = rows[name+"_balance"]
            counts = np.histogram(data, bins=edges)[0]
            assert counts.sum() == len(rows) == 4320
            work.append((x, colour, start, end, edges, g, counts, data.median(),
                         100*rows[name+"_positive"].mean()))
        for v in [start, 0, end]:
            text(x+95*(v-start)/(end-start), 65, str(v).replace("-", "−"), 7.1, "center")
    tallest = max(rec[6].max() for rec in work)
    for i, (g, label) in enumerate(GEOMETRIES.items()):
        y = 93 + 34*i
        c = BLUE if g.startswith("NiWo") else ORANGE
        shade = tint(c, .033+.017*int(g[-2]))
        ax.add_patch(Rectangle((0, y-16), 510, 32, color=shade, lw=0, zorder=-1))
        ax.add_patch(Rectangle((0, y-16), 2.2, 32, color=c, lw=0))
        text(5, y, label.replace("Apartment block", "Block").replace("School proxy", "School"), 8.1)
        for j, v in enumerate(matrix.loc[g, order]):
            x = 368+31.7*j
            if pd.notna(v):
                ax.add_patch(Rectangle((x-14.9, y-11), 29.8, 22,
                                       color=tint(PURPLE, .02+.44*v/60), lw=0))
            text(x, y, f"{v:.1f}" if pd.notna(v) else "—", 8.25, "center", INK, j==1)
    for x, col, start, end, edges, g, counts, median, positive in work:
        y = 93 + 34*list(GEOMETRIES).index(g)
        coord = lambda v: x + 95*(v-start)/(end-start)
        line(x, y+12, x+95, y+12, "#8798A3")
        # A step outline preserves discrete concentrations without kernel smoothing.
        values = y+12-counts/tallest*26
        px = np.repeat(coord(edges), 2)[1:-1]
        ax.fill_between(px, y+12, np.repeat(values,2), color=col, alpha=.72, lw=0)
        ax.plot(px, np.repeat(values,2), color=col, lw=.48)
        line(coord(0), y-14, coord(0), y+13, "#445964", .65)
        ax.scatter(coord(median), y+11.8, facecolor=INK, edgecolor="white", s=14, lw=.45, zorder=4)
        text(x+124, y, f"{positive:.1f}", 8.25, "right", col, True)
    line(0, 421, 510, 421)
    text(0, 434, "●  Median      Vertical line  Zero      Height  Count per bin      —  No assigned area", 8.25)
    text(0, 449, f"Bin widths    Electricity 20 kWh     Primary energy 40 kWh        Full height = {tallest} configurations.", 8.05)
    text(0, 464, "Eff.  Efficiency       DH  District heating       Elec.  Electrification       Darker cells indicate larger shares.", 8.05)
    return save(fig, "catalogue_distributions")


@styled
def paired_sets():
    """Each y position refers to one stock key in both panels. Reuse paired differences."""
    data = table("detached_mapping")
    assert not data.duplicated(["mapping", "stock"]).any()
    ref, split = [data.loc[data.mapping.eq(m)].set_index("stock") for m in ["Baseline", "Split"]]
    assert len(ref) == len(split) == 48 and set(ref.index) == set(split.index)
    order = sorted(ref.index, key=lambda k: (k.split("_")[-1], k.split("_")[1], ref.at[k,"PV30_gap_TWh"]))
    ref, split = ref.loc[order], split.loc[order]
    for v in [ref, split]:
        np.testing.assert_allclose(v.Tall - v["Low-rise"], v.difference_pp)
    assert (ref.PV30_gap_TWh < 0).all() and (split.PV30_gap_TWh > 0).all()
    assert (split.difference_pp > ref.difference_pp).all()
    fig, ax, text, line = sheet(474)
    text(0, 8, "A   Geometry at 30% roof coverage", 10, bold=True)
    text(272, 8, "B   Priority at fixed PV capacity", 10, bold=True)
    text(0, 25, "Electricity balance (TWh/year) · original loads", 8.5)
    text(272, 25, "Change in surplus area (percentage points)", 8.5)
    text(0, 40, "Reference → separate detached-house heights", 8.25)
    text(272, 40, "Tall first minus low first · 30 TWh and 29.54 GWp", 8.25)
    axis_a = lambda v: 44+(v+3)*211/6
    axis_b = lambda v: 279+(v-4)*218/4
    for func, ticks in [(axis_a, range(-3,4)), (axis_b, range(4,9))]:
        for v in ticks:
            x = func(v)
            text(x, 58, str(v).replace("-", "−"), 8.1, "center", INK, True)
            line(x, 68, x, 360, INK if v==0 else GRID, .85 if v==0 else .5)
    line(0, 65, 510, 65)
    line(265, 0, 265, 360)
    for i, key in enumerate(order):
        mix, case = key.split("_")[-1], key.split("_")[1]
        c = SUPPLY[mix]
        assert case in ["NGRP","UBA"]
        y = 71+i*6.05 + (4 if i>=24 else 0)
        if i%12==0:
            text(1, y+25, mix, 8.6, colour=c, bold=True)
            text(1, y+38, "998.3" if case=="NGRP" else "960.1", 7.65)
            if i:
                line(0, y-3.3, 510, y-3.3, "#A0B1BE" if i==24 else GRID)
        for left,right in [(axis_a(ref.at[key,"PV30_gap_TWh"]),axis_a(split.at[key,"PV30_gap_TWh"])),
                           (axis_b(ref.at[key,"difference_pp"]),axis_b(split.at[key,"difference_pp"]))]:
            line(left, y, right, y, tint(c,.42), .78)
            ax.scatter([left,right], [y,y], marker="o" if case=="NGRP" else "s", s=13,
                       facecolor=c if case=="NGRP" else "white", edgecolor=c, lw=.9, zorder=4)
    line(0, 362, 510, 362)
    text(0, 375, "48 matched sets", 8.4, bold=True)
    for x,name in [(99,"V1"),(128,"V2")]:
        text(x,375,name,8.5,colour=SUPPLY[name],bold=True)
    text(153,375,"Heat mix",8)
    text(225, 375, "●  998.3     □  960.1   million m² of total net floor area", 8.2)
    text(0, 395, "Median across sets", 8.5, bold=True)
    for x, label in [(201, "Balance (A)"),(307,"Low first"),(389,"Tall first"),(507,"Paired change (B)")]:
        text(x, 395, label, 8, "right", INK, True)
    for i, (name, d) in enumerate([("Reference",ref),("Split by height",split)]):
        y = 415+i*18
        text(0, y, name, 8.6)
        for x, col, unit in [(201,"PV30_gap_TWh"," TWh"),(307,"Low-rise","%"),(389,"Tall","%"),(507,"difference_pp"," pp")]:
            value = d[col].median()
            fmt = f"{value:+.2f}" if x==201 else (f"{value:+.1f}" if x==507 else f"{value:.1f}")
            text(x,y,fmt.replace("-","−")+unit,8.65,"right",INK,True)
    line(0, 403, 510, 403)
    line(0, 444, 510, 444)
    text(0, 459, "Each row is one matched set. Both panels run from the reference (left) to the split mapping (right).", 8.0)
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
