"""Step 3: unconditional three-level variance decomposition and ICCs."""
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
from src.models import variance_decomposition

def main():
    df = pd.read_pickle(C.DATA_INTERIM / "analytic_sample.pkl")
    icc = variance_decomposition(df)
    json.dump(icc, open(C.OUT_TABLES / "variance_decomposition.json", "w"), indent=2)
    print(f"Country variance : {icc['v_country']:.1f}  (ICC = {icc['icc_country']:.3f})")
    print(f"School variance  : {icc['v_school']:.1f}  (ICC = {icc['icc_school']:.3f})")
    print(f"Student variance : {icc['v_student']:.1f}")
    print(f"Between-cluster  : {icc['icc_between']:.3f}")

if __name__ == "__main__":
    main()
