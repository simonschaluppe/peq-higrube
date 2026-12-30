"""Statistical views of the released catalogue and 48 stock profiles."""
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
    from figure_style import pathway_icon

    fig, ax, text, line = sheet(539)
    text(0, 9, "A   Catalogue   /   4,320 configurations per row", 10.1, bold=True)
    text(349, 9, "B   Stock   /   area share", 10.1, bold=True)
    text(0, 26, "Annual balance (kWh per m² of net floor area)", 8.7)
    text(349, 26, "Type area with electricity surplus (%)", 8.4)
    line(0, 37, 339, 37)
    line(349, 37, 510, 37)
    text(0, 124, "Archetype", 8.7, bold=True)
    text(0, 143, "and storeys", 8.5)
    order = ["Reference", "Main", "Efficiency", "District heating", "Electrification"]
    matrix = areas.pivot(index="geometry", columns="stock", values="electricity_positive_area_pct")
    centres = [363, 399, 430, 461, 492]
    text(363, 48, "2024", 8.7, "center", INK, True)
    text(445.5, 48, "2040 stock scenarios", 8.7, "center", INK, True)
    for x, name in zip(centres, order):
        ax.text(x, 128, name, ha="center", va="bottom", rotation=90, fontsize=8.5, color=INK)
        if name != "Reference":
            pathway_icon(ax, x, 140, name, size=11)
    configs = list(df.groupby("geometry"))
    work = []
    for x, name, label, colour, start, end, step in [
            (93, "electricity", "Electricity", PURPLE, -560, 220, 20),
            (222, "primary", "Primary energy", PRIMARY, -1120, 360, 40)]:
        text(x, 124, label, 8.7, colour=colour, bold=True)
        text(x+116, 124, ">0 (%)", 8.35, "right", colour, True)
        edges = np.arange(start, end+step, step)
        # Exact zeros count as balanced. Histogram edges are independent of the flag.
        for g, rows in configs:
            data = rows[name+"_balance"]
            counts = np.histogram(data, bins=edges)[0]
            assert counts.sum() == len(rows) == 4320
            work.append((x, colour, start, end, edges, g, counts, data.median(),
                         100*rows[name+"_positive"].mean()))
        for v in [start, 0, end]:
            text(x+85*(v-start)/(end-start), 143, str(v).replace("-", "−"), 8.3, "center")
    tallest = max(rec[6].max() for rec in work)
    text(0, 54, "Height shows the count per bin. Dots mark medians and lines mark zero.", 8.55)
    text(0, 74, f"Full height represents {tallest:,} configurations. Bin widths are 20 and 40 kWh/m².", 8.55)
    text(0, 94, "The percentages give the share of configurations with a positive balance.", 8.55)
    line(0, 110, 339, 110)
    for i, (g, label) in enumerate(GEOMETRIES.items()):
        y = 170 + 34*i
        c = BLUE if g.startswith("NiWo") else ORANGE
        shade = tint(c, .033+.017*int(g[-2]))
        ax.add_patch(Rectangle((0, y-16), 510, 32, color=shade, lw=0, zorder=-1))
        ax.add_patch(Rectangle((0, y-16), 2.2, 32, color=c, lw=0))
        text(5, y, label, 8.4)
        for j, v in enumerate(matrix.loc[g, order]):
            x = centres[j]
            if pd.notna(v):
                ax.add_patch(Rectangle((x-14.9, y-11), 29.8, 22,
                                       color=tint(PURPLE, .02+.44*v/60), lw=0))
            text(x, y, f"{v:.1f}" if pd.notna(v) else "—", 8.55, "center", INK, j==1)
    for x, col, start, end, edges, g, counts, median, positive in work:
        y = 170 + 34*list(GEOMETRIES).index(g)
        coord = lambda v: x + 85*(v-start)/(end-start)
        line(x, y+12, x+85, y+12, "#8798A3")
        # A step outline preserves discrete concentrations without kernel smoothing.
        values = y+12-counts/tallest*26
        px = np.repeat(coord(edges), 2)[1:-1]
        ax.fill_between(px, y+12, np.repeat(values,2), color=col, alpha=.72, lw=0)
        ax.plot(px, np.repeat(values,2), color=col, lw=.48)
        line(coord(0), y-14, coord(0), y+13, "#445964", .8)
        ax.scatter(coord(median), y+11.8, facecolor=INK, edgecolor="white", s=14, lw=.45, zorder=4)
        text(x+116, y, f"{positive:.1f}", 8.45, "right", col, True)
    line(381, 37, 381, 496, "#899DAA", .95)
    line(0, 496, 510, 496)
    for x, col, lab in [(0, ORANGE, "Residential"), (88, BLUE, "Non-residential")]:
        ax.add_patch(Rectangle((x, 507), 12, 8, color=tint(col, .15), lw=0))
        ax.add_patch(Rectangle((x, 507), 2.2, 8, color=col, lw=0))
        text(x+17, 511, lab, 8.55)
    text(207, 511, "Darker row backgrounds indicate more storeys.", 8.55)
    text(0, 527, "In B, darker cells indicate larger shares of the archetype’s area. A dash indicates no assigned area.", 8.55)
    return save(fig, "catalogue_distributions")


@styled
def paired_sets():
    """Each row holds five assumptions fixed and connects two EFH mappings."""
    from itertools import product
    from figure_style import ENVELOPE, TABLES

    data = table("detached_mapping")
    assert not data.duplicated(["mapping", "stock"]).any()
    ref, split = [data.loc[data.mapping.eq(m)].set_index("stock") for m in ["Baseline", "Split"]]
    demolition = {"A005": "0.05", "A010": "0.10", "A020": "0.20"}
    original = {"U00": "0", "U06": "6.4"}
    insulation = {"S55": 50, "S82": 80}
    areas = {"NGRP": "998.3", "UBA": "960.1"}
    heat = {
        "V1": "30% heat pumps, 45% district heating, 25% biomass",
        "V2": "39% heat pumps, 38% district heating, 20% biomass, 2% gas, 1% oil",
    }
    # Order the stock profiles by heat mix, area, insulation split, original
    # share and demolition in both panels. Each profile has three PV uptake levels.
    rows = list(product(areas, insulation, original, demolition))
    keys = {mix: [f"T2040_{area}_{a}_{u}_{s}_{mix}" for area, s, u, a in rows]
            for mix in heat}
    expected = {key for group in keys.values() for key in group}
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

    pitch = 9.5
    block = 19 + len(rows)*pitch
    first = 125
    bottom = first + len(heat)*block
    fig, ax, text, line = sheet(bottom+105)
    example = "T2040_NGRP_A020_U06_S55_V1"
    assert example in expected
    text(0, 7, "A", 10.3, bold=True)
    text(17, 7, "How does mapping detached houses by height affect the annual electricity balance?",
         9.5, bold=True)
    text(17, 22, "Demand follows the original loads for each mapping. PV30 covers 30% of each reference roof area.", 8.9)
    text(0, 40, "B", 10.3, bold=True)
    text(17, 40, "How does this change in mapping affect the benefit of giving taller buildings PV first?",
         9.3, bold=True)
    text(17, 55, "Annual electricity demand is fixed at 30 TWh and installed PV capacity at 29.54 GWp.", 8.9)
    line(0, 66, 510, 66)
    ax.scatter([5, 245], [78, 78], s=23, fc=["white", INK], ec=INK, lw=1.2)
    text(14, 78, "Joint mapping", 8.8, bold=True)
    text(91, 78, "One two-storey archetype", 8.55)
    text(254, 78, "Height-specific mapping", 8.8, bold=True)
    text(380, 78, "One and two storeys", 8.55)
    line(0, 89, 510, 89)
    for x, name, unit in [(18, "NFA", "(10⁶ m²)"), (59, "20/30 cm", "split (%)"),
                          (104, "Original", "NFA (%)"), (154, "Demolition", "(%/year)")]:
        text(x, 100, name, 8.4, "center", INK, True)
        text(x, 116, unit, 8.4, "center")
    text(264, 100, "A   Annual balance (TWh/year)", 8.6, "center", INK, True)
    text(429, 100, "B   Gain in surplus share (pp)", 8.6, "center", INK, True)
    axis_a = lambda v: 191 + (v+3)*146/6
    axis_b = lambda v: 355 + (v-4)*148/4
    axes = [(axis_a, range(-3, 4), "PV30_gap_TWh"), (axis_b, range(4, 9), "difference_pp")]
    for axis, ticks, field in axes:
        for v in ticks:
            text(axis(v), 116, str(v).replace("-", "−"), 8.4, "center", INK, True)
    for j, (mix, description) in enumerate(heat.items()):
        col = SUPPLY[mix]
        top = first+j*block
        ax.add_patch(Rectangle((0, top), 510, 19, color=tint(col, .11), lw=0))
        ax.add_patch(Rectangle((0, top), 3, 19, color=col, lw=0))
        text(9, top+9.5, mix, 9.5, colour=col, bold=True)
        text(32, top+9.5, description, 8.75, bold=True)
        top += 19
        end = top + len(rows)*pitch
        for axis, ticks, field in axes:
            for v in ticks:
                line(axis(v), top, axis(v), end, INK if v == 0 else GRID, 1 if v == 0 else .6)
        for x in (182, 345):
            line(x, top, x, end, "#ABBBC4")
        for i, (area, s, u, a) in enumerate(rows):
            y = top + i*pitch
            if keys[mix][i] == example:
                ax.add_patch(Rectangle((130, y), 380, pitch, fc="#FFEBB8", lw=0, zorder=.5))
            if i and i % 3 == 0:
                start = 0 if i % 12 == 0 else 37 if i % 6 == 0 else 82
                line(start, y, 510, y, "#96A9B2" if start == 0 else GRID, .9 if start == 0 else .6)
            if i % 12 == 0:
                text(18, y+6*pitch, areas[area], 9.2, "center", INK, True)
            if i % 6 == 0:
                pct = insulation[s]
                text(59, y+3*pitch-5, f"{pct}:{100-pct}", 8.7, "center")
                dx = 36*pct/100
                for off, w, lab in [(0, dx, "20 cm"), (dx, 36-dx, "30 cm")]:
                    ax.add_patch(Rectangle((41+off, y+3*pitch+2), w, 5,
                                           facecolor=ENVELOPE[lab], lw=0))
                line(41+dx, y+3*pitch+2, 41+dx, y+3*pitch+7, "white", .8)
            if i % 3 == 0:
                text(104, y+1.5*pitch, original[u], 8.7, "center")
            y += pitch/2
            text(154, y, demolition[a], 8.3, "center")
            key = keys[mix][i]
            for axis, ticks, field in axes:
                left, right = axis(ref.at[key, field]), axis(split.at[key, field])
                line(left, y, right, y, tint(col, .52), 2)
                ax.scatter([left, right], [y, y], s=17, facecolor=["white", col],
                           edgecolor=col, lw=1.15, zorder=4)
    for axis, ticks, field in axes:
        for v in ticks:
            text(axis(v), bottom+7, str(v).replace("-", "−"), 8.4, "center", INK, True)
    bottom += 16
    line(0, bottom, 510, bottom, INK)
    text(0, bottom+10, "Medians for 48 profiles", 8.4, bold=True)
    for x, label in [(220, "Balance (A)"), (319, "Low-rise first"), (400, "Tall first"), (507, "Paired gain (B)")]:
        text(x, bottom+10, label, 8.4, "right", INK, True)
    line(0, bottom+20, 510, bottom+20)
    for i, (name, d) in enumerate([("Joint mapping", ref), ("Height-specific mapping", split)]):
        y = bottom+31 + i*15
        ax.scatter(6, y, s=21, ec=INK, fc="white" if i == 0 else INK, lw=1.2)
        text(16, y, name, 8.5)
        for x, field, unit in [(220, "PV30_gap_TWh", " TWh"), (319, "Low-rise", "%"),
                               (400, "Tall", "%"), (507, "difference_pp", " pp")]:
            value = d[field].median()
            fmt = f"{value:+.2f}" if x == 220 else (f"{value:+.1f}" if x == 507 else f"{value:.1f}")
            text(x, y, fmt.replace("-", "−")+unit, 8.65, "right", INK, True)
    line(0, bottom+56, 510, bottom+56)
    text(0, bottom+67, "B shows the share of total NFA with a surplus under Tall first minus Low-rise first, in percentage points (pp).", 8.5)
    ax.add_patch(Rectangle((0, bottom+75), 12, 9, fc="#FFEBB8", ec="#CD9C34", lw=.6))
    a, b = [f"{ref.at[example, field]:+.2f} to {split.at[example, field]:+.2f}".replace("-", "−")
            for field in ("PV30_gap_TWh", "difference_pp")]
    text(18, bottom+80, f"Highlighted profile    ·    A   {a} TWh/year    ·    B   {b} pp", 8.6, bold=True)
    return save(fig, "catalogue_mapping")


@styled
def demand_response(df):
    d = df.query("library == 'V7' and test == 'Uniform reduction'")
    groups = d.groupby("reduction_pct")
    assert (groups.size()==48).all() and len(groups)==5
    fig, axes = plt.subplots(1,2,figsize=(7.08,3.7),sharey=True)
    fig.subplots_adjust(left=.085,right=.93,bottom=.2,top=.75,wspace=.18)
    for ax, title, first, second in [
            (axes[0],"A   Area with an electricity surplus","fixed_mix_positive_pct","positive_pct"),
            (axes[1],"B   Floor area in buildings with PV",None,"pv_equipped_pct")]:
        for field,col,marker,label in [(first,PURPLE,"o","Original PV allocation"),(second,TEAL,"s","PV reduced to restore balance")]:
            stats = groups[field or second].agg(["min","median","max"])
            if field is None:
                stats.iloc[:]=stats.iloc[0].values
            x=stats.index.to_numpy()
            ax.fill_between(x,stats["min"],stats["max"],color=col,alpha=.12,lw=0)
            ax.plot(x,stats["median"],color=col,marker=marker,ms=4,label=label,lw=2)
            ax.text(25.8,stats["median"].iloc[-1],f'{stats["median"].iloc[-1]:.1f}',va="center",color=col,fontsize=8.7)
        ax.set(ylim=(31,50),xlim=(-1,30),xticks=x,yticks=[32,36,40,44,48])
        ax.set_title(title, fontsize=9.1,loc="left")
        ax.grid(axis="y")
        ax.set_xlabel("Reduction in user electricity (%)",fontsize=8.7)
        ax.tick_params(labelsize=8.7)
    axes[0].set_ylabel("Net floor area (%)",fontsize=9)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=2,fontsize=9)
    return save(fig, "user_electricity_threshold")
