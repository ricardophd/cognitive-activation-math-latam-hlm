"""Step 8: check a fresh run against the published reference values."""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd

from src import config as C

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOL = {"icc": 0.01, "coef": 0.15, "meta": 0.30, "alpha": 0.02}


def check(label, got, want, tol, failures):
    ok = abs(got - want) <= tol
    print(f"  [{'OK ' if ok else 'FAIL'}] {label:38} got {got:>9.3f}   expected {want:>9.3f}")
    if not ok:
        failures.append(label)


def main():
    exp = json.load(open(ROOT / "expected_results.json"))
    failures = []

    df = pd.read_pickle(C.DATA_INTERIM / "analytic_sample.pkl")
    print("Sample")
    check("n students", len(df), exp["sample"]["n_students"], 0, failures)
    check("n schools", df["SCHID"].nunique(), exp["sample"]["n_schools"], 0, failures)
    check("n countries", df["COUNTRY"].nunique(), exp["sample"]["n_countries"], 0, failures)

    icc = json.load(open(C.OUT_TABLES / "variance_decomposition.json"))
    print("Variance decomposition")
    for k in ("icc_country", "icc_school", "icc_between"):
        check(k, icc[k], exp["variance_decomposition"][k], TOL["icc"], failures)

    models = json.load(open(C.OUT_TABLES / "table3_models.json"))
    print("Fixed effects")
    for model, terms in exp["models"].items():
        for term, want in terms.items():
            check(f"{model} {term}", models[model][term]["b"], want, TOL["coef"], failures)

    meta = json.load(open(C.OUT_TABLES / "meta_analysis.json"))
    print("Meta-analysis")
    check("pooled slope", meta["pooled"], exp["meta_analysis"]["pooled"], TOL["meta"], failures)
    check("I2", meta["I2"], exp["meta_analysis"]["I2"], 8.0, failures)

    med = json.load(open(C.OUT_TABLES / "mediation.json"))
    print("Mediation")
    check("indirect effect", med["indirect"], exp["mediation"]["indirect"], 0.15, failures)
    ci_zero = med["ind_lo"] < 0 < med["ind_hi"]
    print(f"  [{'OK ' if ci_zero else 'FAIL'}] indirect CI includes zero: {ci_zero}")
    if not ci_zero:
        failures.append("indirect CI")

    print()
    if failures:
        print(f"{len(failures)} check(s) failed: {', '.join(failures)}")
        sys.exit(1)
    print("All checks passed. The analysis reproduces the published results.")


if __name__ == "__main__":
    main()
