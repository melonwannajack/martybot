""""
Copyright © Krypton 2021 - https://github.com/kkrypt0nn (https://krypt0n.co.uk)
Description:
This is a template to create your own discord bot in python.

Version: 4.1
"""
import asyncio
import json
import os
from random import random

import sys
import disnake
from disnake.ext import commands
from disnake.ext.commands import Context
from iabots.script import Conversation, get_bot
from helpers import checks

import os
import openai

openai.api_key = os.getenv('OPENIA_API_KEY')

# Only if you want to use variables that are in the config.json file.
if not os.path.isfile("config.json"):
    sys.exit("'config.json' not found! Please add it and try again.")
else:
    with open("config.json") as file:
        config = json.load(file)


class Template(commands.Cog, name="template-normal"):
    def __init__(self, bot):
        self.bot = bot
        self.IABot = get_bot('Doc')
        self.engine = 'curie'
        self.conversation = Conversation(self.IABot, 'Marty', engine=self.engine)

    @commands.command(
        name="engine",
        description="This command shows the short-term of this conversation. Only owner.",
    )
    @checks.is_owner()
    @checks.not_blacklisted()
    async def engine(self, context: Context, *, engine: str) -> None:
        """
        This command changes the nickname of the bot.
        :param context: The context in which the command has been executed.
        """
        if engine:
            self.conversation.engine = engine
        activity = disnake.Game(name=f"{self.conversation.bot.name} {self.conversation.engine}")
        await context.bot.change_presence(activity=activity, status=disnake.Status.online)
        embed = disnake.Embed(
            title=f"🧠 New engine: {self.conversation.engine}",
            description=f"_{self.IABot.name}_ is powered now by **{self.conversation.engine}** AI Engine.",
            color=0x9C84EF
        )
        await context.send(f"🤖 bip, bip", embed=embed)

    @commands.command(
        name="bot",
        description="This command changes the bot personality!",
    )
    @checks.is_owner()
    @checks.not_blacklisted()
    async def bot(self, context: Context, persona) -> None:
        """
        This command changes the nickname of the bot.
        :param context: The context in which the command has been executed.
        """
        if persona:
            self.IABot = get_bot(persona)
            self.conversation.set_bot(self.IABot)

        embed = disnake.Embed(
            title=f"🧠 New personality: {self.conversation.engine}",
            description=f"_{self.IABot.name}_ is powered now by **{self.conversation.engine}** AI Engine.",
            color=0x9C84EF
        )
        await context.send(f"🤖 bip, bip", embed=embed)
        await self.ia(context)

    @commands.command(
        name="print",
        description="This command shows the short-term of this conversation. Only owner.",
    )
    @checks.is_owner()
    @checks.not_blacklisted()
    async def print(self, context: Context) -> None:
        """
        This command changes the nickname of the bot.
        :param context: The context in which the command has been executed.
        """
        embed = disnake.Embed(
            description="History of chat with Bot.",
            color=0x9C84EF
        )
        embed.add_field(
            name="Conversation",
            value=self.conversation.history[-1020:],
            inline=True
        )
        await context.send(embed=embed)

    @commands.command(
        name="forget",
        description="This command changes the nickname of the bot.",
    )
    @checks.not_blacklisted()
    async def forget(self, context: Context) -> None:
        """
        This command changes the nickname of the bot.
        :param context: The context in which the command has been executed.
        """
        embed = disnake.Embed(
            title="🧠 Restart short term memory",
            description="😵 The bots forgot last conversations.",
            color=0x9C84EF
        )
        self.conversation = Conversation(self.IABot, 'Marty')
        await context.send(f"🤖 bip, bip", embed=embed)

    @commands.command(
        name="nickname",
        description="This command changes the nickname of the bot.",
    )
    @checks.not_blacklisted()
    async def nickname(self, context: Context, *, input_text: str) -> None:
        """
        This command changes the nickname of the bot.
        :param context: The context in which the command has been executed.
        """
        await context.me.edit(nick=input_text)
        await context.send(f"{context.message.author.mention}'s nickname has been changed to {input_text}.")

    @commands.command(
        name="ia",
        description="Gives iabot info.",
    )
    @checks.not_blacklisted()
    async def ia(self, context: Context) -> None:
        activity = disnake.Game(name=f"{self.conversation.bot.name}. ({self.conversation.engine})")
        await self.bot.change_presence(activity=activity, status=disnake.Status.online)
        embed = disnake.Embed(
            title=f"🧠 Info about _{self.IABot.name}_",
            description=f"{self.IABot.botonality}",
        )

        embed.set_image(url=self.IABot.image_url)
        embed.set_footer(text=f'🤖 {self.IABot.name} is powered by {self.conversation.engine} AI Engine')
        await context.send(f"🤖 bip, bip", embed=embed)

    @commands.command(
        name="doc",
        description="This is a testing command that does nothing.",
    )
    @checks.not_blacklisted()
    async def doc(self, context: Context, *, input_text: str) -> None:
        """
        This is a testing command that does nothing.
        :param context: The context in which the command has been executed.
        """
        await asyncio.sleep(0.5)
        async with context.channel.typing():
            ia_says = self.conversation.user_say(input_text)
            await context.send(ia_says)

        # gets a random number between 0 and 1
        reaction = self.conversation.message_reaction(input_text)
        if reaction:
            await context.message.add_reaction(reaction)

# And then we finally add the cog to the bot so that it can load, unload, reload and use it's content.
def setup(bot):
    bot.add_cog(Template(bot))
