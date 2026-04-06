# app/models/schemas.py
from pydantic import BaseModel
from typing import List


class PositionSummary(BaseModel):
    instrument_id: str
    name: str
    type: str
    quantity: float
    current_price: float
    market_value: float


class PortfolioSummaryResponse(BaseModel):
    portfolio_id: str
    name: str
    market_value: float
    positions: List[PositionSummary]


class VarEsMethodResult(BaseModel):
    var: float
    es: float


class VarEsResponse(BaseModel):
    alpha: float
    historical: VarEsMethodResult
    parametric: VarEsMethodResult
    monte_carlo: VarEsMethodResult
