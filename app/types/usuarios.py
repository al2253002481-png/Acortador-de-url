#Tipos de datos que se validaran en los endpoints Uusuarios
from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from fastapi import HTTPException
import re

class createUser(BaseModel):
    model_config=ConfigDict(strict=True,extra='forbid')
    nombre:str= Field(...,description="El nombre que el usuario tendra en el sistema", examples=["Santiago", "Tania"], max_length=30, min_length=2,to_lower=True )

    correo:EmailStr=Field(...,description="El correo asociado al usuario", examples=["santiago@gmail.com", "Tania@gmail.com"], max_length=30, min_length=6, to_lower=True )

    password:str=Field(..., description="La contraseña con la que podra el usuario acceder", examples=["Sansan5%", "TanTan18#"], max_length=20, min_length=8)
    @field_validator("password", mode='after')
    @classmethod
    def validatePassword(cls, value):
        if not re.search(r'[A-Z]', value):
            raise ValueError('Debe contener al menos una mayúscula')
        if not re.search(r'\d', value):
            raise ValueError('Debe contener al menos un número')
        if not re.search(r'[#$@!%&*]', value):
            raise ValueError('Debe contener al menos un carácter especial (#$@!%&*)')
        return value


class authUser(BaseModel):
    password:str=Field(..., description="La contraseña la cual es la que esta asociada a tu cuenta y con la que podras acceder",examples=["Sansan5%", "TanTan18#"], max_length=20, min_length=8, )
    correo:EmailStr=Field(...,description="El correo asociado al usuario", examples=["santiago@gmail.com", "Tania@gmail.com"], max_length=30, min_length=6, to_lower=True )
