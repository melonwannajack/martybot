import asyncio
import os

import openai
from disnake import FFmpegPCMAudio
from disnake.ext import commands
from disnake.ext.commands import Context, BotBase
from disnake.ui import View

from marty.cogs.voice import VoiceState
from marty.helpers import checks
from marty.helpers.config import get_config
from marty.helpers.melogger import get_logger
from marty.iabots.customAi import BotConfig, IABot
from marty.selectors.EngineSelector import LanguageSelector, EngineSelector

openai.api_key = os.getenv('OPENAI_API_KEY')
config = get_config()
logger = get_logger('tangobot')


class TangoBot(commands.Cog, name="tango"):
    def __init__(self, bot):
        self.bot = bot
        self.voice_states = {}
        self.bot_config = BotConfig().get_instance()
        self.iabot = IABot.create(engine=self.bot_config.engine(),
                                  name=self.bot_config.name(),
                                  preferred_language=self.bot_config.lang()
                                  )

    @commands.command(name="language",
                      description="This command shows the short-term of this conversation. Only owner.")
    @checks.is_owner()
    @checks.not_blacklisted()
    async def select_language(self, context: Context) -> None:
        view = View()
        view.add_item(item=LanguageSelector())
        await context.send("Chose your bot!", view=view)

    @commands.command(name="engine", description="This command shows the short-term of this conversation. Only owner.")
    @checks.is_owner()
    @checks.not_blacklisted()
    async def engine(self, context: Context) -> None:
        view = View()
        view.add_item(item=EngineSelector())
        await context.send("Please make your choice", view=view)

    @commands.command(name='_join', invoke_without_subcommand=True)
    async def __join(self, context: Context):
        """Joins a voice channel."""
        destination = context.author.voice.channel
        if context.voice_state.voice:
            await context.voice_state.voice.move_to(destination)
            return

        context.voice_state.voice = await destination.connect()

    def get_voice_state(self, ctx: commands.Context) -> VoiceState:
        """Returns or creates voice.VoiceState for the guild defined in the passed ctx"""
        state = self.voice_states.get(ctx.guild.id)
        if not state or not state.exists:
            state = VoiceState(self.bot, ctx)
            self.voice_states[ctx.guild.id] = state
        return state

    @commands.command(name="tango", alias=["t"], description="Talks with tango.")
    @checks.not_blacklisted()
    async def tango(self, context: Context, *, input_text: str) -> None:
        """
        This is a testing command that does nothing.
        :param context: The context in which the command has been executed.
        :param input_text: User message to answer
        """
        logger.debug(f'User input: {input_text}')
        await asyncio.sleep(0.5)
        context.voice_state = self.get_voice_state(context)

        iabot = IABot.get_instance()
        async with context.channel.typing():
            text_response, sound_response = iabot.answer_to(input_text, context.author.name, True)

            if sound_response:
                voice_channel = context.author.voice.channel
                if voice_channel:
                    voice_state = self.get_voice_state(context)
                    try:
                        voice_state.voice = await voice_channel.connect()
                    except Exception as e:
                        print(e)
                    print(voice_state)
                    voice_state.voice.play(
                        FFmpegPCMAudio('/tmp/output.mp3'),
                        after=lambda _e: print('done', _e))

            await context.send(text_response)


# And then we finally add the cog to the bot so that it can load, unload, reload and use it's content.
def setup(bot: BotBase):
    bot.add_cog(TangoBot(bot))
