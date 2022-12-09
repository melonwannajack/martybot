from disnake import SelectOption, MessageInteraction, Embed
from disnake.ui import Select

from marty.helpers.melogger import get_logger
from marty.iabots.customAi import BotConfig

logger = get_logger('selectors')


class EngineSelector(Select):
    def __init__(self):
        options = [
            SelectOption(
                label="Da Vinci (2)",
                value="text-davinci-003",
                description="Most capable GPT-3 model.",
                emoji='🥇🥇🥇'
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
        logger.debug(f'new engine selected: {user_choice}')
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
