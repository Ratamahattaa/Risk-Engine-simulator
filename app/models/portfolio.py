# app/models/portfolio.py
from dataclasses import dataclass, field
from typing import List
from .instruments import Position


@dataclass
class Portfolio:
    """
    Portfolio composed of multiple positions.
    """
    id: str
    name: str
    positions: List[Position] = field(default_factory=list)

    def market_value(self) -> float:
        return sum(p.market_value for p in self.positions)
