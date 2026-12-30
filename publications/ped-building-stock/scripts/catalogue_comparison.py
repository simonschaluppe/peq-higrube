"""Main-paper comparisons. Read frozen inputs only. See notebook 03, section 7."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

from benchmarks import national, weights
from figure_style import ENVELOPE, PV, SERVICES, DH, BIOMASS, BLUE, TEAL, ORANGE, PURPLE, GOLD, INK, GRID, ROOT, save, styled
from paper_figures import GEOMETRIES, PRIMARY, table
from stock_inputs import BASE, TARGET, PATHWAYS, MODEL

USES = {
    "Wohngebäude mit einer Wohnung": "One dwelling",
    "Wohngebäude mit zwei Wohnungen": "Two dwellings",
    "Wohngebäude mit drei und mehr Wohnungen": "3+ dwellings",
    "Gebäude für Gemeinschaften": "Communal living",
    "Groß- und Einzelhandelsgebäude": "Trade",
    "Industrie- und Lagergebäude": "Industry, storage",
    "Bürogebäude": "Offices",
    "Gebäude des Verkehrs- und Nachrichtenwesens": "Transport & ICT",
    "Hotels und ähnliche Gebäude": "Hotels & similar",
    "Gebäude für Kultur- und Freizeitzwecke sowie des Bildungs- und Gesundheitswesens":
        "Leisure, education\n& health",
}
CLASSES = dict(zip(
    ["vor1919", "1919-44", "1945-59", "1960-79", "1980-89", "Neu_10cm", "Neu_20cm", "Neu_30cm"],
    ["Pre-1919", "1919–44", "1945–59", "1960–79", "1980–89", "10 cm", "20 cm", "30 cm"]))
GEOS = {k: v
        for k, v in GEOMETRIES.items() if k not in ("EFH_1G", "RH_2G")}


def area_links():
    """Three adjacent area matrices in million m². No assumed four-way joint distribution."""
    origin = pd.read_csv(MODEL / "results/szenarien" / BASE / "Herkunftskohorten.csv", sep=";")
    assert set(origin.use) == set(USES) and set(origin.geometry) == set(GEOS)
    assert set(origin.quality) == set(CLASSES) and origin.ngf.ge(0).all()

    def pivot(d, a, b, field="ngf"):
        return d.pivot_table(index=a, columns=b, values=field, aggfunc="sum", fill_value=0) / 1e6

    u = pivot(origin, "use", "geometry").loc[list(USES), list(GEOS)]
    g = pivot(origin, "geometry", "quality").loc[list(GEOS), list(CLASSES)]
    initial, final = weights(BASE), weights(TARGET)
    keys = initial.index.str.split("|")
    ref = initial.groupby([keys.str[0], keys.str[1]]).sum().unstack(fill_value=0) / 1e6
    np.testing.assert_allclose(ref.loc[g.index, g.columns], g, rtol=0, atol=1e-7)
    np.testing.assert_allclose(u.sum(), g.sum(axis=1), rtol=0, atol=1e-7)
    after = final.groupby(final.index.str.split("|").str[1]).sum() / 1e6
    assert set(after.index) == set(CLASSES)
    retained = pivot(table("interventions_v7_main"), "pre_quality", "post_quality", "NGF_m2")
    assert set(retained.index) == set(retained.columns) == set(CLASSES)
    links = retained.loc[list(CLASSES), list(CLASSES)].copy()
    links["Demolition"] = g.sum() - retained.sum(axis=1)
    links.loc["Construction", list(CLASSES)] = after - retained.sum()
    links.at["Construction", "Demolition"] = 0
    if links.isna().any().any() or links.min().min() < -1e-6:
        raise ValueError("Check surviving area against both V7 stocks")
    links = links.clip(lower=0)
    np.testing.assert_allclose(links.sum(axis=1)[:-1], g.sum(), rtol=0, atol=1e-6)
    np.testing.assert_allclose(links.sum()[:-1], after.loc[list(CLASSES)], rtol=0, atol=1e-6)
    np.testing.assert_allclose(u.to_numpy().sum(), initial.sum()/1e6)
    np.testing.assert_allclose(g.to_numpy().sum()+links.loc["Construction"].sum()
                               -links.Demolition.sum(), final.sum()/1e6)
    return u, g, links


@styled
def stock_path():
    use, geo, flow = area_links()
    colours = dict(zip(USES, ["#DF8844", "#CE6237", "#A24230", "#773328", "#729348",
                                "#62819A", BLUE, "#358C99", "#A58AA9", PURPLE]))
    colours.update(zip(GEOS, ["#ED9950", "#DC7139", "#C55425", "#A33A2C",
                              "#76272A", "#7CAED6", "#437DAE", "#234E82"]))
    colours.update(zip(CLASSES, ["#992F31", "#BA4B32", "#D06B36", "#DF9646",
                                 "#D9BA4A", *list(ENVELOPE.values())[1:]]))
    colours.update(Construction=BLUE, Demolition=INK)
    fig, ax = plt.subplots(figsize=(7.08, 7.12))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 510), ylim=(513, 0))
    ax.axis("off")
    scale = .205
    # Each stock gets the same thickness per million m². Use extra space between
    # small classes for labels. Additions and removals are outside stock totals.
    cols = [
        ("Statistical use", "2024", USES, use.sum(axis=1), 0, 91),
        ("Geometry · storeys", "2024", GEOS, geo.sum(axis=1), 125, 235),
        ("Envelope class", "2024", CLASSES, geo.sum(), 281, 355),
        ("Envelope class", "2040 · Main", CLASSES, flow.sum()[:-1], 433, 507)]
    locations = []
    ax.text(0, 10, "Net floor area (NFA) in million m²", fontsize=10.4, weight="bold")
    ax.text(507, 10, "One scale for all flows", fontsize=8.5, ha="right", color=BLUE)
    ax.plot([0, 507], [18, 18], color=GRID, lw=.9)

    def label(x, y, title, value, col, align="center"):
        ax.text(x, y-2, title, ha=align, va="bottom", fontsize=8.15, weight="bold",
                linespacing=1, color=col)
        ax.text(x, y+1, f"{value:.1f} million m²", va="top", ha=align, fontsize=7.65, color=INK)

    for i, (head, period, names, totals, left, right) in enumerate(cols):
        x = (left + right) / 2
        ax.text(x, 32, head, ha="center", weight="bold", fontsize=8.8)
        ax.text(x, 45, period, ha="center", color=BLUE, weight="bold", fontsize=8.5)
        ax.text(x, 57, f"{totals.sum():.1f} million m²", ha="center", fontsize=8.2)
        ax.plot([left, right], [64, 64], lw=1.2, color=TEAL if i == 3 else BLUE)
        heights = totals * scale
        spacing = (369 - heights.sum())/(len(heights)-1)
        cursor = 77
        starts = {}
        for key, size in heights.items():
            starts[key] = cursor
            label(x, cursor+size/2, names[key], totals[key], INK)
            cursor += size + spacing
        locations.append(starts)
    ax.plot([279, 508], [459, 459], color=GRID, lw=.9)
    for i, name, value in [(2, "Construction", flow.loc["Construction"].sum()),
                           (3, "Demolition", flow.Demolition.sum())]:
        locations[i][name] = 485 - value*scale/2
        label(sum(cols[i][-2:])/2, 485, name, value, colours[name])
    ax.text(0, 479, "Changes during 2024–2040", weight="bold", fontsize=9.4)
    ax.text(0, 493, "New area enters the stock. Demolished area leaves it.", fontsize=8.4)
    t = np.linspace(0, 1, 36)
    for i, data in enumerate([use, geo, flow]):
        x0, x1 = cols[i][-1], cols[i+1][-2]
        start, end = locations[i].copy(), locations[i+1].copy()
        for a in data.index:
            for b in data.columns:
                size = data.at[a, b] * scale
                if size <= 0:
                    continue
                y = start[a] + (end[b]-start[a])*t*t*(3-2*t)
                tint = b if i == 1 or b == "Demolition" else a
                ax.fill_between(x0+(x1-x0)*t, y, y+size, linewidth=0,
                                color=colours[tint], alpha=.62)
                start[a] += size
                end[b] += size
        for x, totals, pos in [(x0, data.sum(axis=1), locations[i]), (x1, data.sum(), locations[i+1])]:
            for key, value in totals.items():
                ax.add_patch(Rectangle((x-1.6, pos[key]), 3.2, value*scale, color=colours[key], lw=0))
    return save(fig, "catalogue_stock_path")


@styled
def matched_changes():
    frame = table("positive_energy_determinants_summary").set_index("wechsel")
    rows = {
        "Unrefurbished → 10 cm": "Original → 10 cm",
        "10 cm → 20 cm": "10 cm → 20 cm",
        "20 cm → 30 cm": "20 cm → 30 cm",
        "Natural gas → air-to-water HP": "Gas → air-source HP",
        "Natural gas → GSHP": "Gas → ground-source HP",
        "Natural gas → groundwater HP": "Gas → groundwater HP",
        "Natural gas → DH Vienna mix": "Gas → Vienna district heat",
        "Natural gas → DH renewable": "Gas → renewable district heat",
        "Natural gas → biomass": "Gas → biomass",
        "Air-to-water HP → GSHP": "Air-source → ground-source HP",
        "PV 0 → 30 %": "PV coverage 0 → 30%",
        "PV 30 → 70 %": "PV coverage 30 → 70%",
        "PV 70 → 90 %": "PV coverage 70 → 90%",
        "Reference → flexible operation": "Conventional → flexible",
        "Light → heavy": "Light → heavy construction",
        "Innsbruck → Vienna": "Innsbruck → Vienna"}
    assert set(rows) == set(frame.index) and frame.index.is_unique
    values = frame.loc[list(rows)]
    y = np.arange(len(values)) + np.repeat([0, .6, 1.2, 1.8], [3, 7, 3, 3])
    fig, axes = plt.subplots(1, 2, figsize=(7.08, 5.55), sharey=True)
    fig.subplots_adjust(left=.385, right=.985, bottom=.105, top=.91, wspace=.23)
    for ax, col, label, colour, lim, step in [
            (axes[0], "strom", "(A)  Electricity", PURPLE, 60, 30),
            (axes[1], "pe", "(B)  Primary energy", PRIMARY, 140, 70)]:
        ax.set_title(label, fontsize=10, color=colour)
        vals = values[f"delta_{col}_saldo_median"]
        ax.set(xlim=(-1.08*lim, 1.08*lim), ylim=(y[-1]+.65, -.65), yticks=y,
               yticklabels=list(rows.values()), xticks=np.arange(-lim, lim+1, step))
        ax.tick_params(labelsize=8.25)
        ax.grid(axis="x", alpha=.55)
        ax.spines["left"].set_visible(False)
        ax.axvline(0, color=INK, lw=1)
        for h in (2.8, 10.4, 14):
            ax.axhline(h, color=GRID, lw=.8)
        ax.barh(y, vals, height=.54, color=colour)
        for yi, v in zip(y, vals):
            txt = f"{v:+.1f}" if abs(v) >= .05 else "0.0"
            direction = 1 if v >= 0 else -1
            inset = abs(v) > .55*lim
            side = -direction if inset else direction
            ax.text(v + side*lim*.05, yi, txt, va="center", ha="left" if side > 0 else "right",
                    color="white" if inset else INK, weight="bold", fontsize=7.9)
    # Endpoints describe the compared presets. Bar colours encode the balance.
    ax = axes[0]
    ax.set_yticklabels(["", "", "", *list(rows.values())[3:]])
    for yi, (before, after) in zip(y[:3], zip(ENVELOPE, list(ENVELOPE)[1:])):
        trans = ax.get_yaxis_transform()
        for x, name in ((-.95, before), (-.36, after)):
            ax.scatter(x, yi, s=44, marker="s", color=ENVELOPE[name],
                       transform=trans, clip_on=False, linewidths=0)
            ax.text(x+.047, yi, name, va="center", fontsize=8.25, transform=trans)
        ax.text(-.494, yi, "→", transform=trans, ha="center", va="center", fontsize=10)
    fig.text(.5, .012, "Median change in annual balance per m² NFA (kWh or kWh of primary energy)",
             ha="center", fontsize=8.7)
    return save(fig, "catalogue_changes")


def scenario_data():
    order = ["transition_2040", "wem_2023", "wam_2023", "wem_2025", "wam_2025"]
    ref = national().set_index("Szenario").loc[order]
    v7 = table("stock_v7").set_index("scenario").loc[list(PATHWAYS)]
    def read(name):
        df = pd.read_csv(ROOT.parents[1] / "Daten/sektorenmodell" / f"{name}_2040.csv")
        assert df.year.eq(2040).all()
        wide = df.pivot(index="scenario", columns="metric", values="value_pj").loc[order]
        assert not wide.isna().any().any()
        return wide / 3.6
    gen, use = read("stromerzeugung"), read("strombedarf")
    np.testing.assert_allclose(gen.pv, ref["PV national"])
    np.testing.assert_allclose(use.gebaeude, ref["Gebäudestrom"])
    np.testing.assert_allclose(use.electricity_demand_published_total, ref["Österreich"])
    np.testing.assert_allclose(v7.pv_TWh_a-v7.electricity_TWh_a, v7.electricity_balance_TWh_a)
    np.testing.assert_allclose(v7.electricity_TWh_a+v7.district_heat_TWh_a+v7.biomass_TWh_a, v7.final_TWh_a)
    return gen, use, ref, v7


@styled
def scenarios():
    """Compare gross electricity before on-site use. No implied assignment of PV to demand."""
    gen, use, ref, v7 = scenario_data()
    imports = gen.pop("net_imports")
    annual_g = gen.pop("generation_published_total")
    annual_d = use.pop("electricity_demand_published_total")
    labels = ["Transition", "WEM 2023", "WAM 2023", "WEM 2025", "WAM 2025"]
    paths = ["Main", "Efficiency", "District heating", "Electrification"]
    gen_legend = [
        ("pv", "PV", PV), ("hydro", "Hydro", BLUE), ("wind", "Wind", "#80BADC"),
        ("biomass", "Biomass", BIOMASS), ("fossil", "Fossil", ORANGE),
        ("geothermal", "Other renewables", "#E1A347"), ("hydrogen_electricity", "Hydrogen", "#A788B6")]
    demand_legend = [
        ("gebaeude", "Buildings", PURPLE), ("industrie", "Industry", "#607691"),
        ("verkehr", "Transport", "#A8C6D9"), ("landwirtschaft", "Agriculture", "#C1BE72"),
        ("transportverluste", "Grid losses", "#CC773E"),
        ("verbrauch_sektor_energie", "Energy sector", "#4F9B8C"),
        ("umwandlungseinsatz", "Conversion", "#8D9499")]
    fig, ax = plt.subplots(figsize=(7.08, 9.02))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 510), ylim=(650, 0))
    ax.axis("off")

    def txt(x, y, s, align="left", size=8.5, bold=False, colour=INK):
        ax.text(x, y, s, fontsize=size, ha=align, va="center", color=colour,
                weight="bold" if bold else "regular")

    def rule(y):
        ax.plot([0, 509], [y, y], color=GRID, lw=.8)

    def bar(x, y, length, height, colour):
        ax.add_patch(Rectangle((x, y-height/2), length, height, color=colour, lw=0))

    def key(x, y, label, colour):
        bar(x, y, 6, 6, colour)
        txt(x+9, y, label, size=7.65)

    txt(0, 8, "A   National electricity mix in 2040", size=10.6, bold=True)
    txt(509, 8, "TWh/year", "right", 9, True)
    for y, title, legend, positions in [
            (28, "Generation", gen_legend, [70, 127, 188, 245, 308, 360, 452]),
            (42, "Demand", demand_legend, [70, 127, 188, 245, 308, 372, 448])]:
        txt(0, y, title, size=8.3, bold=True)
        for (_, name, colour), x in zip(legend, positions):
            key(x, y, name, colour)
    rule(54)
    x0, length = 88, 305
    for v in range(0, 126, 25):
        x = x0+length*v/130
        txt(x, 65, str(v), "center", 7.8)
        ax.plot([x, x], [74, 221], color=GRID, lw=.6, zorder=-1)
    txt(418, 65, "Total", "center", 8.2, True)
    txt(478, 65, "Net trade", "center", 8.2, True)
    for i, label in enumerate(labels):
        y = 87+30*i
        if i % 2 == 0:
            ax.add_patch(Rectangle((0, y-14), 510, 28, fc="#E8F0F6" if i==0 else "#F5F8FA", ec="none", zorder=-2))
        txt(0, y, label, bold=True)
        txt(478, y, ("→ " if imports.iloc[i]>0 else "← ")+f"{abs(imports.iloc[i]):.1f}", "center", 8.8)
        for dy, tag, frame, legend, totals in [
                (-6, "G", gen, gen_legend, annual_g), (6, "D", use, demand_legend, annual_d)]:
            txt(80, y+dy, tag, "center", 7.8, True)
            assert set(frame) == {col for col, _, _ in legend}
            x = x0
            for j, (col, _, colour) in enumerate(legend):
                width = frame[col].iloc[i]*length/130
                bar(x, y+dy, width, 9.5, colour)
                if j == 0:
                    share = 100*frame[col].iloc[i]/totals.iloc[i]
                    txt(x+width/2, y+dy, f"{share:.1f}%", "center", 7.05, True, "#102918" if tag=="G" else "white")
                x += width
            txt(418, y+dy, f"{totals.iloc[i]:.1f}", "center", 8.4)
    txt(508, 229, "G   Generation       D   Demand          →  Net import       ←  Net export", "right", 7.7)
    rule(236)
    txt(0, 248, "B   Building demand and PV supply in 2040", size=10.4, bold=True)
    txt(509, 248, "TWh/year", "right", 9, True)
    txt(0, 264, "Projections", bold=True, size=8.3)
    txt(0, 275, "PV at all sites", size=8.2, colour=INK)
    headings = [(91, 45, "Building electricity", PURPLE), (235, 45, "PV generation", PV),
                (379, 120, "Building final energy", INK)]
    for x, limit, title, colour in headings:
        txt(x+63, 264, title, "center", 8.55, True, INK if colour==PV else colour)
        for v in np.linspace(0, limit, 4):
            px = x + v/limit*95
            txt(px, 273, f"{v:.0f}", "center", 7.7)
            ax.plot([px, px], [282, 371], color=GRID, lw=.6, zorder=-1)
            ax.plot([px, px], [402, 473], color=GRID, lw=.6, zorder=-1)
    for i, label in enumerate(labels+paths):
        model = i >= 5
        row = v7.iloc[i-5] if model else ref.iloc[i]
        y = (410 + 18*(i-5)) if model else (290 + 18*i)
        if i in (0,5):
            ax.add_patch(Rectangle((0,y-8.6),510,17.2,fc="#E8F0F6",ec="none",zorder=-2))
        txt(0, y, label, size=8.45, bold=i in (0,5))
        for (x, limit, _, colour), col, field in zip(
                headings, ["Gebäudestrom", "PV national", "Endenergie Gebäude"],
                ["electricity_TWh_a", "pv_TWh_a", "final_TWh_a"]):
            value = row[field] if model else row[col]
            parts = [(value, colour if field != "final_TWh_a" else "#8D9CA8")]
            if model and field == "electricity_TWh_a":
                parts = [(row.user_TWh_a, PURPLE), (value-row.user_TWh_a, SERVICES)]
            if model and field == "final_TWh_a":
                parts = [(row.electricity_TWh_a, PURPLE), (row.district_heat_TWh_a, DH),
                         (row.biomass_TWh_a, BIOMASS)]
            xx = x
            for v, c in parts:
                width = 95*v/limit
                bar(xx, y, width, 10.5, c)
                xx += width
            txt(x+129, y, f"{value:.2f}", "right", 8.05, True)
    rule(377)
    txt(0, 388, "Model pathways", size=8.25, bold=True)
    txt(0, 398, "Roof PV only", size=8.05, colour=TEAL)
    key(91, 390, "User loads", PURPLE)
    key(150, 390, "Services", SERVICES)
    key(235, 390, "Rooftop PV", PV)
    key(332, 390, "Electricity", PURPLE)
    key(387, 390, "District heat", DH)
    key(453, 390, "Biomass", BIOMASS)
    rule(479)
    txt(0, 494, "C   Annual balances and surplus area by pathway", size=10.5, bold=True)
    txt(194, 514, "Balance (TWh/year)", "center", 8.8, True)
    txt(401, 514, "NFA with a surplus (%)", "center", 8.8, True)
    for x, c, name, field, perc in [
            (103, PURPLE, "Electricity", "electricity_balance_TWh_a", False),
            (208, PRIMARY, "Primary energy", "primary_balance_TWh_a", False),
            (316, PURPLE, "Electricity", "positive_electricity_area_pct", True),
            (418, PRIMARY, "Primary energy", "positive_primary_area_pct", True)]:
        txt(x+41, 528, name, "center", 8.5, True, c)
        if perc:
            for i, v in enumerate(v7[field]):
                bar(x, 547+19*i, 56, 8.5, "#E4EBEF")
                bar(x, 547+19*i, v*56/50, 8.5, c)
                txt(x+84, 547+19*i, f"{v:.1f}", "right", 8.5, True, c)
        else:
            for i, v in enumerate(v7[field]):
                txt(x+41, 547+19*i, f"{v:+.2f}", "center", 9.2, True, c)
    rule(536)
    for i, label in enumerate(paths):
        txt(0, 547+19*i, label, size=8.5)
    txt(509, 618, "Both area bars run from 0 to 50% of net floor area (NFA).", "right", 7.9)
    rule(626)
    txt(0, 639, "Main vs Transition", size=8.6, bold=True)
    demand_gap = v7.electricity_TWh_a.iloc[0] - ref["Gebäudestrom"].iloc[0]
    ratio = v7.pv_TWh_a.iloc[0] / ref["PV national"].iloc[0]
    txt(105, 639, f"Building electricity  {demand_gap:+.2f} TWh/year      Roof PV  {ratio:.1%} of national PV", size=8.4)
    return save(fig, "catalogue_scenarios")


@styled
def roof_example():
    """Look up 30 existing keys. The example changes only geometry/use and roof coverage."""
    from benchmarks import configuration_rates
    rates = configuration_rates()
    covers = (30, 70, 90)
    examples = []
    for cover in covers:
        keys = [f"{g}|Neu_20cm|WP_Luft|PV{cover}|noFlex|Wien|mittel" for g in GEOMETRIES]
        df = rates.loc[keys]
        np.testing.assert_allclose(df.demand, df[["EUI_plugAuxLight", "EUIh_el", "EUIc_el",
                                                 "EUIdhw_el", "EUIv_el"]].sum(axis=1))
        examples.append(df)
    demand = examples[0].demand.to_numpy()
    user = examples[0].EUI_plugAuxLight.to_numpy()
    for df in examples[1:]:
        np.testing.assert_allclose(df.demand, demand)
        np.testing.assert_allclose(df.EUI_plugAuxLight, user)
    fig, (a, b) = plt.subplots(1, 2, sharey=True, figsize=(7.08, 4.65),
                              gridspec_kw={"width_ratios": [1.12, 1]})
    fig.subplots_adjust(left=.245, right=.995, bottom=.12, top=.80, wspace=.12)
    y = np.arange(len(demand))
    a.grid(axis="x", alpha=.55)
    for i, g in enumerate(GEOMETRIES):
        a.axhspan(i-.47, i+.47, color=BLUE if g.startswith("NiWo") else ORANGE,
                  lw=0, alpha=.033+.017*int(g[-2]), zorder=-1)
    a.barh(y, user, color=PURPLE, height=.59, label="User loads")
    a.barh(y, demand-user, left=user, color=SERVICES, height=.59, label="Building services")
    a.set(yticks=y, yticklabels=list(GEOMETRIES.values()), ylim=(9.5, -.5),
          xlim=(0, 72), xticks=[0, 20, 40, 60])
    a.tick_params(labelsize=8.5)
    for i, v in enumerate(demand):
        a.text(v+1.4, i, f"{v:.1f}", va="center", fontsize=8.2)
    a.legend(ncol=2, loc="lower left", bbox_to_anchor=(-.04, 1.01),
             handlelength=1, columnspacing=.7, fontsize=8.1)
    b.set(xlim=(0, 3))
    b.axis("off")
    for x, (cover, df) in enumerate(zip(covers, examples)):
        b.text(x+.5, -.98, f"{cover}%", ha="center", va="center", weight="bold", fontsize=9)
        for i, v in enumerate(df.PV_total.to_numpy()-demand):
            col = TEAL if v > 0 else ORANGE
            b.add_patch(Rectangle((x+.025, i-.43), .95, .86, color=col, alpha=.12, lw=0))
            b.text(x+.5, i, f"{v:+.1f}", color=col, va="center", ha="center",
                   weight="bold", fontsize=9)
    for ax in (a, b):
        ax.axhline(6.5, lw=.9, color=GRID)
    fig.text(.245, .94, "(A)  Electricity demand", weight="bold", fontsize=10)
    fig.text(.661, .94, "(B)  Balance by roof coverage", ha="left", weight="bold", fontsize=9.6)
    fig.text(.5, .012, "Annual electricity per m² NFA (kWh)      Positive values indicate a surplus.",
             fontsize=8.7, ha="center")
    return save(fig, "catalogue_roofs")
