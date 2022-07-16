import os

from marty import load_commands, bot
from marty.helpers.melogger import get_logger

logger = get_logger(__name__)

if __name__ == "__main__":
    logger.info('heeey buddy')
    load_commands()
    bot.run(os.getenv('DISCORD_TOKEN'))
