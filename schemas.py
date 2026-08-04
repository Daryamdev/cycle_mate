from datetime import date
from pydantic import BaseModel, ConfigDict


class CycleCreate(BaseModel):
    last_period: str
    cycle_length: int

    model_config = ConfigDict(from_attributes=True)