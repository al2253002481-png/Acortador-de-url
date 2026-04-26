from app.config.ConfigDB import ConfigDB
#Controlador para las multiples conexiones 
async def get_connect():
    pool = await ConfigDB.getConnection()
    async with pool.acquire() as conn:
        yield conn