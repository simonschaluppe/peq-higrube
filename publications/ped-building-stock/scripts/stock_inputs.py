"""Shared stock pair and simulation file for the paper scripts."""
from pathlib import Path


PAPER = Path(__file__).resolve().parents[1]
MODEL = PAPER.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
BASE = "Bestand_2024_v7red"
TARGET = "Transition_2040_v7_HighDH"
PAIR = f"{BASE}__{TARGET}"
SIMULATION = MODEL / "data/simulation/scenarios_v7.parquet"
EFFICIENCY = "Paper_2040_Effizienz_v7"
PATHWAYS = {
    TARGET: "Main",
    EFFICIENCY: "Efficiency",
    "Paper_2040_Fernwaerme_v7": "District heating",
    "Paper_2040_Elektrifizierung_v7": "Electrification",
}
FLEX_TABLE = PAPER / "results/tables/heavy_newbuild_hp_flex.csv"
