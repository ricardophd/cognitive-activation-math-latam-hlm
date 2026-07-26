"""Central configuration: paths, variable names, and analysis constants."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGURES = ROOT / "outputs" / "figures"

for _d in (DATA_INTERIM, OUT_TABLES, OUT_FIGURES):
    _d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- ERCE files
# Expected inside data/raw/ (see data/raw/README.md for download instructions)
F_STUDENT = "ERCE_2019_QA6.rds"   # sixth-grade student questionnaire + achievement
F_TEACHER = "ERCE_2019_QP6.rds"   # sixth-grade teacher questionnaire

# ---------------------------------------------------------------- variables
PVS = ["MAT_1", "MAT_2", "MAT_3", "MAT_4", "MAT_5"]  # mathematics plausible values
M_PV = len(PVS)

# Focal predictors
V_COGACT = "ACCPP"    # teacher-reported cognitive activation (activacion cognitiva)
V_SELFEFF = "EFMAT"   # student mathematics self-efficacy (autoeficacia en matematicas)

# Student covariates
V_SES = "ISECF"       # family socioeconomic index
V_SEX = "SEX"         # 1 = girl, 0 = boy
V_AGE = "EDAD"
V_REPEAT = "REPC"     # 0 = never repeated, 1 = repeated one or more times
V_PRESCHOOL = "PREE"

# Student-reported mathematics classroom scales
V_DISRUPT_S = "DISMA"   # disruption in the mathematics classroom
V_SUPPORT_S = "AAEMA"   # support for student learning
V_ORGAN_S = "ORGMA"     # class organisation

# Teacher-reported classroom scale
V_DISRUPT_T = "DISPR"

# Teacher questionnaire items used for linkage / controls
V_TEACHES_MATH = "PPIT07_01"   # teaches mathematics in the assessed classroom (1 = yes)
V_T_YEARS = "PPIT04"           # years of teaching experience
V_T_DEGREE = "PPIT14"          # holds a teaching qualification (1 = yes)

# Survey design
W_STUDENT = "WS"      # normalised student weight (scaled to 1,000 per country)

# ---------------------------------------------------------------- analysis
# Uruguay reports no mathematics-teacher flag in QP6, so no teacher linkage is
# possible; it is excluded from the analytic sample (see manuscript, Method).
EXCLUDE_COUNTRIES = ["URY"]

# Variables that must be non-missing for a case to enter the analytic sample
REQUIRED = PVS + [V_SELFEFF, V_SES, V_SEX, V_AGE, V_REPEAT, V_COGACT, V_DISRUPT_T]

# Variables median-imputed when missing (auxiliary controls only)
MEDIAN_IMPUTE = [V_PRESCHOOL, "SES_sch", "clsize", "t_exp", "t_degree",
                 V_DISRUPT_S, V_SUPPORT_S, V_ORGAN_S]

# Variables standardised to M = 0, SD = 1 before modelling
STANDARDISE = [V_SELFEFF, V_SES, V_AGE, V_COGACT, V_DISRUPT_T, "SES_sch",
               "clsize", "t_exp", V_DISRUPT_S, V_SUPPORT_S, V_ORGAN_S]

SEED = 20260725
N_MC_DRAWS = 200_000   # Monte Carlo draws for the mediation confidence interval
