#Endpoints para los usuarios (registro y inicio de sesion)
from fastapi.routing import APIRouter
from app.types.usuarios import createUser, authUser
from fastapi import Body, Depends, HTTPException
from typing import Annotated
import aiomysql
from app.controllers.ControllerDB import get_connect
import bcrypt
import jwt
from app.config.ConfigENV import ConfigENV
from datetime import datetime, timedelta, timezone
from app.Responses.Usuarios import ResponseAuthUser, ResponseCreateUser
from app.config.ConfigLogging import LOG
router=APIRouter()
#Enpoint donde se valida y crea el usuario para la insertacion en la bd 
@router.post("/createuser", name="Crear usuario", description="Enpoint para poder crear mas usuarios")
async def createuser(datauser:Annotated[createUser, Body()],coonDB:Annotated[aiomysql.pool, Depends(get_connect)] ):
    try:
        
        await coonDB.begin()
        async with coonDB.cursor(aiomysql.DictCursor) as cursor:
            correo,nombre,password=datauser.correo, datauser.nombre, datauser.password
            await cursor.execute("SELECT * FROM usuarios WHERE correo=%s", (correo,))
            responseData=await cursor.fetchall()
            if len(responseData)>0:
                raise HTTPException(409, "El correo ya esta asociado a una cuenta, ingresa otro que este disponible")
            #el id_tipo es 2 ya que pertenece al tipo  "usuario"
            password =bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(12))
            await cursor.execute("INSERT INTO usuarios(nombre,correo, password, id_tipo) VALUES (%s,%s,%s,%s)", (nombre,correo, password, 2,))
            await coonDB.commit()
            return ResponseCreateUser(
                message="El usuario se ha creado",
                details="El usuario se ha creado exitosamente y ahora puedes iniciar sesion y usar los servicios",
                code=201
            )
    except aiomysql.ProgrammingError as e:
        LOG.error(f"Error en el endpoint creauser: {str(e)}")
        await coonDB.rollback();
        raise HTTPException(412, "Existe un error en alguna operacion relacionada con la base de datos")
    except Exception as e:
        LOG.error(f"Error en el endpoint creauser: {str(e)}")
        await coonDB.rollback();
        raise HTTPException(412, str(e))

#Endpoint de inicio de sesion
# Verifica que el usuario existe, en caso de exito le resa un codigo JWT para sus acciones disponibles
@router.post("/login", response_model=ResponseAuthUser, name="Autenticar usuario", description="Inicio de sesion para poder acceder y podertener el token", )
async def authuser(datauser:Annotated[authUser, Body(...)], coonDB:Annotated[aiomysql.pool, Depends(get_connect)] )->ResponseAuthUser:
    try:
        correo, password=datauser.correo, datauser.password
        async with coonDB.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute("select * from usuarios u left join tipo_usuario t on u.id_tipo=t.id_tipo where u.correo=%s", (correo, ))
            response=await cursor.fetchall()
            if len(response)==0:
                raise HTTPException(404, "El correo no esta asociado a ningun usuario, registrate para poder tener acceso")
            checkPassowrd=bcrypt.checkpw(password.encode("utf-8"), response[0]["password"].encode("utf-8"))
            if checkPassowrd ==False:
                raise HTTPException(403, "Revisa tus credenciales correo o contraseña incorrecta")
            payload={
                "sub":str(response[0]["id_usuarios"]),
                "nombre":response[0]["nombre"],
                "correo":response[0]["correo"],
                "rol":response[0]["tipo"],
                "exp": datetime.now(timezone.utc)+ timedelta(hours=2),
                "iat":datetime.now(timezone.utc)
            }
            token=jwt.encode(key=ConfigENV.JWT_key, algorithm=ConfigENV.JWT_AlGORITHM, payload=payload)
            return ResponseAuthUser(code=202, message="El usuario se ha logiado exitosamente", details="El usuario se ha verificado y se ha creado el token jwt para proximas peticiones con expiracion de 2 horas", token=token)
    except Exception as e:
        LOG.error(f"Error en el endpoint authuser: {str(e)}")
        raise HTTPException(503,"Hubo un error al autenticar al usuario, intentelo mas tarde")