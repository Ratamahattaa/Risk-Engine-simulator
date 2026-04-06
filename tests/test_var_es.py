# tests/test_var_es.py
import numpy as np
import pandas as pd
from app.services.var_es import historical_var_es, parametric_var_es, monte_carlo_var_es


def test_historical_var_es_basic():
    pnl = pd.Series([1, -2, 3, -4, 5])
    var, es = historical_var_es(pnl, alpha=0.8)
    assert var >= 0
    assert es >= var


def test_parametric_var_es_basic():
    pnl = pd.Series(np.random.normal(0, 1, size=1000))
    var, es = parametric_var_es(pnl, alpha=0.95)
    assert es >= var


def test_monte_carlo_var_es_basic():
    pnl_scenarios = np.random.normal(0, 1, size=10000)
    var, es = monte_carlo_var_es(pnl_scenarios, alpha=0.95)
    assert es >= var
