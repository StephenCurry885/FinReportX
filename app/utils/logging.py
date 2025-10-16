import json
import logging
import sys
from pathlib import Path
from typing import Optional


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
        }
        if record.exc_info:
            payload['exc_info'] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def get_logger(name: str = 'finreportx', level: str = 'INFO', json_log: bool = True, access_log_path: Optional[str] = None) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    handler = logging.StreamHandler(sys.stdout)
    if json_log:
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(logging.Formatter('[%(levelname)s] %(name)s: %(message)s'))
    logger.addHandler(handler)

    if access_log_path:
        Path(access_log_path).parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(access_log_path, encoding='utf-8')
        file_handler.setFormatter(JsonFormatter())
        file_handler.setLevel(logging.INFO)
        logger.addHandler(file_handler)

    return logger
