"""Plot the participation table generated for the active stock."""
import pandas as pd
from paper_figures import flexibility
from stock_inputs import FLEX_TABLE

if __name__ == "__main__":
    flexibility(pd.read_csv(FLEX_TABLE))
