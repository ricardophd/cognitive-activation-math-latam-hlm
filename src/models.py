"""Multilevel estimation, plausible-value pooling, mediation, and meta-analysis."""
from __future__ import annotations
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import norm

from . import config as C

# --------------------------------------------------------------- model formulas
CTRL_STUDENT = "z_ISECF + C(SEX) + z_EDAD + C(REPC) + C(PREE)"
CTRL_SCHOOL = "z_SES_sch + z_clsize + z_t_exp + t_degree + z_DISPR"

F_M1 = f"PV ~ {CTRL_STUDENT} + {CTRL_SCHOOL} + C(COUNTRY)"
F_M2 = F_M1 + " + z_ACCPP"
F_M3 = F_M2 + " + z_EFMAT + z_DISMA + z_AAEMA + z_ORGMA"
F_M4 = F_M3 + " + z_ACCPP:z_EFMAT"
FORMULAS = {"M1": F_M1, "M2": F_M2, "M3": F_M3, "M4": F_M4}

# a-path of the 2-1-1 mediation model
F_APATH = f"z_EFMAT ~ {CTRL_STUDENT} + {CTRL_SCHOOL} + z_ACCPP + C(COUNTRY)"

# within-country model used for the cross-country meta-analysis
F_COUNTRY = f"PV ~ {CTRL_STUDENT} + z_SES_sch + z_clsize + z_ACCPP"


def fit_mixed(df: pd.DataFrame, formula: str, groups=None):
    """Random-intercept model. Falls back to L-BFGS if the default fails."""
    g = df["SCHID"] if groups is None else groups
    try:
        return smf.mixedlm(formula, df, groups=g).fit()
    except Exception:
        return smf.mixedlm(formula, df, groups=g).fit(method="lbfgs")


def pool_rubin(estimates: np.ndarray, ses: np.ndarray, m: int = C.M_PV) -> dict:
    """Combine estimates across plausible values (Rubin, 1987).

    T = Ubar + (1 + 1/m) * B, where Ubar is the mean within-imputation variance
    and B the between-imputation variance.
    """
    q = np.asarray(estimates, float)
    u = np.asarray(ses, float) ** 2
    qbar = q.mean()
    ubar = u.mean()
    b = q.var(ddof=1)
    t = ubar + (1 + 1 / m) * b
    se = float(np.sqrt(t))
    z = qbar / se
    return dict(b=float(qbar), se=se, z=float(z),
                p=float(2 * (1 - norm.cdf(abs(z)))),
                lo=float(qbar - 1.96 * se), hi=float(qbar + 1.96 * se))


def fit_across_pvs(df: pd.DataFrame, formula: str, terms: list[str],
                   groups=None) -> dict:
    """Estimate a model once per plausible value and pool by Rubin's rules."""
    est = {t: [] for t in terms}
    ses = {t: [] for t in terms}
    school_var, resid_var, ref = [], [], []
    for pv in C.PVS:
        res = fit_mixed(df, formula.replace("PV", pv), groups=groups)
        for t in terms:
            est[t].append(res.params.get(t, np.nan))
            ses[t].append(res.bse.get(t, np.nan))
        # fixed-part prediction at covariate means, focal predictors at zero
        xbar = pd.Series(res.model.exog.mean(axis=0), index=res.model.exog_names)
        xbar[[t for t in ("z_ACCPP", "z_EFMAT", "z_ACCPP:z_EFMAT") if t in xbar]] = 0.0
        ref.append(float(xbar @ res.fe_params[xbar.index]))
        school_var.append(float(res.cov_re.iloc[0, 0]))
        resid_var.append(float(res.scale))
    out = {t: pool_rubin(est[t], ses[t]) for t in terms}
    out["_school_var"] = float(np.mean(school_var))
    out["_resid_var"] = float(np.mean(resid_var))
    out["_nobs"] = int(len(df))
    out["_ref_intercept"] = float(np.mean(ref))
    return out


def model_terms(df: pd.DataFrame, formula: str) -> list[str]:
    """Fixed-effect terms of interest (country dummies and intercept excluded)."""
    res = fit_mixed(df, formula.replace("PV", C.PVS[0]))
    return [t for t in res.params.index
            if t != "Group Var" and not t.startswith("C(COUNTRY)")
            and t != "Intercept"]


# ------------------------------------------------------------ variance decomposition
def variance_decomposition(df: pd.DataFrame) -> dict:
    """Unconditional three-level decomposition, averaged over plausible values.

    Country variance comes from a null model grouped by country; school and
    student variance from a model with country fixed effects grouped by school.
    """
    parts = []
    for pv in C.PVS:
        m_country = fit_mixed(df, f"{pv} ~ 1", groups=df["CNT"])
        m_school = fit_mixed(df, f"{pv} ~ C(COUNTRY)")
        parts.append((float(m_country.cov_re.iloc[0, 0]),
                      float(m_school.cov_re.iloc[0, 0]),
                      float(m_school.scale)))
    v_country, v_school, v_student = np.mean(parts, axis=0)
    total = v_country + v_school + v_student
    return dict(v_country=v_country, v_school=v_school, v_student=v_student,
                icc_country=v_country / total, icc_school=v_school / total,
                icc_between=(v_country + v_school) / total)


# ---------------------------------------------------------------------- mediation
def mediation_211(df: pd.DataFrame, m2: dict, m3: dict, seed: int = C.SEED,
                  n_draws: int = C.N_MC_DRAWS) -> dict:
    """2-1-1 multilevel mediation with a Monte Carlo interval (Preacher et al., 2010)."""
    a_res = fit_mixed(df, F_APATH)
    a = float(a_res.params["z_ACCPP"])
    a_se = float(a_res.bse["z_ACCPP"])
    b = m3["z_EFMAT"]["b"]
    b_se = m3["z_EFMAT"]["se"]
    c_total = m2["z_ACCPP"]["b"]
    c_prime = m3["z_ACCPP"]["b"]

    rng = np.random.default_rng(seed)
    draws = rng.normal(a, a_se, n_draws) * rng.normal(b, b_se, n_draws)
    return dict(a=a, a_se=a_se, b=b, b_se=b_se,
                c_total=c_total, c_prime=c_prime,
                indirect=a * b,
                ind_lo=float(np.percentile(draws, 2.5)),
                ind_hi=float(np.percentile(draws, 97.5)),
                prop_mediated=(a * b) / c_total if c_total else np.nan)


# ------------------------------------------------------------------ meta-analysis
def country_slopes(df: pd.DataFrame) -> pd.DataFrame:
    """Adjusted cognitive-activation slope estimated separately in each country."""
    rows = []
    for country, sub in df.groupby("COUNTRY"):
        pooled = fit_across_pvs(sub, F_COUNTRY, ["z_ACCPP"], groups=sub["SCHID"])
        rows.append(dict(country=country, b=pooled["z_ACCPP"]["b"],
                         se=pooled["z_ACCPP"]["se"], n=len(sub),
                         schools=sub["SCHID"].nunique()))
    return pd.DataFrame(rows).sort_values("b").reset_index(drop=True)


def random_effects_meta(b: np.ndarray, se: np.ndarray) -> dict:
    """DerSimonian and Laird (1986) random-effects pooling."""
    b = np.asarray(b, float)
    se = np.asarray(se, float)
    w = 1 / se ** 2
    fixed = np.sum(w * b) / np.sum(w)
    q = float(np.sum(w * (b - fixed) ** 2))
    k = len(b)
    c = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2 = max(0.0, (q - (k - 1)) / c)
    wr = 1 / (se ** 2 + tau2)
    pooled = float(np.sum(wr * b) / np.sum(wr))
    pooled_se = float(np.sqrt(1 / np.sum(wr)))
    i2 = float(max(0.0, (q - (k - 1)) / q) * 100) if q > 0 else 0.0
    return dict(pooled=pooled, pooled_se=pooled_se,
                pooled_lo=pooled - 1.96 * pooled_se,
                pooled_hi=pooled + 1.96 * pooled_se,
                tau2=float(tau2), Q=q, I2=i2, k=int(k))


def cronbach_alpha(items: pd.DataFrame) -> float:
    items = items.dropna()
    k = items.shape[1]
    return float(k / (k - 1) * (1 - items.var(axis=0, ddof=1).sum()
                                / items.sum(axis=1).var(ddof=1)))
