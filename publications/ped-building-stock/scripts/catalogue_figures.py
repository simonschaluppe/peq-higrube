"""Print figures for notebook 03 section 7. Read archived model outputs and national projections."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle
from catalogue_views import paired_sets, distributions
from figure_style import (ROOT, BLUE, TEAL, ORANGE, PURPLE, INK, GRID, TABLES,
                          export_pathway_icons, pathway_icon, save, styled)
from paper_figures import GEOMETRIES, PRIMARY, table
from stock_inputs import BASE

@styled
def workflow():
    """Show the two weighting designs as parallel uses of one catalogue."""
    from catalogue_views import sheet, tint

    export_pathway_icons()
    stocks = table("stock_v7").set_index("scenario")
    base = stocks.loc[BASE]
    cases = pd.read_csv(TABLES / "matrix_inputs.csv", sep=";")
    profile = cases.ID.str.rsplit("_", n=1).str[0]
    uptake = (100 * (1 - cases.PV_PV0)).round(5)
    assert len(stocks) == 5 and len(cases) == 144 and profile.nunique() == 48
    assert set(uptake) == {25, 40, 55} and uptake.groupby(profile).nunique().eq(3).all()

    fig, ax, text, line = sheet(307)

    def arrow(x, y, end):
        ax.annotate("", xy=(x, end), xytext=(x, y),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1,
                                    shrinkA=0, shrinkB=0, mutation_scale=10))

    text(255, 10, f"One catalogue of {base.configurations:,.0f} building configurations",
         12, "center", INK, True)
    text(255, 28, "Geometry · envelope · heat supply · PV size · control · climate · thermal mass",
         9.5, "center")
    text(255, 45, "8,760 hours → annual electricity and primary energy balances per m² of net floor area (NFA)",
         8.95, "center", BLUE, True)
    line(255, 55, 255, 62, INK, 1.1)
    line(124, 62, 386, 62, INK, 1.1)
    for x, colour, title, first, second, result, detail in [
        (0, TEAL, "Stock scenarios", "2024 reference stock",
         f"{base.nfa_million_m2:.1f} million m² across {base.occupied:,.0f} configurations",
         "4 stock scenarios for 2040",
         ["Main · Efficiency", "District heating · Electrification"]),
        (262, ORANGE, "Sensitivity analysis", "48 stock profiles for 2040",
         "Floor area · demolition · original envelope share\nInsulation mix · heating mix",
         "144 sensitivity cases",
         ["Three PV uptake levels per profile", "25%, 40% or 55% of NFA with PV"]),
    ]:
        mid = x + 124
        arrow(mid, 62, 74)
        ax.add_patch(Rectangle((x, 77), 248, 135, fc=tint(colour, .06), lw=0))
        line(x, 77, x+248, 77, colour, 2)
        text(mid, 92, title, 11.3, "center", colour, True)
        text(mid, 109, first, 9.8, "center", INK, True)
        text(mid, 127, second, 8.8, "center")
        arrow(mid, 141, 152)
        text(mid, 164, result, 10.1, "center", colour, True)
        text(mid, 182, detail[0], 9.25, "center")
        text(mid, 197, detail[1], 9.25, "center")
        line(mid, 212, mid, 225, INK, 1.1)
    line(124, 225, 386, 225, INK, 1.1)
    arrow(255, 225, 238)
    text(255, 251, "Weight each configuration by its assigned floor area", 10.4, "center", INK, True)
    text(255, 268, "Annual energy totals (TWh/year) and share of NFA with a surplus (%)", 9.4, "center")
    line(0, 281, 510, 281)
    text(255, 296, "Compare building demand and on-site PV with five national projections for 2040",
         9.6, "center", BLUE, True)
    return save(fig, "catalogue_workflow")


@styled
def pairs():
    """Equal-weight catalogue surplus frequencies on a single 0–100% domain."""
    from catalogue_views import sheet, tint
    from figure_style import ENVELOPE, PV_LEVELS

    data = table("positive_energy_shares_summary")
    systems = {"WP_Luft": "Air-source HP", "WP_Sole": "Ground-source HP",
               "WP_Sole_fc": "Ground HP, free cooling", "WP_Wasser": "Groundwater HP",
               "FW_Wien": "Vienna district heat", "FW_erneuerbar": "Renewable district heat",
               "Biomasse": "Biomass", "Erdgas": "Gas", "Oel": "Oil", "Elektro": "Direct electric"}
    absent = data.loc[data.spalte.eq("0.0") & data.kriterium.isin(["strom_positiv", "pe_positiv"])]
    assert len(absent) == 2*len(GEOMETRIES) and absent.anteil.eq(0).all()
    fig, ax, text, line = sheet(486)
    text(0, 9, "Configurations with an annual surplus (%)", 10.1, bold=True)
    for x, name, symbol, colour in [(309, "Electricity", "o", PURPLE), (389, "Primary energy", "D", PRIMARY)]:
        ax.scatter(x, 9, marker=symbol, s=22, facecolor=colour if symbol == "o" else "white",
                   edgecolor=colour, lw=1.1)
        text(x+8, 9, name, 8.8, colour=colour, bold=True)
    line(0, 23, 510, 23)
    text(0, 37, "A   Archetype and PV system size", 9.8, bold=True)
    text(510, 37, "No surplus without PV", 8.8, "right")
    text(0, 256, "B   Heat supply and envelope package", 9.8, bold=True)
    groups = [
        (GEOMETRIES, ["0.3", "0.7", "0.9"], ["PV30", "PV70", "PV90"], 56, PV_LEVELS),
        (systems, ["unsaniert", "10 cm", "20 cm", "30 cm"], list(ENVELOPE),
         275, list(ENVELOPE.values()))]
    for labels, levels, titles, y0, colours in groups:
        for i, (key, label) in enumerate(labels.items()):
            y = y0+32+16*i
            if labels is GEOMETRIES:
                c = BLUE if key.startswith("NiWo") else ORANGE
                fill = tint(c, .033+.017*int(key[-2]))
                ax.add_patch(Rectangle((0, y-7.5), 2.2, 15, color=c, lw=0))
            else:
                fill = "#EFF4F7" if i % 2 == 0 else "#F9FBFC"
            ax.add_patch(Rectangle((0, y-7.5), 510, 15, color=fill, lw=0, zorder=-1))
            text(5, y, label, 8.8)
        pitch = 404 / len(levels)
        for j, (level, title, hue) in enumerate(zip(levels, titles, colours)):
            g = data[data.spalte.eq(level)].pivot(index="zeile", columns="kriterium", values="anteil").loc[list(labels)]
            left, width = 115+j*pitch, pitch-18
            centre = left+width/2
            line(left, y0+6, left+width, y0+6, hue, 2)
            text(centre, y0-2, title, 8.8, "center", INK, True)
            for x in (0, 50, 100):
                text(left+width*x/100, y0+15, str(x), 8.8, "center")
            for i, pair in enumerate(g.itertuples()):
                x1, x2 = left+width*pair.strom_positiv, left+width*pair.pe_positiv
                y = y0+32+16*i
                line(left, y, left+width, y, "#CAD5DC", .5)
                line(x1, y, x2, y, "#667E8E", 1.05)
                # Retain exact horizontal coordinates where the two symbols overlap.
                dy = 3.2 if abs(x1-x2) < 6.3 else 0
                ax.scatter(x1, y-dy, marker="o", s=18, color=PURPLE, zorder=3)
                ax.scatter(x2, y+dy, marker="D", s=15, facecolor="white", edgecolor=PRIMARY, lw=1, zorder=3)
    line(0, 467, 510, 467)
    text(0, 479, "Closely spaced points are separated vertically. HP = heat pump. Original includes the six age classes.", 8.8)
    return save(fig, "catalogue_pairs")


@styled
def geometry():
    """Separate area-weighted gross contributions from the resulting net by archetype."""
    from catalogue_views import sheet, tint

    g = table("electricity_by_geometry")
    area = table("catalogue_area_v7").pivot(index="geometry", columns="stock", values="nfa_m2")
    shares = 100*area/area.sum()
    np.testing.assert_allclose(shares.Reference, shares.Main, atol=1e-6)
    order = [k for k in GEOMETRIES if shares.at[k, "Reference"] > 0]
    assert len(order) == 8
    fig, ax, text, line = sheet(312)
    text(0, 9, "Annual electricity balance by archetype", 10.3, bold=True)
    text(510, 9, "TWh/year", 9.4, "right", INK, True)
    for x, col, label in [(0, ORANGE, "Deficit"), (66, TEAL, "Surplus")]:
        ax.add_patch(Rectangle((x, 22), 10, 7, color=col, lw=0))
        text(x+15, 26, label, 8.5)
    ax.scatter(137, 26, marker="D", s=20, color=INK)
    text(145, 26, "Net contribution", 8.5)
    text(510, 26, "NFA = net floor area", 8.3, "right")
    line(0, 38, 510, 38)
    text(0, 53, "Archetype", 8.6, bold=True)
    text(0, 69, "and storeys", 8.3)
    text(509, 53, "NFA", 8.5, "right", INK, True)
    text(509, 69, "share", 8.3, "right")
    for i, key in enumerate(order):
        y = 93 + 24*i
        c = BLUE if key.startswith("NiWo") else ORANGE
        shade = tint(c, .033+.017*int(key[-2]))
        ax.add_patch(Rectangle((0, y-11), 510, 22, color=shade, lw=0, zorder=-1))
        ax.add_patch(Rectangle((0, y-11), 2.2, 22, color=c, lw=0))
        text(5, y, GEOMETRIES[key], 8.5)
        text(508, y, f"{shares.at[key, 'Main']:.1f}%", 8.4, "right")
    line(0, 278, 510, 278, INK)
    text(5, 290, "Whole stock", 8.5, bold=True)
    text(508, 290, "100%", 8.4, "right", INK, True)
    for year, title, x in [(2024, "2024   Reference", 99), (2040, "2040   Main", 292)]:
        v = g.loc[g.year.eq(year)].set_index("geometry")
        assert v.loc[~v.index.isin(order), ["surplus", "deficit"]].eq(0).all().all()
        v = v.loc[order]
        net = v.surplus + v.deficit
        assert v.deficit.between(-8, 0).all() and v.surplus.between(0, 8).all()
        if year == 2040:
            pathway_icon(ax, x+5, 53, "Main", size=10)
        text(x+(14 if year == 2040 else 0), 53, title, 9.3, bold=True)
        text(x+174, 69, "Net", 8.3, "right", INK, True)
        centre, unit = x+66, 8.25
        for tick in range(-8, 9, 4):
            pos = centre + tick*unit
            text(pos, 69, str(tick).replace("-", "−"), 8.3, "center")
            line(pos, 80, pos, 273, GRID, .55)
        for i, key in enumerate(order):
            y = 93 + 24*i
            for value, colour in [(v.at[key, "deficit"], ORANGE), (v.at[key, "surplus"], TEAL)]:
                ax.add_patch(Rectangle((centre, y-5.8), value*unit, 11.6, color=colour, lw=0, zorder=2.1))
            ax.scatter(centre+net[key]*unit, y, marker="D", s=29, color=INK, edgecolor="white", lw=.8, zorder=4)
            text(x+174, y, f"{net[key]:+.2f}".replace("-", "−"), 8.6, "right", INK, True)
        line(centre, 80, centre, 273, INK, .8)
        text(x, 290, f"{v.deficit.sum():.2f}".replace("-", "−"), 8.55, colour=ORANGE, bold=True)
        text(x+132, 290, f"{v.surplus.sum():+.2f}", 8.55, "right", TEAL, True)
        text(x+174, 290, f"{net.sum():+.2f}".replace("-", "−"), 8.55, "right", INK, True)
    text(0, 307, "Each archetype has the same NFA share in 2024 and Main. Totals use unrounded contributions.", 8.3)
    return save(fig, "catalogue_geometry")


def draw():
    from catalogue_comparison import stock_path, roof_example, matched_changes, scenarios
    from catalogue_release import export
    from benchmarks import user_threshold_figure
    from paper_figures import cohorts
    from figure_style import style_supplement
    from catalogue_types import heating, demand_panels
    from transition_views import draw as transitions
    from supplement_views import balance_clouds, flex_scatter, signal_shares
    df, areas = export()
    plots = {"catalogue_workflow": workflow(), "catalogue_stock_path": stock_path(),
             "heating_demand_plausibility_linear_v5_v7": heating(),
             "catalogue_roofs": roof_example(),
             "catalogue_distributions": distributions(df, areas),
             "catalogue_changes": matched_changes(), "catalogue_geometry": geometry(),
             "catalogue_scenarios": scenarios(), **transitions(),
             "catalogue_mapping": paired_sets(),
             "catalogue_pairs": pairs(),
             "user_electricity_threshold": user_threshold_figure(table("user_electricity_threshold"))}
    for fig in cohorts(table("pv_heat_sensitivity"), table("pv_cohort_shares")):
        plt.close(fig)
    for fig in (*demand_panels(), balance_clouds(), flex_scatter(),
                signal_shares(table("wind_grid_types"), table("wind_grid_sector"))):
        plt.close(fig)
    style_supplement()
    build = ROOT / "_preview/build"
    build.mkdir(parents=True, exist_ok=True)
    for name, plot in plots.items():
        plot.savefig(build / f"{name}.png", dpi=370, bbox_inches="tight")
    return tuple(plots.values())
