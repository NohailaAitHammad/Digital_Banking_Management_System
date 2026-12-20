import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "app.log"

logging.basicConfig(
      level=logging.INFO,
      format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
      handlers=[
            logging.StreamHandler(),
            RotatingFileHandler(
                  LOG_FILE,
                  maxBytes=5 *1024  * 1024,
                  backupCount=3,
                  encoding="utf-8"
            )
      ],
      force=True
)

def get_logger(name : str):
      return logging.getLogger(name)
