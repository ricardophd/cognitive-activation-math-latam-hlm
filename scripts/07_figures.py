"""Step 7: render manuscript Figures 2-6 as 600 dpi TIFF (Figure 1: 00_framework_figure.py)."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import warnings
from statsmodels.tools.sm_exceptions import ConvergenceWarning
# Small within-country samples occasionally trip the optimizer; fit_mixed()
# retries with L-BFGS, so these warnings are expected and not errors.
warnings.filterwarnings("ignore", category=ConvergenceWarning)
warnings.filterwarnings("ignore", message=".*optimization failed.*")
warnings.filterwarnings("ignore", message=".*Maximum Likelihood.*")
import pandas as pd

from src import config as C
from src import viz

def main():
    models = json.load(open(C.OUT_TABLES / "table3_models.json"))
    icc = json.load(open(C.OUT_TABLES / "variance_decomposition.json"))
    meta = json.load(open(C.OUT_TABLES / "meta_analysis.json"))
    slopes = pd.read_csv(C.OUT_TABLES / "country_slopes.csv")
    table1 = pd.read_csv(C.OUT_TABLES / "table1_descriptives.csv")

    viz.forest_country_slopes(slopes, meta, C.OUT_FIGURES / "fig5_forest.tiff")
    viz.coefficient_plot(models["M3"], C.OUT_FIGURES / "fig4_coefficients.tiff")
    viz.interaction_plot(models["M4"], C.OUT_FIGURES / "fig6_interaction.tiff")
    viz.ecological_scatter(table1, C.OUT_FIGURES / "fig2_ecological.tiff")
    viz.variance_bar(icc, C.OUT_FIGURES / "fig3_variance.tiff")
    print(f"Figures written to {C.OUT_FIGURES}")

if __name__ == "__main__":
    main()
