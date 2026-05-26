from pydantic import BaseModel 
from datetime import date

class CycleCreate (BaseModel):
    last_period:str
    cycle_length:int

    class Config:
        from_attributes=True
        