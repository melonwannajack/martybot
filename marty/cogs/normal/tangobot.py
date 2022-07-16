import asyncio
import os

import openai
from disnake import FFmpegPCMAudio, SelectOption, MessageInteraction, Embed
from disnake.ext import commands
from disnake.ext.commands import Context, BotBase
from disnake.ui import View, Select

import marty.cogs.voice as voice
from marty.helpers import checks
from marty.helpers.config import get_config
from marty.helpers.melogger import get_logger
from marty.iabots.customAi import BotConfig, IABot

openai.api_key = os.getenv('OPENAI_API_KEY')

config = get_config()
logger = get_logger('tangobot')


class EngineSelector(Select):
    def __init__(self):
        options = [
            SelectOption(
                label="Da Vinci (2)",
                value="text-davinci-002",
                description="Most capable GPT-3 model.",
                emoji='🥇'
            ),
            SelectOption(
                label="Da Vinci (1)",
                value="text-davinci-001",
                description="Precedent davinci GPT-3 version",
                emoji="🥈"
            ),
            SelectOption(
                label="Curie",
                value="text-curie-001",
                description="Very capable, but faster and lower cost than Davinci.",
                emoji="🥉"
            ),
            SelectOption(
                label="Code - Cushman",
                value="code-cushman-001",
                description="Almost as capable as Davinci Codex, but slightly faster.",
                emoji="🤹"
            ),
            SelectOption(
                label="Davinci",
                value="davinci",
                description="A l'époque, il était le meilleur",
                emoji="👴"
            ),
        ]

        super().__init__(
            placeholder="Chose the personality",
            min_values=1,
            max_values=1,
            options=options
        )
        self.db = BotConfig.get_instance()

    async def callback(self, interaction: MessageInteraction):
        user_choice = self.values[0]
        result_embed = Embed(color=0x9C84EF)
        result_embed.set_author(name=interaction.author.display_name, icon_url=interaction.author.avatar.url)
        result_embed.description = f"** Using: **  {user_choice}."

        result_embed.colour = 0xE02B2B
        await interaction.response.defer()
        # await interaction.edit_original_message(embed=result_embed, content=user_choice, view=None)
        self.db.name(user_choice)

        await interaction.message.add_reaction('👍')


class LanguageSelector(Select):
    def __init__(self):
        options = [
            SelectOption(
                label="Francais",
                value="fr-FR",
                description="Francais",
                emoji='🇫🇷'
            ),
            SelectOption(
                label="Español",
                value="es-ES",
                description="Precedent davinci GPT-3 version",
                emoji="🇪🇸"
            ),
            SelectOption(
                label="English",
                value="en-US",
                description="English",
                emoji="🇬🇧"
            )
        ]

        super().__init__(
            placeholder="Language",
            min_values=1,
            max_values=1,
            options=options
        )
        self.db = BotConfig.get_instance()

    async def callback(self, interaction: MessageInteraction):
        user_choice = self.values[0]
        result_embed = Embed(color=0x9C84EF)
        result_embed.set_author(name=interaction.author.display_name, icon_url=interaction.author.avatar.url)
        result_embed.description = f"** Using: **  {user_choice}."

        result_embed.colour = 0xE02B2B
        await interaction.response.defer()
        # await interaction.edit_original_message(embed=result_embed, content=user_choice, view=None)
        self.db.lang(user_choice)
        await interaction.message.add_reaction('👍')


async def ensure_voice(context: Context):
    if context.voice_client is None:
        if context.author.voice:
            logger.info('Connecting to channel')
            await context.author.voice.channel.connect()
        else:
            await context.send("You are not connected to a voice channel.")
            raise commands.CommandError("Author not connected to a voice channel.")
    elif context.voice_client.is_playing():
        context.voice_client.stop()


class TangoBot(commands.Cog, name="tango"):
    def __init__(self, bot):
        self.bot = bot
        self.voice_states = {}
        self.bot_config = BotConfig().get_instance()
        self.iabot = IABot.create(engine=self.bot_config.engine(),
                                  name=self.bot_config.name(),
                                  preferred_language=self.bot_config.lang()
                                  )

    @commands.command(
        name="language",
        description="This command shows the short-term of this conversation. Only owner.",
    )
    @checks.is_owner()
    @checks.not_blacklisted()
    async def select_language(self, context: Context) -> None:
        """
        This command changes the nickname of the bot.
        """
        view = View()
        view.add_item(item=LanguageSelector())
        await context.send("Chose your bot!", view=view)

    @commands.command(
        name="engine",
        description="This command shows the short-term of this conversation. Only owner.",
    )
    @checks.is_owner()
    @checks.not_blacklisted()
    async def engine(self, context: Context) -> None:
        """
        This command changes the nickname of the bot.
        """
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

    def get_voice_state(self, ctx: commands.Context) -> voice.VoiceState:
        """Returns or creates voice.VoiceState for the guild defined in the passed ctx"""
        state = self.voice_states.get(ctx.guild.id)
        if not state or not state.exists:
            state = voice.VoiceState(self.bot, ctx)
            self.voice_states[ctx.guild.id] = state
        return state

    @commands.command(
        name="tango",
        alias=["t"],
        description="This is a testing command that does nothing.",
    )
    @checks.not_blacklisted()
    async def doc(self, context: Context, *, input_text: str) -> None:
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
