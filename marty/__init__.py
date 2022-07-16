#!python
import logging
import os
import platform

from disnake import ApplicationCommandInteraction, Status, Intents, Activity, ActivityType, Message, DMChannel, Embed
from disnake.ext import tasks
from disnake.ext.commands import Bot, Context, errors, CommandOnCooldown, MissingPermissions, MissingRequiredArgument

import marty.exceptions as exceptions
from marty.helpers.config import get_config
from marty.helpers.melogger import get_logger

logger = get_logger(__name__)
config = get_config()

intents = Intents.default()
intents.typing = False
intents.message_content = True

bot = Bot(command_prefix=config['prefix'], intents=intents)


def load_commands() -> None:
    logger.debug('load music extension')
    bot.load_extension(f"marty.cogs.normal.music")

    logger.debug('load ia extension')
    bot.load_extension(f"marty.cogs.normal.tangobot")


@bot.event
async def on_ready() -> None:
    """
    The code in this even is executed when the bot is ready
    """
    logging.info(f"Logged in as {bot.user.name}")
    logging.info(f"Python version: {platform.python_version()}")
    logging.info(f"Running on: {platform.system()} {platform.release()} ({os.name})")

    await bot.change_presence(
        activity=Activity(
            type=ActivityType.watching,
            name="Live happens",
            assets={"large_text": "An IA powered bot for discord"}),
        status=Status.online)


@tasks.loop(seconds=1.0)
async def status_task() -> None:
    """
    Setup the game status task of the bot
    """
    activity = bot.activity
    activity.name = 'Oh my god'
    await bot.change_presence(activity=activity, status=Status.online)


@bot.event
async def on_message(message: Message) -> None:
    """
    The code in this event is executed every time someone sends a message, with or without the prefix
    :param message: The message that was sent.
    """

    if message.author == bot.user or message.author.bot:
        # avoid monolog
        return

    if type(message.channel) == DMChannel:
        if message.content[0] == config["prefix"]:
            await bot.process_commands(message)
        else:
            message.content = '~tango ' + message.content
            await bot.process_commands(message)
    else:
        await bot.process_commands(message)


@bot.event
async def on_slash_command(interaction: ApplicationCommandInteraction) -> None:
    """
    The code in this event is executed every time a slash command has been *successfully* executed
    :param interaction: The slash command that has been executed.
    """
    print(
        f"Executed {interaction.data.name} command in {interaction.guild.name} (ID: {interaction.guild.id}) by {interaction.author} (ID: {interaction.author.id})")


@bot.event
async def on_slash_command_error(interaction: ApplicationCommandInteraction, error: Exception) -> None:
    """
    The code in this event is executed every time a valid slash command catches an error
    :param interaction: The slash command that failed executing.
    :param error: The error that has been faced.
    """
    if isinstance(error, exceptions.UserBlacklisted):
        """
        The code here will only execute if the error is an instance of 'UserBlacklisted', which can occur when using
        the @checks.is_owner() check in your command, or you can raise the error by yourself.
        
        'hidden=True' will make so that only the user who execute the command can see the message
        """
        embed = Embed(
            title="Error!",
            description="You are blacklisted from using the bot.",
            color=0xE02B2B
        )
        print("A blacklisted user tried to execute a command.")
        return await interaction.send(embed=embed, ephemeral=True)
    elif isinstance(error, errors.MissingPermissions):
        embed = Embed(
            title="Error!",
            description="You are missing the permission(s) `" + ", ".join(
                error.missing_permissions) + "` to execute this command!",
            color=0xE02B2B
        )
        print("A blacklisted user tried to execute a command.")
        return await interaction.send(embed=embed, ephemeral=True)
    raise error


@bot.event
async def on_command_completion(context: Context) -> None:
    """
    The code in this event is executed every time a normal command has been *successfully* executed
    :param context: The context of the command that has been executed.
    """
    full_command_name = context.command.qualified_name
    split = full_command_name.split(" ")
    executed_command = str(split[0])
    if context.guild is None:
        print(f"Executed {executed_command} command by {context.author} (ID: {context.author.id})")
    else:
        print(
            f"Executed {executed_command} command in {context.guild.name} (ID: {context.message.guild.id}) "
            f"by {context.message.author} (ID: {context.message.author.id})")


@bot.event
async def on_command_error(context: Context, error) -> None:
    """
    The code in this event is executed every time a normal valid command catches an error
    :param context: The normal command that failed executing.
    :param error: The error that has been faced.
    """
    if isinstance(error, CommandOnCooldown):
        minutes, seconds = divmod(error.retry_after, 60)
        hours, minutes = divmod(minutes, 60)
        hours = hours % 24
        embed = Embed(
            title="Hey, please slow down!",
            description=f"You can use this command again in "
                        f"{f'{round(hours)} hours' if round(hours) > 0 else ''} "
                        f"{f'{round(minutes)} minutes' if round(minutes) > 0 else ''} "
                        f"{f'{round(seconds)} seconds' if round(seconds) > 0 else ''}.",
            color=0xE02B2B
        )
        await context.send(embed=embed)
    elif isinstance(error, MissingPermissions):
        embed = Embed(
            title="Error!",
            description="You are missing the permission(s) `" + ", ".join(
                error.missing_permissions) + "` to execute this command!",
            color=0xE02B2B
        )
        await context.send(embed=embed)
    elif isinstance(error, MissingRequiredArgument):
        embed = Embed(
            title="Error!",
            description=str(error).capitalize(),
            # We need to capitalize because the command arguments have no capital letter in the code.
            color=0xE02B2B
        )
        await context.send(embed=embed)
    raise error


def main():
    logger.info('start bot')
    load_commands()
    bot.run(os.getenv('DISCORD_TOKEN'))
