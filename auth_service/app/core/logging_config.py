import os
import logging
from logging.handlers import TimedRotatingFileHandler


def setup_logging() -> None:
    """
    Configure application-wide logging.

    - Logs directory: ./logs
    - Console handler: DEBUG+
    - Rotating file handler: INFO+, rotated daily, keep 7 days
    - Error file handler: ERROR+
    """
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)

    log_format = "[%(asctime)s] %(levelname)s in %(name)s: %(message)s"
    formatter = logging.Formatter(log_format)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Clear existing handlers (to prevent duplicate logs)
    if root_logger.handlers:
        root_logger.handlers.clear()

    # Console handler (DEBUG+)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # File handler (INFO+, rotated daily)
    file_handler = TimedRotatingFileHandler(
        os.path.join(log_dir, "app.log"),
        when="midnight",
        backupCount=7,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Error file handler (ERROR+)
    error_handler = logging.FileHandler(
        os.path.join(log_dir, "errors.log"),
        encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    root_logger.addHandler(error_handler)




# import os
# import logging
# from logging.handlers import TimedRotatingFileHandler

# def setup_logging():
#     log_dir = 'logs'
#     os.makedirs(log_dir, exist_ok=True)

#     formatter = logging.Formatter(
#         '[%(asctime)s] %(levelname)s in %(name)s: %(message)s'
#     )

#     root_logger = logging.getLogger()
#     root_logger.setLevel(logging.DEBUG)

#     console_handler = logging.StreamHandler()
#     console_handler.setLevel(logging.DEBUG)
#     console_handler.setFormatter(formatter)

#     file_handler = TimedRotatingFileHandler(
#         os.path.join(log_dir, 'app.log'), when='midnight', backupCount=7, encoding='utf-8'
#     )
#     file_handler.setLevel(logging.INFO)
#     file_handler.setFormatter(formatter)

#     error_handler = logging.FileHandler(os.path.join(log_dir, 'errors.log'))
#     error_handler.setLevel(logging.ERROR)
#     error_handler.setFormatter(formatter)