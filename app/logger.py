from logging.handlers import RotatingFileHandler
import logging
from pythonjsonlogger import jsonlogger
#sets up logger with rotating file handler and json formatter
logger = logging.getLogger(__name__)
handler = RotatingFileHandler('app.log', maxBytes=1024*1024, backupCount=5)
formatter = jsonlogger.JsonFormatter('%(asctime)s - %(user)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)