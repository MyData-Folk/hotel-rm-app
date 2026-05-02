import os
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

import app.config
from app.dependencies import get_session
from app.models import HotelConfig
from app.services.hotel_service import load_hotel_config, load_hotel_data
from app.utils import decode_hotel_id

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Data"])


@router.get("/data")
def get_data(hotel_id: str = Query(...)):
    hotel_id = decode_hotel_id(hotel_id)
    data = load_hotel_data(hotel_id)
    logger.info(f"Données chargées pour {hotel_id}")
    return data


@router.get("/config")
def get_config(hotel_id: str = Query(...)):
    hotel_id = decode_hotel_id(hotel_id)
    config_data = load_hotel_config(hotel_id)
    logger.info(f"Config chargée pour {hotel_id}")
    return config_data


@router.get("/plans/partner", tags=["Plans"])
def get_plans_by_partner(
    hotel_id: str = Query(...),
    partner_name: str = Query(...),
    room_type: str = Query(...),
):
    try:
        hotel_id = decode_hotel_id(hotel_id)

        hotel_data = load_hotel_data(hotel_id)
        hotel_config = load_hotel_config(hotel_id)

        room_data = hotel_data.get("rooms", {}).get(room_type)
        if not room_data:
            raise HTTPException(status_code=404, detail=f"Chambre '{room_type}' introuvable")

        partner_info = hotel_config.get("partners", {}).get(partner_name, {})
        partner_codes = partner_info.get("codes", [])

        if not partner_name or not partner_info:
            all_plans = list(room_data.get("plans", {}).keys())
            return {
                "hotel_id": hotel_id,
                "partner_name": partner_name or "Direct",
                "room_type": room_type,
                "plans": all_plans,
                "plans_count": len(all_plans),
            }

        compatible_plans = []
        all_plans = room_data.get("plans", {})

        for plan_name in all_plans.keys():
            if any(code.lower() in plan_name.lower() for code in partner_codes):
                compatible_plans.append(plan_name)

        if not compatible_plans:
            logger.warning(f"Aucun plan compatible trouvé pour {partner_name} dans {room_type}")
            compatible_plans = list(all_plans.keys())

        return {
            "hotel_id": hotel_id,
            "partner_name": partner_name,
            "room_type": room_type,
            "plans": compatible_plans,
            "plans_count": len(compatible_plans),
            "partner_commission": partner_info.get("commission", 0),
            "partner_discount": partner_info.get("defaultDiscount", {}).get("percentage", 0),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur récupération plans pour {hotel_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors de la récupération des plans")


@router.get("/files/status", tags=["Debug"])
def check_files_status(hotel_id: str = Query(...), session: Session = Depends(get_session)):
    hotel_id = decode_hotel_id(hotel_id)
    data_path = os.path.join(app.config.DATA_DIR, f'{hotel_id}_data.json')

    config_exists = (
        session.exec(select(HotelConfig).where(HotelConfig.hotel_id == hotel_id)).first()
        is not None
    )

    return {
        "hotel_id": hotel_id,
        "data_file_exists": os.path.exists(data_path),
        "config_exists": config_exists,
        "data_file_path": data_path,
    }
