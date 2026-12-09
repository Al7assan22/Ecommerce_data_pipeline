
import logging
import sys


class MaxLevelFilter(logging.Filter):

    def filter(self, record):
        return record.levelno < logging.ERROR


def get_logger(name):

    logger = logging.getLogger(name)

    logger.setLevel(logging.INFO)

    if not logger.handlers:

        # Handler for INFO and WARNING messages
        stdout_handler = logging.StreamHandler(sys.stdout)

        stdout_handler.setLevel(logging.INFO)
        stdout_handler.addFilter(MaxLevelFilter())


        # Handler for ERROR and CRITICAL messages
        stderr_handler = logging.StreamHandler(sys.stderr)

        stderr_handler.setLevel(logging.ERROR)


        # Log message format
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

        stdout_handler.setFormatter(formatter)
        stderr_handler.setFormatter(formatter)


        # Add handlers to logger
        logger.addHandler(stdout_handler)
        logger.addHandler(stderr_handler)


    logger.propagate = False

    return logger
