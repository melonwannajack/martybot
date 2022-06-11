from abc import ABC, abstractmethod
import logging
import uuid

import openai
from openai import Completion

from iabots.voice import MySynth
from playsound import playsound

openai.api_key = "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"


class Creator(ABC):
    @abstractmethod
    def factory(self, *args, **kwargs):
        pass

    def operation(self, *args, **kwargs):
        product = self.factory(*args, **kwargs)
        result = f"Creator: The same creator's code has just worked with {product.operation()}"
        return result


ENGINE = {
    'text-davinci-002',
    'text-davinci-001',
    'text-curie-001',
    'davinci',
    'curie'
}

presentations = {
    'en-US': '-- Bot Description --\n'
             '-- language: en-US --\n'
             'Tango is a very clever IA, working for the best in order to help humans become more intelligent. '
             'He answers in a very polite and warm manner.\n'
             '--- Conversation ---\n\n',
    'fr-FR': '-- Description du bot --\n'
             '-- language: fr-FR --\n'
             'Tango est une IA très créative, qui travail pour aider les humains à devenir plus intélligents. '
             'Reponds de manière polie et chalureuse\n'
             '--- Conversation ---\n',
    'es-ES': '-- Descripción del bot --\n'
             '-- language: es-ES --\n\n'
             'Tango es una IA muy creativa. Trabaja para ayudar a los humanos a ser mas inteligentes. '
             'Reponde de manera educada y calurosa\n'
             '--- Conversación ---\n\n',
}


engines_available_list = [
    'text-davinci-002',
    'text-davinci-001',
    'text-curie-001',
    'davinci',
    'curie'
]


class BotConfig:
    __instance = None
    __instances = {}
    _name = 'Doc'
    _lang = 'fr'
    _engine = 'text-davinci-002'

    def __init__(self):
        if BotConfig.__instance is not None:
            raise Exception("Utiliser la méthode get_instance() pour obtenir une instance de l'objet")

    @staticmethod
    def get_instance():
        if BotConfig.__instance is None:
            logging.info("Création du service")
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


class Identity:
    def __init__(self, name: str, lang: str):
        self.thumbprint = uuid.uuid4()
        self.name = name
        self.lang = lang

    def __str__(self):
        return f"{self.name} - {self.lang} - {self.thumbprint}"


def config(self):
    return {
        "engine": self.engine,
        "temperature": 0.9,
        "max_tokens": 255,
        "top_p": 1.0,
        "n": 1,
        "frequency_penalty": 0.5,
        "presence_penalty": 0.0,
    }


class TangoIABot:
    __identity: Identity
    __config = None


class IABot:
    __instance = None

    def __init__(self, engine: str, name: str, preferred_language: str):
        self.__thumbprint = uuid.uuid4()
        self.engine = engine
        self.name = name
        self.preferred_language = preferred_language
        self.history = presentations[self.preferred_language]
        self.short_term_memory = 1024
        self.bot_voice = MySynth(self.preferred_language)

    @staticmethod
    def create(engine: str, name: str, preferred_language: str) -> "IABot":
        if IABot.__instance is None:
            IABot.__instance = IABot(engine, name, preferred_language)
            return IABot.__instance

        else:
            logging.info(f'An instance {IABot.__instance.name} | {IABot.__instance.engine} | {IABot.__instance.preferred_language}')
            return IABot.__instance

    @staticmethod
    def get_instance() -> "IABot":
        if IABot.__instance is None:
            logging.warning("No instance ! please create one")
        return IABot.__instance

    def introduce_me(self):
        logging.info(f'-- IA Assistant == { self.name } / {self.preferred_language} --')
        logging.info(f'-- based on { self.engine } --')
        logging.info(f'-- more about: { self.history} ')

    def config(self):
        return {
            "engine": self.engine,
            "temperature": 0.9,
            "max_tokens": 255,
            "top_p": 1.0,
            "n": 1,
            "frequency_penalty": 0.5,
            "presence_penalty": 0.0,
        }

    def set_background(self, raw_background: str):
        self.history = raw_background

    def prompt_answer(self, _answer):
        print(f"{self.name}: {_answer}")

    def listen_user(self, _input: str, speaker_name='unknown', with_voice=False) -> (str, object):
        prompt = self.history + \
             f"{speaker_name}:{_input}" + '\n' + self.name + ':'
        max_chars_to_send = min(self.short_term_memory, len(prompt))
        prompt = prompt[-1 * max_chars_to_send:]
        input_dict = {'prompt': prompt, **self.config(), "stop": [f"\n{speaker_name}:"]}
        completion = Completion.create(**input_dict)

        bot_says = completion.choices[0].text
        self.prompt_answer(bot_says)
        audio = None
        if with_voice:
            audio = self.says(bot_says)
        self.history = prompt + bot_says + '\n'

        return bot_says, audio

    def update_history(self, more_text: str):
        _aux = self.history + more_text + '̀\n'
        max_to_send = min(1000, len(_aux))
        self.history = _aux[-1*max_to_send:]
        self.history = self.history.replace('`', '')

    def listen(self, _user_name):
        _conversation = True
        while _conversation:
            _user_input = input(_user_name + ": ")
            if _user_input == 'bye':
                break
            _answer = self.listen_user(_user_input, _user_name)
            self.update_history(_answer[0])

        print(self.history)

    def says(self, _input: str) -> bytes:
        response = self.bot_voice.synth(_input)
        # The response's audio_content is binary.
        with open("output.mp3", "wb") as out:
            # Write the response to the output file.
            out.write(response.audio_content)
        playsound("output.mp3")
        return response.audio_content


if __name__ == '__main__':

    user_name = 'Adrián'
    bot_name = 'Tango'

    try:
        bot = IABot.create('text-davinci-002', bot_name, preferred_language='fr-FR')

        bot.introduce_me()

        opening_message = input(user_name + ': ')
        first_answer = bot.listen_user(opening_message, user_name)
        bot.listen(user_name)

        print("End conversation")

    except Exception as e:
        print(e)
        exit()
