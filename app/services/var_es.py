# app/services/var_es.py
import numpy as np
import pandas as pd
from scipy.stats import norm


def historical_var_es(pnl: pd.Series, alpha: float = 0.95):
    """
    Historical VaR and ES based on loss distribution.
    """
    losses = -pnl  # loss = -P&L
    var = np.quantile(losses, alpha)
    es = losses[losses >= var].mean()
    return float(var), float(es)


def parametric_var_es(pnl: pd.Series, alpha: float = 0.95):
    """
    Parametric VaR and ES assuming normal distribution of losses.
    """
    losses = -pnl
    mu = losses.mean()
    sigma = losses.std(ddof=1)
    z = norm.ppf(alpha)
    var = mu + z * sigma
    es = mu + sigma * (norm.pdf(z) / (1 - alpha))
    return float(var), float(es)


def monte_carlo_var_es(pnl_scenarios: np.ndarray, alpha: float = 0.95):
    """
    VaR and ES based on Monte Carlo scenarios.
    """
    losses = -pnl_scenarios
    var = np.quantile(losses, alpha)
    es = losses[losses >= var].mean()
    return float(var), float(es)
