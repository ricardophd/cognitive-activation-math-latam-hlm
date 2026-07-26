"""Step 5: 2-1-1 multilevel mediation with a Monte Carlo interval."""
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
from src.models import mediation_211

def main():
    df = pd.read_pickle(C.DATA_INTERIM / "analytic_sample.pkl")
    models = json.load(open(C.OUT_TABLES / "table3_models.json"))
    med = mediation_211(df, models["M2"], models["M3"])
    json.dump(med, open(C.OUT_TABLES / "mediation.json", "w"), indent=2, default=float)
    print(f"a path      : {med['a']:.4f} (SE = {med['a_se']:.4f})")
    print(f"b path      : {med['b']:.2f}")
    print(f"total (c)   : {med['c_total']:.2f}   direct (c') : {med['c_prime']:.2f}")
    print(f"indirect ab : {med['indirect']:.3f} "
          f"95% MC CI [{med['ind_lo']:.3f}, {med['ind_hi']:.3f}]")

if __name__ == "__main__":
    main()
