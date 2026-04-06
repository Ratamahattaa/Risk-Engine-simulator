# app/models/instruments.py
from dataclasses import dataclass


@dataclass
class Instrument:
    """
    Simple financial instrument model.
    """
    id: str
    name: str
    instrument_type: str  # 'stock', 'bond', 'fx'
    currency: str = "USD"


@dataclass
class Position:
    """
    Portfolio position: instrument + quantity + current price.
    """
    instrument: Instrument
    quantity: float
    current_price: float

    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price
