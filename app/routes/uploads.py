import io
import os
import json
import logging

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from sqlmodel import Session, select

from app.auth import verify_api_key
import app.config
from app.dependencies import get_session
from app.middleware import limiter
from app.models import HotelConfig
from app.services.parser import parse_sheet_to_structure
from app.utils import decode_hotel_id

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Uploads"])


@router.post("/upload/excel")
@limiter.limit("10/minute")
async def upload_excel(
    request: Request,
    hotel_id: str = Query(...),
    file: UploadFile = File(...),
    _auth=Depends(verify_api_key),
):
    hotel_id = decode_hotel_id(hotel_id)

    if not file.filename.lower().endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="Format non supporté. Utilisez .xlsx ou .csv")

    try:
        content = await file.read()
        if len(content) > app.config.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"Fichier trop volumineux. Taille maximale: {app.config.MAX_UPLOAD_SIZE // (1024*1024)} MB",
            )
        logger.info(f"Upload Excel/CSV pour {hotel_id}, taille: {len(content)} bytes")

        if file.filename.lower().endswith('.xlsx'):
            df = pd.read_excel(io.BytesIO(content), header=None)
        else:
            df = pd.read_csv(io.BytesIO(content), header=None, encoding='utf-8', sep=';')

        parsed = parse_sheet_to_structure(df)
        out_path = os.path.join(app.config.DATA_DIR, f'{hotel_id}_data.json')

        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(parsed, f, indent=2, ensure_ascii=False)

        logger.info(f"Données sauvegardées pour {hotel_id}: {len(parsed.get('rooms', {}))} chambres")

        return {
            'status': 'ok',
            'hotel_id': hotel_id,
            'rooms_found': len(parsed.get('rooms', {})),
            'dates_processed': len(parsed.get('dates_processed', [])),
            'source_info': parsed.get('report_generated_at', 'Source inconnue'),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur traitement fichier pour {hotel_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erreur lors du traitement du fichier")


@router.post("/upload/config")
@limiter.limit("10/minute")
async def upload_config(
    request: Request,
    hotel_id: str = Query(...),
    file: UploadFile = File(...),
    _auth=Depends(verify_api_key),
    session: Session = Depends(get_session),
):
    hotel_id = decode_hotel_id(hotel_id)

    try:
        content = await file.read()
        if len(content) > app.config.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"Fichier trop volumineux. Taille maximale: {app.config.MAX_UPLOAD_SIZE // (1024*1024)} MB",
            )
        logger.info(f"Upload config pour {hotel_id}, taille: {len(content)} bytes")

        try:
            parsed = json.loads(content.decode('utf-8'))
        except json.JSONDecodeError as e:
            logger.error(f"JSON invalide pour {hotel_id}: {str(e)}")
            raise HTTPException(status_code=400, detail=f"Fichier JSON invalide: {str(e)}")

        if not isinstance(parsed, dict):
            raise HTTPException(status_code=400, detail="Le fichier JSON doit être un objet")

        file_hotel_id = parsed.get('hotel_id', '').lower().strip()
        if file_hotel_id and file_hotel_id != hotel_id:
            logger.warning(f"Incohérence ID: fichier={file_hotel_id}, paramètre={hotel_id}")

        existing = session.exec(select(HotelConfig).where(HotelConfig.hotel_id == hotel_id)).first()
        if existing:
            existing.config_json = json.dumps(parsed, ensure_ascii=False, indent=2)
        else:
            session.add(HotelConfig(hotel_id=hotel_id, config_json=json.dumps(parsed, ensure_ascii=False, indent=2)))
        session.commit()

        logger.info(f"Config sauvegardée pour {hotel_id}: {len(parsed.get('partners', {}))} partenaires")

        return {
            'status': 'ok',
            'hotel_id': hotel_id,
            'partners_count': len(parsed.get('partners', {})),
            'has_display_order': 'displayOrder' in parsed,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur sauvegarde config pour {hotel_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erreur lors de la sauvegarde de la configuration")
