"""Step 2: Table 1 (descriptives by country) and Table 2 (weighted correlations)."""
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
from src.data import weighted_mean, weighted_sd, weighted_corr
from src.models import cronbach_alpha

SELF_EFF_ITEMS = [f"E6IT24_0{i}" for i in range(1, 8)]
REVERSED = ["E6IT24_05", "E6IT24_06", "E6IT24_07"]

def main():
    df = pd.read_pickle(C.DATA_INTERIM / "analytic_sample.pkl")
    w = C.W_STUDENT

    rows = []
    for country, g in df.groupby("COUNTRY"):
        rows.append(dict(Country=country, N=len(g), Schools=g["SCHID"].nunique(),
                         MAT=weighted_mean(g["MAT"], g[w]),
                         MAT_sd=weighted_sd(g["MAT"], g[w]),
                         ACCPP=weighted_mean(g[C.V_COGACT], g[w]),
                         EFMAT=weighted_mean(g[C.V_SELFEFF], g[w]),
                         ISECF=weighted_mean(g[C.V_SES], g[w])))
    t1 = pd.DataFrame(rows).sort_values("MAT", ascending=False)
    t1 = pd.concat([t1, pd.DataFrame([dict(
        Country="Pooled", N=len(df), Schools=df["SCHID"].nunique(),
        MAT=weighted_mean(df["MAT"], df[w]), MAT_sd=weighted_sd(df["MAT"], df[w]),
        ACCPP=weighted_mean(df[C.V_COGACT], df[w]),
        EFMAT=weighted_mean(df[C.V_SELFEFF], df[w]),
        ISECF=weighted_mean(df[C.V_SES], df[w]))])], ignore_index=True)
    t1.to_csv(C.OUT_TABLES / "table1_descriptives.csv", index=False)
    print(t1.round(2).to_string(index=False))

    cols = ["MAT", C.V_SELFEFF, C.V_COGACT, C.V_SUPPORT_S, C.V_ORGAN_S,
            C.V_DISRUPT_S, C.V_DISRUPT_T, C.V_SES]
    corr = weighted_corr(df, cols, w)
    corr.to_csv(C.OUT_TABLES / "table2_correlations.csv")
    print("\nWeighted correlations:\n", corr.round(2).to_string())

    # Reliability of the self-efficacy items (raw student file)
    try:
        from src.data import _read_rds
        raw = _read_rds(C.DATA_RAW / C.F_STUDENT)
        items = raw[SELF_EFF_ITEMS].copy()
        for col in REVERSED:
            items[col] = 5 - items[col]
        alpha = cronbach_alpha(items)
        json.dump({"alpha_selfefficacy": alpha, "k": len(SELF_EFF_ITEMS)},
                  open(C.OUT_TABLES / "reliability.json", "w"), indent=2)
        print(f"\nCronbach's alpha (self-efficacy items): {alpha:.3f}")
    except Exception as exc:   # non-fatal
        print(f"[warn] reliability not computed: {exc}")

if __name__ == "__main__":
    main()
