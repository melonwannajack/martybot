## This scripts is written in python3, is composed by a simple main function that
## checks if a file exists in the local directory.
import uuid

import openai
from openai import Completion

from iabots.voice import MySynth
from playsound import playsound

openai.api_key = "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"

ENGINE = {
    'text-davinci-002',
    'text-davinci-001',
    'text-curie-001',
    'davinci',
    'curie'
}

presentations = {
    'en-US': 'Tango is a very clever IA, working for the best in order to help humans become more intelligent. '
             'He answers in a very polite and warm manner.\n\n',
    'fr-FR': 'Tango est une IA très créative, qui travail pour aider les humains à devenir plus intélligents. Reponds'
             'de manière polie et chalureuse',
    'es-ES': 'Tango es una IA muy creativa. Trabaja para ayudar a los humanos a ser mas inteligentes. '
             'Reponde de manera educada y calurosa'

}



class IABot:
    def __init__(self, engine: str, name: str, preferred_language: str):
        self.__thumbprint = uuid.uuid4()
        self.engine = engine
        self.name = name
        self.preferred_language = preferred_language
        self.history = presentations[self.preferred_language]
        self.short_term_memory = 1024
        self.bot_voice = MySynth(self.preferred_language)

    def presentation(self):
        print(f'-- IA Assistant == { self.name } / {self.preferred_language} --')
        print(f'-- based on { self.engine } --')
        print(f'-- more about: { self.history} ')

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

    def listen_user(self, _input: str, speaker_name='unknown') -> str:
        prompt = self.history + \
             f"{speaker_name}:{_input}" + '\n' + self.name + ':'
        max_chars_to_send = min(self.short_term_memory, len(prompt))
        prompt = prompt[-1 * max_chars_to_send:]
        input_dict = {'prompt': prompt, **self.config(), "stop": [f"\n{speaker_name}:"]}
        completion = Completion.create(**input_dict)

        bot_says = completion.choices[0].text
        self.prompt_answer(bot_says)
        self.says(bot_says)
        self.history = prompt + bot_says + '\n'

        return bot_says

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
            self.update_history(_answer)

        print(self.history)

    def says(self, _input: str):
        response = self.bot_voice.synth(_input)
        # The response's audio_content is binary.
        with open("output.mp3", "wb") as out:
            # Write the response to the output file.
            out.write(response.audio_content)
        playsound("/home/adrian/eureka/martybot/iabots/output.mp3")



if __name__ == '__main__':

    user_name = 'Adrián'
    bot_name = 'Tango'

    try:
        bot = IABot('text-davinci-002', bot_name, preferred_language='fr-FR')
        bot.presentation()
        # opening_message = f"Hey { bot_name }, how are you today? Tell me a funny joke!"
        opening_message = input(user_name + ': ')
        first_answer = bot.listen_user(opening_message, user_name)
        bot.listen(user_name)

        print("End conversation")

    except Exception as e:
        print(e)
        exit()
