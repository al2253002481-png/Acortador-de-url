#Servicios para la verificacion de codigos JWT (autenticacion)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
from app.config.ConfigENV import ConfigENV
import jwt
from fastapi import HTTPException, Depends
from app.config.ConfigLogging import LOG
security=HTTPBearer()

def VerifyJWT(data:Annotated[HTTPAuthorizationCredentials, Depends(security)])->dict:
    try:
        data=jwt.decode(jwt=f"{data.credentials}", algorithms=ConfigENV.JWT_AlGORITHM, key=ConfigENV.JWT_key)
        return data
    except jwt.ExpiredSignatureError:
        LOG.warning("El usuario no tiene acceso, el tokend ha expirado")
        raise HTTPException(401, "No tiene acceso el tokend ha expirado")
    except jwt.DecodeError as e:
        LOG.warning("El JWT no se reconoce")
        raise HTTPException(401, "Usuario desconocido")
    except Exception as e:
        LOG.warning(f'Hubo un error al verificar el JWT{str(e)}')
        raise HTTPException(406, "Hubo un problema desconocido ")