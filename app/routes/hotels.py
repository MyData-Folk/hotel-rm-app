import os
import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlmodel import Session, select

from app.auth import verify_api_key
import app.config
from app.dependencies import get_session
from app.middleware import limiter
from app.models import Hotel, HotelConfig
from app.utils import decode_hotel_id

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Hotel Management"])


@router.post("/hotels")
@limiter.limit("10/minute")
def create_hotel(
    request: Request,
    hotel_id: str = Query(..., min_length=3),
    _auth=Depends(verify_api_key),
    session: Session = Depends(get_session),
):
    hotel_id = decode_hotel_id(hotel_id)
    if session.get(Hotel, hotel_id):
        raise HTTPException(status_code=409, detail=f"L'ID d'hôtel '{hotel_id}' existe déjà.")
    hotel = Hotel(hotel_id=hotel_id)
    session.add(hotel)
    session.commit()
    logger.info(f"Hôtel créé: {hotel_id}")
    return {"status": "ok", "hotel_id": hotel_id}


@router.get("/hotels", response_model=List[str])
def get_all_hotels(session: Session = Depends(get_session)):
    hotels = [h.hotel_id for h in session.exec(select(Hotel)).all()]
    logger.info(f"Liste des hôtels récupérée: {len(hotels)} hôtels")
    return hotels


@router.delete("/hotels/{hotel_id}")
@limiter.limit("10/minute")
def delete_hotel(
    request: Request,
    hotel_id: str,
    _auth=Depends(verify_api_key),
    session: Session = Depends(get_session),
):
    hotel_id = decode_hotel_id(hotel_id)
    hotel = session.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Hôtel non trouvé.")

    config = session.exec(select(HotelConfig).where(HotelConfig.hotel_id == hotel_id)).first()
    if config:
        session.delete(config)

    data_path = os.path.join(app.config.DATA_DIR, f'{hotel_id}_data.json')
    if os.path.exists(data_path):
        os.remove(data_path)

    session.delete(hotel)
    session.commit()

    logger.info(f"Hôtel supprimé: {hotel_id}")
    return {"status": "ok", "message": f"Hôtel '{hotel_id}' et ses données supprimés."}
