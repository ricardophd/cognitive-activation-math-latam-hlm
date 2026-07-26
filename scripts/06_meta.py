"""Step 6: within-country slopes and random-effects meta-analysis."""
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
from src.models import country_slopes, random_effects_meta

def main():
    df = pd.read_pickle(C.DATA_INTERIM / "analytic_sample.pkl")
    slopes = country_slopes(df)
    slopes.to_csv(C.OUT_TABLES / "country_slopes.csv", index=False)
    meta = random_effects_meta(slopes["b"].to_numpy(), slopes["se"].to_numpy())
    json.dump(meta, open(C.OUT_TABLES / "meta_analysis.json", "w"), indent=2, default=float)
    print(slopes.round(2).to_string(index=False))
    print(f"\nPooled = {meta['pooled']:.2f} "
          f"[{meta['pooled_lo']:.2f}, {meta['pooled_hi']:.2f}] | "
          f"I2 = {meta['I2']:.0f}% | tau2 = {meta['tau2']:.2f} | k = {meta['k']}")

if __name__ == "__main__":
    main()
