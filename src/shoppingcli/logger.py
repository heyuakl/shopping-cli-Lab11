
"""Настройка логирования проекта."""

import logging
import logging.config
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование в консоль и файл"""

    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    console_level = "DEBUG" if verbose else "INFO"

    # Словарь конфигурации логирования
    config = {
        "version": 1,

        "disable_existing_loggers": False,

        "formatters": {
            "standard": {
                "format": "[%(asctime)s] [%(levelname)s] %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S"
            }
        },

        # Обработчики сообщений
        "handlers": {

            # Вывод сообщений в консоль
            "console": {
                "class": "logging.StreamHandler",
                "level": console_level,
                "formatter": "standard",
                "stream": "ext://sys.stdout"
            },

            # Запись сообщений в файл с ротацией
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "DEBUG",
                "formatter": "standard",
                "filename": str(log_file),
                "mode": "a",
                "encoding": "utf-8",

                # Максимальный размер файла — 1 МБ
                "maxBytes": 1000000,

                # Количество резервных файлов
                "backupCount": 3
            }
        },

        "loggers": {
            "shoppingcli": {
                "level": "DEBUG",
                "handlers": ["console", "file"],
                "propagate": False
            }
        }
    }

    logging.config.dictConfig(config)

    return logging.getLogger("shoppingcli")
