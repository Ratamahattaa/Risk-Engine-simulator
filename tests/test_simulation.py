# tests/test_simulation.py
from app.services.simulation import (
    load_market_data,
    compute_log_returns,
    build_example_portfolio,
    portfolio_pnl_from_returns,
    simulate_monte_carlo_pnl,
)


def test_load_market_data():
    df = load_market_data()
    assert not df.empty
    assert "AAPL" in df.columns


def test_compute_log_returns():
    df = load_market_data()
    rets = compute_log_returns(df)
    assert len(rets) == len(df) - 1


def test_portfolio_pnl_and_mc():
    df = load_market_data()
    rets = compute_log_returns(df)
    portfolio = build_example_portfolio()
    pnl = portfolio_pnl_from_returns(portfolio, rets)
    assert len(pnl) == len(rets)

    pnl_mc = simulate_monte_carlo_pnl(portfolio, rets, n_scenarios=1000)
    assert len(pnl_mc) == 1000
