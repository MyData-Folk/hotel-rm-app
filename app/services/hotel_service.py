import os
import json
import logging

from fastapi import HTTPException
from sqlmodel import Session, select

import app.config
from app.dependencies import engine
from app.models import HotelConfig

logger = logging.getLogger(__name__)


def load_hotel_data(hotel_id: str) -> dict:
    path = os.path.join(app.config.DATA_DIR, f'{hotel_id}_data.json')
    if not os.path.exists(path):
        raise HTTPException(
            status_code=404,
            detail=f"Données de planning introuvables pour '{hotel_id}'. Veuillez d'abord uploader un fichier Excel.",
        )
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Erreur lecture données pour {hotel_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors de la lecture des données")


def load_hotel_config(hotel_id: str) -> dict:
    with Session(engine) as session:
        cfg = session.exec(select(HotelConfig).where(HotelConfig.hotel_id == hotel_id)).first()
        if not cfg:
            raise HTTPException(
                status_code=404,
                detail=f"Configuration introuvable pour '{hotel_id}'. Veuillez d'abord uploader un fichier JSON de configuration.",
            )
        try:
            return json.loads(cfg.config_json)
        except Exception as e:
            logger.error(f"Erreur parsing config pour {hotel_id}: {str(e)}")
            raise HTTPException(status_code=500, detail="Erreur lors de la lecture de la configuration")
