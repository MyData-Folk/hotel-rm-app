from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

import app.config

security_scheme = HTTPBearer(auto_error=False)


async def verify_api_key(
    credentials: HTTPAuthorizationCredentials = Security(security_scheme),
):
    if not app.config.API_KEY:
        return None
    if not credentials or credentials.credentials != app.config.API_KEY:
        raise HTTPException(status_code=401, detail="Clé API invalide ou manquante")
    return credentials.credentials
