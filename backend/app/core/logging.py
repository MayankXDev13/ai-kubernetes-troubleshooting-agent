from loguru import logger


def setup_logging() -> None:
    logger.remove()
    logger.add(lambda message: print(message, end=""), level="INFO")
