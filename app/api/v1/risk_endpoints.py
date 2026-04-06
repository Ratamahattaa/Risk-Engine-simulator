# app/api/v1/risk_endpoints.py
from fastapi import APIRouter, Response
from app.core.config import settings
from app.services.simulation import (
    load_market_data,
    compute_log_returns,
    portfolio_pnl_from_returns,
    build_example_portfolio,
    simulate_monte_carlo_pnl,
)
from app.services.var_es import (
    historical_var_es,
    parametric_var_es,
    monte_carlo_var_es,
)
from app.services.reporting import plot_loss_distribution, generate_pdf_report
from app.models.schemas import (
    PortfolioSummaryResponse,
    VarEsResponse,
)
import numpy as np

router = APIRouter(prefix="/risk", tags=["risk"])


@router.get("/portfolio-summary", response_model=PortfolioSummaryResponse)
def portfolio_summary():
    """
    Returns basic information about the example portfolio.
    """
    portfolio = build_example_portfolio()
    return {
        "portfolio_id": portfolio.id,
        "name": portfolio.name,
        "market_value": portfolio.market_value(),
        "positions": [
            {
                "instrument_id": p.instrument.id,
                "name": p.instrument.name,
                "type": p.instrument.instrument_type,
                "quantity": p.quantity,
                "current_price": p.current_price,
                "market_value": p.market_value,
            }
            for p in portfolio.positions
        ],
    }


@router.get("/var-es", response_model=VarEsResponse)
def compute_var_es(alpha: float = None):
    """
    Calculates VaR and ES using three methods: historical, parametric, Monte Carlo.
    """
    if alpha is None:
        alpha = settings.var_confidence_level

    portfolio = build_example_portfolio()
    prices = load_market_data()
    returns = compute_log_returns(prices)
    pnl = portfolio_pnl_from_returns(portfolio, returns)
    pnl_mc = simulate_monte_carlo_pnl(portfolio, returns)

    hist_var, hist_es = historical_var_es(pnl, alpha)
    par_var, par_es = parametric_var_es(pnl, alpha)
    mc_var, mc_es = monte_carlo_var_es(pnl_mc, alpha)

    return {
        "alpha": alpha,
        "historical": {"var": hist_var, "es": hist_es},
        "parametric": {"var": par_var, "es": par_es},
        "monte_carlo": {"var": mc_var, "es": mc_es},
    }


@router.get("/loss-distribution.png")
def loss_distribution_plot(alpha: float = None):
    """
    Returns loss distribution chart as PNG.
    """
    if alpha is None:
        alpha = settings.var_confidence_level

    portfolio = build_example_portfolio()
    prices = load_market_data()
    returns = compute_log_returns(prices)
    pnl = portfolio_pnl_from_returns(portfolio, returns)
    losses = -pnl.values

    hist_var, hist_es = historical_var_es(pnl, alpha)
    img_bytes = plot_loss_distribution(losses, hist_var, hist_es)

    return Response(content=img_bytes, media_type="image/png")


@router.get("/risk-report.pdf")
def risk_report(alpha: float = None):
    """
    Generates simple PDF report with risk metrics.
    """
    if alpha is None:
        alpha = settings.var_confidence_level

    portfolio = build_example_portfolio()
    prices = load_market_data()
    returns = compute_log_returns(prices)
    pnl = portfolio_pnl_from_returns(portfolio, returns)
    pnl_mc = simulate_monte_carlo_pnl(portfolio, returns)

    hist_var, hist_es = historical_var_es(pnl, alpha)
    par_var, par_es = parametric_var_es(pnl, alpha)
    mc_var, mc_es = monte_carlo_var_es(pnl_mc, alpha)

    metrics = {
        "Historical VaR": hist_var,
        "Historical ES": hist_es,
        "Parametric VaR": par_var,
        "Parametric ES": par_es,
        "Monte Carlo VaR": mc_var,
        "Monte Carlo ES": mc_es,
    }

    pdf_bytes = generate_pdf_report(metrics, alpha)
    return Response(content=pdf_bytes, media_type="application/pdf")
