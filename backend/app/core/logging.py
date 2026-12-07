import logging
import logging.config

from app.core.config import settings


def setup_logging() -> None:
    log_level = "DEBUG" if settings.debug else "INFO"

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": (
                        "%(asctime)s | %(levelname)s | "
                        "%(name)s | %(message)s"
                    ),
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "standard",
                    "level": log_level,
                },
            },
            "root": {
                "handlers": ["console"],
                "level": log_level,
            },
            "loggers": {
                "uvicorn": {
                    "level": "INFO",
                    "propagate": True,
                },
                "uvicorn.error": {
                    "level": "INFO",
                    "propagate": True,
                },
                "uvicorn.access": {
                    "level": "INFO",
                    "propagate": True,
                },
            },
        }
    )
