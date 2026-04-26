from pydantic_settings import BaseSettings, SettingsConfigDict

#Se configura la extraccion de variables de entorno (.env) usando la libreria de pydantic_settings 
#Si tiene dauda de como se usa la libreria se recomienda ir a revisar su documentacion de la libreria
class SettingsENV(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env", env_file_encoding='utf8')
    #Config para la base de datos
    HOST_DATABASE:str="localhost"
    PORT_DATABASE:int=3306
    USER_DATABASE:str="root"
    PASSWORD_DATABASE :str=""
    DATABASE_NAME:str="ejercicio"
    POOL_SIZE:int=10
    #config JWT
    JWT_key:str
    JWT_AlGORITHM:str="HS256"
ConfigENV=SettingsENV()