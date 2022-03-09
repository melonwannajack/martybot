## This scripts is written in python3, is composed by a simple main function that
## checks if a file exists in the local directory.
from random import random

import openai
from openai import Completion
openai.api_key = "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"


class Bot:
    def __init__(self, name: str, botonality: str, image_url: str):
        self.name = name
        self.short_term_memory = 1024
        self.botonality = botonality
        self.image_url = image_url


class Conversation:
    def __init__(self, bot: Bot, user: str, engine: str = 'davinci'):
        self.bot = None
        self.history = ''
        self.set_bot(bot)
        self.user: str = user
        self.engine = engine

    def set_bot(self, bot: Bot):
        self.bot = bot
        self.history = bot.botonality + '\n'

    def __str__(self):
        return self.history

    def config(self):
        return {
            "engine": self.engine,
            "temperature": 0.9,
            "max_tokens": 255,
            "top_p": 1.0,
            "n": 1,
            "frequency_penalty": 0.5,
            "presence_penalty": 0.0,
            "stop": [f"\n{self.user}:"]
        }

    def update_history(self):
        auxiliar = self.history + answer + '̀\n'
        max_to_send = min(1000, len(auxiliar))
        self.conversation = auxiliar[-1*max_to_send:]

    def user_say(self, user_input: str) -> str:
        prompt = self.history + \
                 f"{self.user}:{user_input}" + '\n' + \
                 self.bot.name + ':'
        max_chars_to_send = min(self.bot.short_term_memory, len(prompt))

        prompt = prompt[-1 * max_chars_to_send:]
        input = {'prompt': prompt, **self.config()}

        completion = Completion.create(**input)
        bot_says = completion.choices[0].text

        self.history = prompt + bot_says + '\n'
        return bot_says

    def message_reaction(self, user_input: str) -> str:
        if user_input == 'hi':
            return '🤔'

# Get text from resources
def get_bot(name: str) -> Bot:
    bot_name = name
    with open(f'iabots/resources/{bot_name}.json', 'r') as f:
        text = f.read()

    with open(f'iabots/resources/{bot_name}.image_url', 'r') as f:
        image_url = f.read()

    return Bot(bot_name, text, image_url)


if __name__ == '__main__':

    user_name = input("What is your name? ")
    bot_name = input("What is the name of the bot? ")

    try:
        bot = get_bot(bot_name)
        conversation = Conversation(bot, user_name)
        opening_message = f"Salut { bot_name }, tu vas bien?"
        answer = conversation.user_say(opening_message)

        conversate = True
        while conversate:
            user_input = input(user_name + ":")
            answer = conversation.user_say(user_input)
        print("Bye!")

    except FileNotFoundError:
        print("The bot name is not valid")
        exit()
    except KeyboardInterrupt:
        print("Bye!")
    except Exception as e:
        print(e)
        exit()
