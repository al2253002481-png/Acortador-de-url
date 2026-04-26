#Formas de respuestas que se usaran en los endpoind de los Usuarios
from pydantic import BaseModel

class ResponseAuthUser(BaseModel):
    code:int
    message:str
    details:str
    token:str

class ResponseCreateUser(BaseModel):
    code:int
    details:str
    message:str
