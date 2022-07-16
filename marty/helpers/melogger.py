import logging
from os import getenv

logging.basicConfig()


def get_logger(name=None):
    _logger = logging.getLogger(name)

    log_level = getenv('LOG_LEVEL', 'WARNING')
    _logger.setLevel(log_level)
    return _logger
