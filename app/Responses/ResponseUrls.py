#Formas de respuestas que se usaran en los endpoind de las URLS
from pydantic import BaseModel
from typing import Any

class ResponseReportUrls(BaseModel):
    total_urls_creadas:int
    total_redirects:int
    url_mas_usada:Any
    ultimas_urls:list


class ResponseReportUrlsUsers(BaseModel):
    total_urls_creadas:int
    urls:list