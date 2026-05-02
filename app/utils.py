import re
import urllib.parse

from fastapi import HTTPException

HOTEL_ID_PATTERN = re.compile(r'^[a-z0-9][a-z0-9_-]{2,63}$')


def decode_hotel_id(hotel_id: str) -> str:
    decoded = urllib.parse.unquote(hotel_id).lower().strip()
    if not HOTEL_ID_PATTERN.match(decoded):
        raise HTTPException(
            status_code=400,
            detail="ID d'hôtel invalide. Caractères autorisés: lettres minuscules, chiffres, tirets, underscores.",
        )
    return decoded


def safe_int(val) -> int:
    import pandas as pd

    if pd.isna(val) or val is None:
        return 0
    try:
        if isinstance(val, str):
            val = val.strip().upper()
            if val in ("X", "N/A", "-", ""):
                return 0
            val = re.sub(r'[^\d]', '', val)
            if not val:
                return 0
        return int(float(str(val).replace(',', '.')))
    except (ValueError, TypeError, AttributeError):
        return 0
