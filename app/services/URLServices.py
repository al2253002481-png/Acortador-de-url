from datetime import datetime, timezone
import base62
import secrets
import math
from app.config.ConfigLogging import LOG
def GenerateURL():
    try:
        data_time=f"{datetime.now(timezone.utc).strftime("%d%m%Y%H%M%S")}"
        data_secret=f"{secrets.token_hex(82)}"
        new_secret=""
        for index, valor in enumerate(data_secret):
            if index%2==0:
                new_secret=f"{new_secret}{valor}"
        all_data=int(f"{int(new_secret[0:math.floor(len(new_secret)/3)],16)}{data_time}")
        return base62.encode(all_data)
    except Exception as e:
        LOG.error("Error al crear el algoritmo para la url pequeña")
        raise e