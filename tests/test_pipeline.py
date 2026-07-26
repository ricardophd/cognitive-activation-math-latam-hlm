"""Fast unit tests that do not require the ERCE microdata."""
import pathlib, sys
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.data import weighted_mean, weighted_sd, weighted_corr
from src.models import pool_rubin, random_effects_meta, cronbach_alpha


def test_weighted_mean_matches_unweighted_when_weights_equal():
    x = pd.Series([1.0, 2, 3, 4]); w = pd.Series([1.0, 1, 1, 1])
    assert weighted_mean(x, w) == pytest.approx(2.5)


def test_weighted_mean_respects_weights():
    x = pd.Series([0.0, 10.0]); w = pd.Series([3.0, 1.0])
    assert weighted_mean(x, w) == pytest.approx(2.5)


def test_weighted_sd_population_form():
    x = pd.Series([2.0, 4.0]); w = pd.Series([1.0, 1.0])
    assert weighted_sd(x, w) == pytest.approx(1.0)


def test_rubin_pooling_inflates_se_with_between_variance():
    same = pool_rubin([1.0, 1.0, 1.0, 1.0, 1.0], [0.5] * 5)
    spread = pool_rubin([0.5, 0.8, 1.0, 1.2, 1.5], [0.5] * 5)
    assert same["b"] == pytest.approx(1.0)
    assert spread["se"] > same["se"]          # between-imputation variance adds
    assert same["se"] == pytest.approx(0.5)   # no spread -> se equals within-se


def test_rubin_pooling_point_estimate_is_the_mean():
    out = pool_rubin([1.0, 2.0, 3.0], [0.1, 0.1, 0.1], m=3)
    assert out["b"] == pytest.approx(2.0)


def test_meta_no_heterogeneity_gives_zero_tau2():
    out = random_effects_meta(np.array([1.0, 1.0, 1.0]), np.array([0.2, 0.2, 0.2]))
    assert out["tau2"] == pytest.approx(0.0)
    assert out["pooled"] == pytest.approx(1.0)
    assert out["I2"] == pytest.approx(0.0)


def test_meta_detects_heterogeneity():
    out = random_effects_meta(np.array([-8.0, 0.0, 7.0]), np.array([0.5, 0.5, 0.5]))
    assert out["tau2"] > 0
    assert out["I2"] > 50


def test_cronbach_alpha_bounds():
    rng = np.random.default_rng(0)
    latent = rng.normal(size=500)
    items = pd.DataFrame({f"i{k}": latent + rng.normal(scale=0.5, size=500) for k in range(5)})
    alpha = cronbach_alpha(items)
    assert 0.8 < alpha < 1.0


def test_weighted_corr_is_symmetric_with_unit_diagonal():
    rng = np.random.default_rng(1)
    df = pd.DataFrame({"a": rng.normal(size=200), "b": rng.normal(size=200),
                       "w": rng.uniform(0.5, 2, size=200)})
    c = weighted_corr(df, ["a", "b"], "w")
    assert c.loc["a", "a"] == pytest.approx(1.0)
    assert c.loc["a", "b"] == pytest.approx(c.loc["b", "a"])
