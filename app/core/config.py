# app/core/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Risk Engine Simulator"
    var_confidence_level: float = 0.95
    monte_carlo_scenarios: int = 10000
    data_path: str = "data/market_data.csv"

    class Config:
        env_file = ".env"


settings = Settings()
