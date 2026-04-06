# app/services/simulation.py
import numpy as np
import pandas as pd
from typing import Tuple
from app.models.portfolio import Portfolio
from app.models.instruments import Position
from app.core.config import settings


def load_market_data(path: str = None) -> pd.DataFrame:
    """
    Loads market data from CSV file.
    """
    if path is None:
        path = settings.data_path
    df = pd.read_csv(path, parse_dates=["date"])
    df.set_index("date", inplace=True)
    return df


def compute_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Computes log returns from prices.
    r_t = ln(P_t / P_{t-1})
    """
    return np.log(prices / prices.shift(1)).dropna()


def portfolio_pnl_from_returns(
    portfolio: Portfolio, returns: pd.DataFrame
) -> pd.Series:
    """
    Calculates portfolio P&L for each day based on instrument returns.
    """
    pnl = pd.Series(0.0, index=returns.index)
    for pos in portfolio.positions:
        inst_id = pos.instrument.id
        if inst_id not in returns.columns:
            continue
        inst_ret = returns[inst_id]
        position_value = pos.market_value
        pnl += position_value * inst_ret
    return pnl


def build_example_portfolio() -> Portfolio:
    """
    Creates example portfolio for demo/API purposes.
    """
    from app.models.instruments import Instrument

    aapl = Instrument(id="AAPL", name="Apple Inc.", instrument_type="stock")
    msft = Instrument(id="MSFT", name="Microsoft Corp.", instrument_type="stock")
    bond = Instrument(id="BOND_US10Y", name="US 10Y Bond", instrument_type="bond")

    positions = [
        Position(instrument=aapl, quantity=100, current_price=300),
        Position(instrument=msft, quantity=150, current_price=150),
        Position(instrument=bond, quantity=200, current_price=100),
    ]

    return Portfolio(id="demo-portfolio", name="Demo Portfolio", positions=positions)


def estimate_mean_cov(returns: pd.DataFrame) -> Tuple[pd.Series, pd.DataFrame]:
    """
    Estimates mean vector and covariance matrix of returns.
    """
    mu = returns.mean()
    cov = returns.cov()
    return mu, cov


def simulate_monte_carlo_pnl(
    portfolio: Portfolio,
    returns: pd.DataFrame,
    n_scenarios: int = None,
) -> np.ndarray:
    """
    Monte Carlo: generates portfolio P&L scenarios based on
    multivariate normal distribution of returns.
    """
    if n_scenarios is None:
        n_scenarios = settings.monte_carlo_scenarios

    mu, cov = estimate_mean_cov(returns)
    instruments = [pos.instrument.id for pos in portfolio.positions]
    mu_vec = mu[instruments].values
    cov_mat = cov.loc[instruments, instruments].values

    # Generate return scenarios
    simulated_returns = np.random.multivariate_normal(
        mean=mu_vec, cov=cov_mat, size=n_scenarios
    )

    # Calculate portfolio P&L for each scenario
    pnl_scenarios = np.zeros(n_scenarios)
    for i, pos in enumerate(portfolio.positions):
        position_value = pos.market_value
        pnl_scenarios += position_value * simulated_returns[:, i]

    return pnl_scenarios
