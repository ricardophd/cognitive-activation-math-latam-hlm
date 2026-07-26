"""Build the analytic sample: load ERCE files, link teachers, derive variables."""
from __future__ import annotations
import pandas as pd
import numpy as np
import pyreadr

from . import config as C


def _read_rds(path):
    """pyreadr returns a dict-like; the single data frame is under key None."""
    return pyreadr.read_r(str(path))[None]


def _ids(df: pd.DataFrame) -> pd.Series:
    """School identifiers repeat across countries, so build a composite key."""
    cnt = df["IDCNTRY"].astype("Int64").astype(str)
    sch = df["IDSCHOOL"].astype("Int64").astype(str)
    return cnt, cnt + "_" + sch


def load_students() -> pd.DataFrame:
    df = _read_rds(C.DATA_RAW / C.F_STUDENT)
    cnt, schid = _ids(df)
    df = df.assign(CNT=cnt, SCHID=schid)
    keep = (["IDSTUD", "SCHID", "CNT", "COUNTRY", "STRATA", C.W_STUDENT, "WT"]
            + C.PVS
            + [C.V_SELFEFF, C.V_SES, C.V_DISRUPT_S, C.V_SUPPORT_S, C.V_ORGAN_S,
               C.V_SEX, C.V_AGE, C.V_REPEAT, C.V_PRESCHOOL])
    return df[keep].copy()


def load_teachers() -> pd.DataFrame:
    """Aggregate mathematics teachers to the school level.

    ERCE links teachers to schools rather than to individual students, and one
    sixth-grade class is typically assessed per school, so the school mean of the
    assessed mathematics teachers is the classroom-level measure.
    """
    df = _read_rds(C.DATA_RAW / C.F_TEACHER)
    _, schid = _ids(df)
    df = df.assign(SCHID=schid)
    math = df[df[C.V_TEACHES_MATH] == 1].copy()
    math["t_degree"] = (math[C.V_T_DEGREE] == 1).astype(float)
    math["t_exp"] = pd.to_numeric(math[C.V_T_YEARS], errors="coerce")
    return (math.groupby("SCHID")
                .agg(**{C.V_COGACT: (C.V_COGACT, "mean"),
                        C.V_DISRUPT_T: (C.V_DISRUPT_T, "mean"),
                        "t_exp": ("t_exp", "mean"),
                        "t_degree": ("t_degree", "mean"),
                        "n_math_teachers": (C.V_COGACT, "size")})
                .reset_index())


def build_analytic_sample() -> pd.DataFrame:
    """Merge students and teachers, derive school-level features, apply filters."""
    stu = load_students()
    tea = load_teachers()
    df = stu.merge(tea, on="SCHID", how="left")

    # School-level derived variables
    df["clsize"] = df.groupby("SCHID")["IDSTUD"].transform("size")
    df["SES_sch"] = df.groupby("SCHID")[C.V_SES].transform("mean")

    # Filters
    df = df[~df["COUNTRY"].isin(C.EXCLUDE_COUNTRIES)]
    df = df.dropna(subset=C.REQUIRED).reset_index(drop=True)

    # Auxiliary controls: median imputation
    for col in C.MEDIAN_IMPUTE:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())

    # Standardise continuous predictors (z_ prefix)
    for col in C.STANDARDISE:
        df["z_" + col] = (df[col] - df[col].mean()) / df[col].std()

    df["SCHID"] = df["SCHID"].astype(str)
    df["MAT"] = df[C.PVS].mean(axis=1)   # for descriptives/correlations only
    return df


# ------------------------------------------------------------------ helpers
def weighted_mean(x: pd.Series, w: pd.Series) -> float:
    m = ~(x.isna() | w.isna())
    return float(np.average(x[m], weights=w[m])) if m.any() else np.nan


def weighted_sd(x: pd.Series, w: pd.Series) -> float:
    m = ~(x.isna() | w.isna())
    if m.sum() < 2:
        return np.nan
    mu = np.average(x[m], weights=w[m])
    return float(np.sqrt(np.average((x[m] - mu) ** 2, weights=w[m])))


def weighted_corr(df: pd.DataFrame, cols: list[str], weight: str) -> pd.DataFrame:
    sub = df[cols + [weight]].dropna()
    w = sub[weight].to_numpy()
    X = sub[cols].to_numpy()
    mu = np.average(X, axis=0, weights=w)
    Xc = X - mu
    cov = (Xc * w[:, None]).T @ Xc / w.sum()
    sd = np.sqrt(np.diag(cov))
    return pd.DataFrame(cov / np.outer(sd, sd), index=cols, columns=cols)
