#!/usr/bin/env bash
# Full replication pipeline. Expected runtime: 10-20 minutes on a laptop.
set -euo pipefail

echo "==> 1/8 Building analytic sample"     && python3 scripts/01_build_sample.py
echo "==> 2/8 Descriptives and correlations" && python3 scripts/02_descriptives.py
echo "==> 3/8 Variance decomposition"        && python3 scripts/03_variance.py
echo "==> 4/8 Multilevel models"             && python3 scripts/04_multilevel.py
echo "==> 5/8 Mediation"                     && python3 scripts/05_mediation.py
echo "==> 6/8 Country meta-analysis"         && python3 scripts/06_meta.py
echo "==> 7/8 Figures"                       && python3 scripts/00_framework_figure.py && python3 scripts/07_figures.py
echo "==> 8/8 Validating against published results" && python3 scripts/08_validate.py
echo "==> Weighted sensitivity check"       && python3 scripts/09_weighted_check.py
echo "Done. See outputs/tables and outputs/figures."
