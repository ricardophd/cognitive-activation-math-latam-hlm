"""Step 1: build the analytic sample and cache it to data/interim/."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import warnings
from statsmodels.tools.sm_exceptions import ConvergenceWarning
# Small within-country samples occasionally trip the optimizer; fit_mixed()
# retries with L-BFGS, so these warnings are expected and not errors.
warnings.filterwarnings("ignore", category=ConvergenceWarning)
warnings.filterwarnings("ignore", message=".*optimization failed.*")
warnings.filterwarnings("ignore", message=".*Maximum Likelihood.*")

from src import config as C
from src.data import build_analytic_sample

def main():
    df = build_analytic_sample()
    out = C.DATA_INTERIM / "analytic_sample.pkl"
    df.to_pickle(out)
    print(f"Analytic sample: {len(df):,} students | "
          f"{df['SCHID'].nunique():,} schools | {df['COUNTRY'].nunique()} countries")
    print(f"Saved -> {out}")

if __name__ == "__main__":
    main()
