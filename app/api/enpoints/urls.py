from fastapi.routing import APIRouter
from fastapi import Query, Body, Depends, HTTPException
from pydantic import BaseModel, AnyUrl, field_validator, Field, ConfigDict
from typing import Annotated
from fastapi.responses import RedirectResponse
from app.controllers.ControllerDB import get_connect
from app.services.URLServices import GenerateURL
import aiomysql
from datetime import datetime, timezone
from app.Responses.ResponseUrls import ResponseReportUrls, ResponseReportUrlsUsers
from app.services.ServiceJWT import VerifyJWT
from app.config.ConfigLogging import LOG

class UrlData(BaseModel):
    model_config=ConfigDict(str_strip_whitespace=True)
    url:AnyUrl=Field(..., min_length=10, )
    @field_validator("url",mode='before')
    @classmethod
    def ValidateURL(cls, value):
        if value is None or value == "":
            raise HTTPException(404, "El formato de la url no es la correcta")
        
        return value

    




router=APIRouter()
@router.get("/verifyURL", description="Busca la url si existe en la base de datos, si esta existe te redirige a ella", name="Verificar URL")
async def verifyURL(url:Annotated[str, Query(...) ], connectDB:Annotated[aiomysql.pool, Depends(get_connect)],  tokenAuthorization:Annotated[dict, Depends(VerifyJWT)]):
    try:
        async with connectDB.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute("SELECT * FROM urls where urlChica=%s", (url,))
            response=await cursor.fetchall()
            if len(response)==0:
                raise HTTPException(404, "La url que usted busca no se puede localizar")
            await cursor.execute("UPDATE urls SET veses_abierta=veses_abierta+1");
        return RedirectResponse(url=response[0]["urlLarga"])
    except Exception as e:
        LOG.error(f"Error en el endpoint verifyURL: {str(e)}")
        raise HTTPException(503,"Hubo un error en la busqueda de la url, intentelo mas tarde")



@router.post("/createURl", name="Crear acortamiento de URL", description="Crea una url mas corta a la url original la cual puede ser demaciada larga haciendo mas comodo su trasnpaso al compartirlas con otras personas")
async def createURL(url:Annotated[UrlData,Body()], connectionDB:Annotated[aiomysql.pool, Depends(get_connect)], tokenAuthorization:Annotated[dict, Depends(VerifyJWT)]):
    try:
        await connectionDB.begin()
        async with connectionDB.cursor() as cursor:
            
            await cursor.execute("SELECT * FROM urls where urlLarga=%s", (url.url,))
            if len(await cursor.fetchall())>0:
                raise HTTPException(409,"La url ya se encuentra registrada")
            while True:
                data=GenerateURL()
                await cursor.execute("select * from urls where urlChica=%s",(data,))
                response=await cursor.fetchall()
                if len(response)==0:
                    break
            data_fecha=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            print(data_fecha)
            await cursor.execute("INSERT INTO urls(urlChica,urlLarga, fecha_creacion,veses_abierta, id_usuarios) values (%s, %s,%s,%s,%s)", (data,url.url,(data_fecha),0,tokenAuthorization["sub"],))
            await connectionDB.commit()
        return {
            "URL_CORTA: ":data,
            "URL_LARGA: ":url,
            "STATUS: ":"La url se ha creado y insertado correctamente"
        }
    except aiomysql.ProgrammingError as e:
        await connectionDB.rollback();
        raise HTTPException(412, "Existe un error en alguna operacion relacionada con la base de datos")
    except Exception as e:
        await connectionDB.rollback();
        LOG.error(f"Error en el endpoint createURL: {str(e)}")
        raise HTTPException(412, str(e))


@router.get("/InformeURLs", response_model=ResponseReportUrls)
async def createinforme(coonDB:Annotated[aiomysql.pool, Depends(get_connect)], tokenAuthorization:Annotated[dict, Depends(VerifyJWT)])->ResponseReportUrls:
    if str(tokenAuthorization["rol"]).lower()!="usuario":
        raise HTTPException(401,"Usuario no autorizado")
    try:
        async with coonDB.cursor(aiomysql.DictCursor) as cursor:
            await cursor.execute(
    "SELECT (SELECT SUM(veses_abierta) FROM urls) AS total_redirects, "
    "(SELECT COUNT(*) FROM urls) AS urls, " 
    "(SELECT urlChica FROM urls WHERE veses_abierta = (SELECT MAX(veses_abierta) FROM urls) LIMIT 1) AS url_mas_usada, "
    "id, urlChica, urlLarga, fecha_creacion, veses_abierta FROM urls "
)
            response=await cursor.fetchall()
    
            if len(response)==0:
                raise HTTPException(404, "No se encontraron ningun recurso disponible")
            fechas_url=[str(registro["fecha_creacion"]) for registro in response]
            url_db=[str(registro["urlChica"]) for registro in response]
            ultimas_urls= []
            if len(fechas_url)<4:
                ultimas_urls+=url_db
            else:
                for  i in range(3):
                    fechaMayor=max(fechas_url)
                    ultimas_urls.append(url_db[fechas_url.index(fechaMayor)])
                    fechas_url.remove(fechaMayor)
        return  ResponseReportUrls(
    total_urls_creadas=response[0]["urls"], 
    total_redirects=response[0]["total_redirects"],
    url_mas_usada=response[0]["url_mas_usada"],
    ultimas_urls=ultimas_urls
)
    except aiomysql.ProgrammingError as e:
        LOG.error(f"endpoint: createinforme, Existe un error en alguna operacion relacionada con la base de datos {str(e)}")
        raise HTTPException(412, "Existe un error en alguna operacion relacionada con la base de datos")
    except Exception as e:
        LOG.error(f"Error en el endpoint createinforme: {str(e)}")
        raise HTTPException(412, str(e))
    

@router.get("/urlscreadas", response_model=ResponseReportUrlsUsers, name="Informe de las url creadas por usuario", description="Te muestra un pequeño informe de todas las url creados dependiendo el usuario quien lo solicita")
async def URLsUsers(conndb:Annotated[aiomysql.pool, Depends(get_connect)],tokenAuthorization:Annotated[dict, Depends(VerifyJWT)])->ResponseReportUrlsUsers:
    try:
        async with conndb.cursor(aiomysql.DictCursor)as cursor:
            await cursor.execute("  SELECT * FROM urls where id_usuarios=%s", (tokenAuthorization["sub"],))
            response=await cursor.fetchall()

            if len (response)==0:
                raise HTTPException(404, "No se encontro ningun registro de alguna creacion de url en su perfil")
            
            return ResponseReportUrlsUsers(total_urls_creadas=len(response), urls=response)
    except Exception as e:
        LOG.error(f"Error en el endpoint URLsUsers: {str(e)}")
        raise HTTPException(503,"Hubo un error en la busqueda de las url, intentelo mas tarde")
