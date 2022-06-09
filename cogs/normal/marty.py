import asyncio
import logging
import os
import cogs.voice as voice

import disnake
from disnake.ext import commands
from disnake.ext.commands import Context, BotBase
from disnake import VoiceClient

import openai
import iabots.script
from helpers import checks
from helpers.config import get_config

openai.api_key = os.getenv('OPENIA_API_KEY')

config = get_config()

engines_available_list = [
    'text-davinci-002',
    'text-davinci-001',
    'text-curie-001',
    'davinci',
    'curie'
]


class BotConfig:
    __instance = None
    _name = 'Doc'
    language = 'fr'
    _engine = 'text-davinci-001'

    def __init__(self):
        if BotConfig.__instance is not None:
            raise Exception("Utiliser la méthode get_instance() pour obtenir une instance de l'objet")

    @staticmethod
    def get_instance():
        if BotConfig.__instance is None:
            print("Création du service")
            BotConfig.__instance = BotConfig()
        return BotConfig.__instance

    def engine(self, _engine: str = None) -> str:
        if _engine:
            if _engine in engines_available_list:
                self._engine = _engine
                return self._engine
            logging.warning(f"bad engine input {_engine}. Available options are {engines_available_list}")
        return self._engine

    def name(self, _name: str = None) -> str:
        print(f"Name is {self._name}")
        if _name:
            self._name = _name
        return self._name


class EngineSelector(disnake.ui.Select):
    def __init__(self):
        options = [
            disnake.SelectOption(
                label="Da Vinci (2)",
                value="text-davinci-002",
                description="Most capable GPT-3 model.",
                emoji='🥇'
            ),
            disnake.SelectOption(
                label="Da Vinci (1)",
                value="text-davinci-001",
                description="Precedent davinci GPT-3 version",
                emoji='🥈'
            ),
            disnake.SelectOption(
                label="Curie",
                value="text-curie-001",
                description="Very capable, but faster and lower cost than Davinci.",
                emoji='🥉'
            ),
            disnake.SelectOption(
                label="Code - Cushman",
                value="code-cushman-001",
                description="Almost as capable as Davinci Codex, but slightly faster.",
                emoji='🤹'
            ),
            disnake.SelectOption(
                label="Davinci",
                value="davinci",
                description="A l'époque, il était le meilleur",
                emoji='👴'
            ),
        ]

        super().__init__(
            placeholder="Chose the personality",
            min_values=1,
            max_values=1,
            options=options
        )
        self.db = BotConfig.get_instance()

    async def callback(self, interaction: disnake.MessageInteraction):
        user_choice = self.values[0]
        result_embed = disnake.Embed(color=0x9C84EF)
        result_embed.set_author(name=interaction.author.display_name, icon_url=interaction.author.avatar.url)
        result_embed.description = f"** Using: **  {user_choice}."

        result_embed.colour = 0xE02B2B
        await interaction.response.defer()
        # await interaction.edit_original_message(embed=result_embed, content=user_choice, view=None)
        self.db.name(user_choice)

        await interaction.message.add_reaction('👍')


class Marty(commands.Cog, name="template-normal"):
    def __init__(self, bot):
        self.bot = bot
        self.engine = 'davinci'
        self.voice_states = {}
    @commands.command(
        name="brain",
        description="This command shows the short-term of this conversation. Only owner.",
    )
    @checks.is_owner()
    @checks.not_blacklisted()
    async def engine(self, context: Context) -> None:
        """
        This command changes the nickname of the bot.
        """
        view = disnake.ui.View()
        view.add_item(item=EngineSelector())
        await context.send("Please make your choice", view=view)

    async def ensure_voice(self, ctx: Context):
        if ctx.voice_client is None:
            if ctx.author.voice:
                await ctx.author.voice.channel.connect()
            else:
                await ctx.send("You are not connected to a voice channel.")
                raise commands.CommandError("Author not connected to a voice channel.")
        elif ctx.voice_client.is_playing():
            ctx.voice_client.stop()

    @commands.command(name='_join', invoke_without_subcommand=True)
    async def __join(self, ctx: commands.Context):
        """Joins a voice channel."""
        destination = ctx.author.voice.channel
        if ctx.voice_state.voice:
            await ctx.voice_state.voice.move_to(destination)
            return

        ctx.voice_state.voice = await destination.connect()

    def get_voice_state(self, ctx: commands.Context):
        """Returns or creates voice.VoiceState for the guild defined in the passed ctx"""
        state = self.voice_states.get(ctx.guild.id)
        if not state or not state.exists:
            state = voice.VoiceState(self.bot, ctx)
            self.voice_states[ctx.guild.id] = state
        return state


    @commands.command(
        name="doc",
        alias=["doc,"],
        description="This is a testing command that does nothing.",
    )
    @checks.not_blacklisted()
    async def doc(self, context: Context, *, input_text: str) -> None:
        """
        This is a testing command that does nothing.
        :param context: The context in which the command has been executed.
        """
        await asyncio.sleep(0.5)
        context.voice_state = self.get_voice_state(context)
        bot_config = BotConfig().get_instance()

        iabot = iabots.script.IABot(engine=bot_config.engine(), name=bot_config.name())

        await self.ensure_voice(context)
        async with context.channel.typing():
            await context.send('123')
            client = disnake.Client()
            source = disnake.FFmpegPCMAudio('/home/adrian/eureka/martybot/iabots/output.mp3')
            _voice = VoiceClient(client, context.author.voice.channel)
            _voice.play(
                source, after=lambda e: print(f"Player error: {e}") if e else None
            )


# And then we finally add the cog to the bot so that it can load, unload, reload and use it's content.
def setup(bot: BotBase):
    bot.add_cog(Marty(bot))
