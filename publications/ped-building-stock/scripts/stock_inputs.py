"""Shared stock pair and simulation file for the paper scripts."""
from pathlib import Path
import json

PAPER = Path(__file__).resolve().parents[1]
MODEL = PAPER.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
BASE = "Bestand_2024_v5red"
TARGET = "Transition_2040_v5_HighDH"
PAIR = f"{BASE}__{TARGET}"
SIMULATION = MODEL / json.loads((MODEL / "config/projekt.json").read_text(encoding="utf-8-sig"))["dateien"]["parquet"]
FLEX_TABLE = PAPER / "results/tables/heavy_newbuild_hp_flex.csv"
