from typing import Optional, List
from pydantic import BaseModel


class SimulateIn(BaseModel):
    hotel_id: str
    room: str
    plan: str
    start: str
    end: str
    partner_name: Optional[str] = None
    apply_commission: bool = True
    apply_partner_discount: bool = True
    promo_discount: float = 0.0


class AvailabilityRequest(BaseModel):
    hotel_id: str
    start_date: str
    end_date: str
    room_types: List[str] = []
