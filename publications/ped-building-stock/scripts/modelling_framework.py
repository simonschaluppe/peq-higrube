"""Creates results/figures/modelling_framework.svg (schematic, no data; run manually from any directory)."""
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "results" / "figures" / "modelling_framework.svg"
from xml.sax.saxutils import escape
W, H = 1600, 860
F = "Arial, Helvetica, sans-serif"
lanes = [  # name, fill, accent
    ("Configuration scale", "#eef4fa", "#2f5f8a"),
    ("Building-stock scale", "#eef6ee", "#2e6b3a"),
    ("Sector and system scale", "#fbf3ea", "#a3561c"),
]
LX, LW = 20, 1560
LANE_Y = [20, 300, 580]; LANE_H = 260
COLX = [200, 545, 890, 1235]; BW = 320; BH = 196
out = []
a = out.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">')
a('<title id="title">Overall modelling framework</title>')
a('<desc id="desc">Three-scale workflow. Configuration scale: building pool of 43,200 configurations, PEXL hourly simulation, Parquet simulation dataset and configuration-level assessment. Building-stock scale: statistical stock, stock mapping, configuration weights and weighted stock indicators. Sector and system scale: transformation scenario, national energy scenario and sector contribution.</desc>')
a('<defs>')
a('</defs>')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
for (name, fill, acc), y in zip(lanes, LANE_Y):
    a(f'<rect x="{LX}" y="{y}" width="{LW}" height="{LANE_H}" rx="14" fill="{fill}"/>')
    a(f'<rect x="{LX}" y="{y}" width="8" height="{LANE_H}" rx="4" fill="{acc}"/>')
    words = name.rsplit(" ", 1) if name.startswith("Sector") else name.split(" ", 1)
    if name.startswith("Sector"): words = ["Sector and", "system scale"]
    a(f'<text x="{LX+90}" y="{y+LANE_H/2-6}" text-anchor="middle" font-family="{F}" font-size="21" font-weight="700" fill="{acc}">{escape(words[0])}</text>')
    a(f'<text x="{LX+90}" y="{y+LANE_H/2+20}" text-anchor="middle" font-family="{F}" font-size="21" font-weight="700" fill="{acc}">{escape(words[1])}</text>')

import re
def sub(t):
    """Symbol mit Index _k als kursives Zeichen mit tiefgestelltem k."""
    t = escape(t)
    return re.sub(r'\b([A-Za-z])_k\b', r'<tspan font-style="italic">\1</tspan><tspan font-style="italic" font-size="12" dy="5">k</tspan><tspan dy="-5"> </tspan>', t)

def box(col, lane, title, lines, result=False):
    x = COLX[col]; y = LANE_Y[lane] + (LANE_H - BH) / 2
    acc = lanes[lane][2]
    sw = 3 if result else 1.5
    a(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="10" fill="#ffffff" stroke="{acc}" stroke-width="{sw}"/>')
    hb = 46
    a(f'<path d="M{x},{y+hb} V{y+10} Q{x},{y} {x+10},{y} H{x+BW-10} Q{x+BW},{y} {x+BW},{y+10} V{y+hb} Z" fill="{acc if result else "#ffffff"}"/>')
    a(f'<line x1="{x}" y1="{y+hb}" x2="{x+BW}" y2="{y+hb}" stroke="{acc}" stroke-width="1"/>')
    a(f'<text x="{x+BW/2}" y="{y+31}" text-anchor="middle" font-family="{F}" font-size="21" font-weight="700" fill="{"#ffffff" if result else acc}">{escape(title)}</text>')
    for i, ln in enumerate(lines):
        bold = ln.startswith("**")
        ln = ln.strip("*")
        a(f'<text x="{x+BW/2}" y="{y+hb+34+i*30}" text-anchor="middle" font-family="{F}" font-size="17.5" font-weight="{700 if bold else 400}" fill="#263238">{sub(ln)}</text>')
    return x, y

def arrow(x1, y1, x2, y2, k, label=None, lx=None, ly=None, anchor="start"):
    c = lanes[k][2] if k < 3 else "#37474f"
    import math
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    bx, by = x2 - 12 * ux, y2 - 12 * uy
    a(f'<line x1="{x1}" y1="{y1}" x2="{bx}" y2="{by}" stroke="{c}" stroke-width="2.4"/>')
    a(f'<path d="M{x2},{y2} L{bx - 6*uy},{by + 6*ux} L{bx + 6*uy},{by - 6*ux} Z" fill="{c}"/>')
    if label:
        a(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-family="{F}" font-size="16" font-style="italic" fill="{c}">{sub(label)}</text>')

# Configuration scale
box(0, 0, "Building pool", ["10 geometries × 9 envelopes", "10 heat supply × 4 PV levels", "2 flex × 2 climates × 3 masses", "**43,200 configurations"])
box(1, 0, "PEXL hourly simulation", ["8,760 h reference year", "Heating, cooling, DHW,", "electricity and roof PV", "Annual and seasonal results"])
box(2, 0, "Simulation dataset", ["Parquet, one row", "per configuration", "Annual indicators", "kWh/(m² NFA·a)"])
box(3, 0, "Configuration results", ["Demand and PV generation", "Annual electricity and", "primary energy balances", "PED criterion shares"], result=True)
# Building-stock scale
box(0, 1, "Statistical stock", ["Floor area by use,", "storeys, construction", "period and region", "Reference year 2024"])
box(1, 1, "Stock mapping", ["Rule-based archetype assignment", "Climate: regional shares", "Conditional priors + IPF", "Targets: envelope, supply, PV"])
box(2, 1, "Configuration weights", ["Floor area (m² NFA)", "per configuration", "Reference stock 2024", "Transition 2040 stock"])
box(3, 1, "Stock results", ["Floor-area-weighted", "demand, generation", "and balances", "Stock shares by criterion"], result=True)
# Sector scale
box(1, 2, "Transformation scenario", ["Global target distributions:", "envelope, supply, PV", "Floor area target via", "demolition and new build"])
box(2, 2, "National energy scenario", ["Transition 2040", "Final energy by carrier", "Renewable generation", "Sectoral reference totals"])
box(3, 2, "Sector contribution", ["Demand reduction", "Energy carrier mix", "Local PV generation", "Net electricity exchange"], result=True)

cy = [LANE_Y[i] + LANE_H / 2 for i in range(3)]
top = [LANE_Y[i] + (LANE_H - BH) / 2 for i in range(3)]
bot = [t + BH for t in top]
for lane in (0, 1):
    for c in range(3):
        arrow(COLX[c] + BW + 2, cy[lane], COLX[c + 1] - 3, cy[lane], lane)
arrow(COLX[2] + BW + 2, cy[2], COLX[3] - 3, cy[2], 2)
# vertical links
xm = COLX[3] + BW / 2
arrow(xm, bot[0] + 2, xm, top[1] - 3, 3, "specific indicators", xm + 12, (bot[0] + top[1]) / 2 + 6)
arrow(xm, bot[1] + 2, xm, top[2] - 3, 3, "stock totals", xm + 12, (bot[1] + top[2]) / 2 + 6)
x2 = COLX[1] + BW / 2
arrow(x2, top[2] - 2, x2, bot[1] + 3, 2, "scenario targets", x2 + 12, (bot[1] + top[2]) / 2 + 6)
x1 = COLX[0] + BW / 2
arrow(x1, bot[0] + 2, x1, top[1] - 3, 3, "archetype classes", x1 + 12, (bot[0] + top[1]) / 2 + 6)
a(f'<text x="{W/2}" y="{H-12}" text-anchor="middle" font-family="{F}" font-size="16" fill="#546e7a">Stock scenarios reweight the simulated configurations; no additional building simulations are required.</text>')
a('</svg>')
OUT.parent.mkdir(parents=True, exist_ok=True)
open(OUT, 'w', encoding='utf-8', newline='\r\n').write('\n'.join(out) + '\n')
