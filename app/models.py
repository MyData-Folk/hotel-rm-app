from typing import Optional
from sqlmodel import SQLModel, Field


class Hotel(SQLModel, table=True):
    hotel_id: str = Field(primary_key=True)


class HotelConfig(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hotel_id: str = Field(index=True, unique=True)
    config_json: str
