from functools import lru_cache

from pydantic import FiniteFloat, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SELRISK_", env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://selrisk@127.0.0.1:5432/selrisk"
    origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    rain_medium: FiniteFloat = Field(default=10, gt=0)
    rain_high: FiniteFloat = Field(default=25, gt=0)
    water_medium: FiniteFloat = Field(default=0.75, gt=0)
    water_high: FiniteFloat = Field(default=1.0, gt=0)
    freshness_minutes: int = Field(default=120, ge=1, le=10080)

    @model_validator(mode="after")
    def check_thresholds(self):
        if self.rain_medium >= self.rain_high or self.water_medium >= self.water_high:
            raise ValueError("Orta risk eşikleri yüksek risk eşiklerinden küçük olmalıdır.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
