"""Step 9: weighted sensitivity check of the focal coefficients.

Weighted least squares with the normalised student weight, the same predictors
and country fixed effects as Models 2-4, school-clustered standard errors, pooled
over the five plausible values. No school random intercept: this is not a
weighted multilevel model.
"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
import statsmodels.formula.api as smf

# not imported as C: that name would shadow C(...) inside the model formulas
from src import config as cfg
from src.models import FORMULAS, pool_rubin

FOCAL = {"M2": ["z_ACCPP"], "M3": ["z_ACCPP", "z_EFMAT"], "M4": ["z_ACCPP:z_EFMAT"]}


def main():
    df = pd.read_pickle(cfg.DATA_INTERIM / "analytic_sample.pkl")
    schools = pd.factorize(df["SCHID"])[0]
    out = {}
    for model, terms in FOCAL.items():
        fits = [smf.wls(FORMULAS[model].replace("PV", pv), df, weights=df[cfg.W_STUDENT])
                .fit(cov_type="cluster", cov_kwds={"groups": schools}) for pv in cfg.PVS]
        out[model] = {t: pool_rubin([f.params[t] for f in fits], [f.bse[t] for f in fits])
                      for t in terms}
        for t, r in out[model].items():
            print(f"{model} {t:18} B = {r['b']:6.2f}  SE = {r['se']:.2f}  p = {r['p']:.3g}")
    json.dump(out, open(cfg.OUT_TABLES / "weighted_check.json", "w"), indent=2)


if __name__ == "__main__":
    main()
