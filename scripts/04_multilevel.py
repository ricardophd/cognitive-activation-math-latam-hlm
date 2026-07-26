"""Step 4: Models 1-4 (Table 3), pooled across plausible values."""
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
from src.models import FORMULAS, fit_across_pvs, model_terms

def main():
    df = pd.read_pickle(C.DATA_INTERIM / "analytic_sample.pkl")
    results = {}
    for name, formula in FORMULAS.items():
        terms = model_terms(df, formula)
        results[name] = fit_across_pvs(df, formula, terms)
        r = results[name]
        msg = [f"{name}: school var = {r['_school_var']:.0f}, "
               f"residual = {r['_resid_var']:.0f}"]
        for t in ("z_ACCPP", "z_EFMAT", "z_ACCPP:z_EFMAT"):
            if t in r:
                msg.append(f"{t} = {r[t]['b']:.2f} (p = {r[t]['p']:.3g})")
        print(" | ".join(msg))
    json.dump(results, open(C.OUT_TABLES / "table3_models.json", "w"),
              indent=2, default=float)
    print(f"\nSaved -> {C.OUT_TABLES / 'table3_models.json'}")

if __name__ == "__main__":
    main()
