"""Rebuild the four-pathway charts from the saved comparison."""
from benchmarks import national
from paper_figures import stock_figures, table

if __name__ == "__main__":
    stock_figures(table("stock_sensitivities_2040"), national())
