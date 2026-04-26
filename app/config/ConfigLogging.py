import logging
#configuracion de log
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    filemode="a",
    filename="log.log",
)

# Usa el logger de este módulo para la app
LOG = logging.getLogger(__name__)