
#Configuracion de la base de datos (mysql)
from typing import Optional
from app.config.ConfigENV import ConfigENV
import aiomysql
from fastapi import HTTPException 

class SettingsDB():
    configData:Optional[dict]=None
    pool:Optional[aiomysql.Pool]=None
    def __init__(self):
        if self.configData is None: 
            #Extrae los valores del archivo de configuracion de las variables de entorno, solicitando las que son necesarias para la conexion
            self.configData={
            "host":ConfigENV.HOST_DATABASE,
            "user":ConfigENV.USER_DATABASE,
            "password":ConfigENV.PASSWORD_DATABASE,
            "db":ConfigENV.DATABASE_NAME,
            "maxsize":ConfigENV.POOL_SIZE,
            "port":ConfigENV.PORT_DATABASE,
            }
#funcion que ayuda a la conexion a la base de datos, usando una conexion pool para mejor eficiencia
    async def getConnection(self)->aiomysql.Pool:
        try:
            if self.pool is None:
                self.pool=await aiomysql.create_pool(autocommit=True,**self.configData);
            return self.pool
        except aiomysql.DatabaseError as e:
            raise HTTPException(503, "Error en la conexion de base de datos")
        except Exception as e:
            raise  HTTPException(500, "Error desconocido en la conexion de base de datos")

#Crea una instancia unica para la conexion de bd 
ConfigDB=SettingsDB()

