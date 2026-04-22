import asyncio
import logging
import os
import sys
from logging.handlers import RotatingFileHandler


LOG_FILE = os.path.join("logs", "app.log")


def setup_logging() -> None:
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    sys.excepthook = _log_uncaught_exception


def configure_asyncio_exception_logging(loop: asyncio.AbstractEventLoop) -> None:
    loop.set_exception_handler(_log_asyncio_exception)


def _log_uncaught_exception(exc_type, exc_value, exc_traceback) -> None:
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    logging.getLogger(__name__).critical(
        "Uncaught exception",
        exc_info=(exc_type, exc_value, exc_traceback),
    )


def _log_asyncio_exception(loop, context) -> None:
    exception = context.get("exception")
    message = context.get("message", "Unhandled asyncio exception")
    if exception:
        logging.getLogger(__name__).error(
            message,
            exc_info=(type(exception), exception, exception.__traceback__),
        )
    else:
        logging.getLogger(__name__).error(message)
