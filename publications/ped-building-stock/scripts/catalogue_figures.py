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

    fig, ax, text, line = sheet(315)

    def arrow(x, y, end):
        ax.annotate("", xy=(x, end), xytext=(x, y),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1,
                                    shrinkA=0, shrinkB=0, mutation_scale=10))

    text(255, 10, f"One catalogue of {base.configurations:,.0f} building configurations",
         12, "center", INK, True)
    text(255, 28, "Archetype · envelope class · heat supply · PV size · operating mode · climate · thermal mass",
         9.5, "center")
    text(255, 45, "8,760 hours → annual electricity and primary energy balances per m² of net floor area (NFA)",
         8.95, "center", BLUE, True)
    line(255, 55, 255, 62, INK, 1.1)
    line(124, 62, 386, 62, INK, 1.1)
    for x, colour, title, first, second, result in [
        (0, TEAL, "Stock scenarios", "2024 reference stock",
         f"{base.nfa_million_m2:.1f} million m² across {base.occupied:,.0f} configurations",
         "4 stock scenarios for 2040"),
        (262, ORANGE, "Sensitivity analysis", "48 stock profiles for 2040",
         "NFA · demolition · original envelope share\nInsulation mix · heat supply mix",
         "144 sensitivity cases"),
    ]:
        mid = x + 124
        arrow(mid, 62, 74)
        ax.add_patch(Rectangle((x, 77), 248, 143, fc=tint(colour, .06), lw=0))
        line(x, 77, x+248, 77, colour, 2)
        text(mid, 92, title, 11.3, "center", colour, True)
        text(mid, 109, first, 9.8, "center", INK, True)
        text(mid, 127, second, 8.8, "center")
        arrow(mid, 141, 152)
        text(mid, 164, result, 10.1, "center", colour, True)
        line(mid, 220, mid, 233, INK, 1.1)

    # Read in Table 2 order, using the same artwork as the later figures.
    from stock_inputs import PATHWAYS
    for i, name in enumerate(PATHWAYS.values()):
        x, y = (24, 136)[i % 2], 184 + 20*(i // 2)
        pathway_icon(ax, x, y, name, size=13)
        text(x+11, y, name, 9.5)
    text(386, 184, "Three PV uptake levels per profile", 9.5, "center")
    text(386, 204, "25%, 40% or 55% of NFA with PV", 9.5, "center")
    line(124, 233, 386, 233, INK, 1.1)
    arrow(255, 233, 246)
    text(255, 259, "Weight each configuration by its assigned floor area", 10.4, "center", INK, True)
    text(255, 276, "Annual stock balances (TWh/year) and surplus shares (% of total NFA)", 9.4, "center")
    line(0, 289, 510, 289)
    text(255, 304, "Compare building demand and on-site PV with five national projections for 2040",
         9.6, "center", BLUE, True)
    return save(fig, "catalogue_workflow")


@styled
def pairs(df):
    """Every annual balance, grouped two ways. Only the point layers are rasterised."""
    from catalogue_views import sheet, tint
    from figure_style import ENVELOPE, PV_LEVELS

    systems = {"WP_Luft": "Air-source HP", "WP_Sole": "Ground-source HP",
               "WP_Sole_fc": "GSHP + free cooling", "WP_Wasser": "Groundwater HP",
               "FW_Wien": "Vienna district heat", "FW_erneu": "Renewable district heat",
               "Bio": "Biomass", "Erdgas": "Gas", "Oel": "Oil", "Elektro": "Direct electric"}
    assert len(df) == 43200 and df.index.is_unique
    packages = df.envelope.map({"Neu_10cm": "10 cm", "Neu_20cm": "20 cm",
                                "Neu_30cm": "30 cm"}).fillna("Original")
    assert df.loc[packages == "Original", "envelope"].nunique() == 6
    indicators = [("electricity", "Electricity", PURPLE, "o", -5.3),
                  ("primary", "Primary energy", PRIMARY, "D", 5.3)]
    fig, ax, text, line = sheet(637)
    text(0, 9, "Annual balance per m² of net floor area", 10.5, bold=True)
    for (field, label, colour, marker, offset), x in zip(indicators, [294, 390]):
        ax.scatter(x, 9, marker=marker, s=22, facecolor=colour if marker=="o" else "white",
                   edgecolor=colour, lw=1.1)
        text(x+8, 9, label, 9, colour=colour, bold=True)
    text(0, 26, "Each mark represents one configuration. Surplus frequency is the percentage of configurations to the right of zero.", 8.4)
    line(0, 37, 510, 37)

    # A single linear scale keeps deficits comparable across indicators and panels.
    # A deterministic vertical jitter separates coincident marks without moving an x value.
    rng = np.random.default_rng(42)
    low, high, width = -1120, 400, 68
    panels = [
        (49, "A   Archetype and PV size", GEOMETRIES, df.geometry, df.roof_pv,
         ["PV0", "PV30", "PV70", "PV90"], ["#97A2AD", *PV_LEVELS]),
        (339, "B   Heat supply and envelope class", systems, df.heat_supply, packages,
         list(ENVELOPE), list(ENVELOPE.values()))]
    for top, title, labels, rows, cols, levels, colours in panels:
        text(0, top, title, 10, bold=True)
        text(509, top, "Annual balance (kWh/m²)   ·   Surplus frequency (%)", 8.5, "right")
        grouped = df.groupby([rows, cols], sort=False)
        assert set(rows) == set(labels) and set(cols) == set(levels)
        assert grouped.size().sum() == len(df)
        for i, (key, label) in enumerate(labels.items()):
            y = top + 50 + 24*i
            hue = BLUE if labels is systems or key.startswith("NiWo") else ORANGE
            fill = tint(hue, .064 if i%2 == 0 else .019)
            ax.add_patch(Rectangle((0, y-11.7), 510, 23.4, color=fill, lw=0, zorder=-3))
            text(2, y, label, 8.35)
        for j, (level, colour) in enumerate(zip(levels, colours)):
            left = 111 + j*100
            text(left+45, top+15, level, 8.9, "center", INK, True)
            line(left, top+22, left+96, top+22, colour, 1.65)
            zero = left-low*width/(high-low)
            text(left, top+30, "−1,120", 8.15)
            text(zero, top+30, "0", 8.15, "center")
            text(left+width, top+30, "400", 8.15, "center")
            text(left+96, top+30, "%", 8.15, "right", INK, True)
            ax.plot([zero, zero], [top+38, top+278], lw=.55, color="#465B70", zorder=2)
            for i, key in enumerate(labels):
                group = grouped.get_group((key, level))
                assert len(group) == (1080 if labels is GEOMETRIES else 2880 if level == "Original" else 480)
                for field, _, ink, marker, dy in indicators:
                    values = group[field+"_balance"].to_numpy()
                    assert (values >= low).all() and (values <= high).all()
                    positive = np.count_nonzero(values > 0)
                    assert positive == group[field+"_positive"].sum()
                    y = top + 50 + 24*i + dy
                    x = left + (values-low)*width/(high-low)
                    filled = marker == "o"
                    ax.scatter(x, y+rng.uniform(-3.65, 3.65, len(group)), marker=marker,
                               s=.64 if filled else .86, facecolors=ink if filled else "none",
                               edgecolors=ink, linewidths=0 if filled else .22, alpha=.29 if filled else .40,
                               rasterized=True, zorder=1)
                    text(left+96, y, f"{100*positive/len(group):.1f}", 8.25, "right", ink, True)
    line(0, 627, 510, 627)
    with plt.rc_context({"savefig.dpi": 360}):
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
    from paper_figures import cohorts, flows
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
             "catalogue_pairs": pairs(df),
             "stock_transformation": flows(table("measures_v7")),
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
