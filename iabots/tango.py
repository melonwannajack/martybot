import openai
from openai import Completion


class Tango:

    """ This class handle interactions with GPT3.
    It can:
        - Create a bot entity with parameters given by user.
    """
    __instance = None
    __openai_token = None

    def __init__(self):
        if Tango.__instance is not None:
                raise Exception("Utiliser la méthode get_instance() pour obtenir une instance de l'objet")
        pass

    @staticmethod
    def _create() -> 'Tango':
        """ Used as entrypoint for bots factory creation
        """
        return Tango()

    @staticmethod
    def get_instance() -> 'Tango':
        if Tango.__instance:
            return Tango.__instance
        Tango.__instance = Tango._create()
        return Tango.__instance


class Talk:
    _line_separation = '̀\n'

    def __init__(self, speaker):
        self.speaker = speaker
        self.dialog = []
        self.speech_tags = []

    def update(self, speaks: str, message: str):
        self.dialog.append(f'{{"{speaks}": "{message}"}}')


class TangoBot:
    _openai_config = None
    _talks = {}
    _token = None
    bot_name = 'Tango'

    @staticmethod
    def basic_config():
        return {
            "engine": "davinci",
            "temperature": 0.9,
            "max_tokens": 255,
            "top_p": 1.0,
            "n": 1,
            "frequency_penalty": 0.5,
            "presence_penalty": 0.0,
        }

    @staticmethod
    def _get_token():
        return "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"

    def token(self) -> str:
        if not self._token:
            self._token = TangoBot._get_token()
        return self._token

    def __init__(self):
        self._token = self.token()
        openai.api_key = self._token

    def _get_talk_with(self, user: str) -> Talk:
        return self._talks.get(user, Talk(user))

    @staticmethod
    def context():
        return """
CONTEXT: Following messages are an extract from a chatbot conversation between Tango and an user.
CONVERSATION:\n"""

    def _prompt_talk(self, _talk, next_speaker) -> str:
        print(f'{ self.context() } {Talk._line_separation.join(_talk.dialog)}\n{{"{next_speaker}": "')
        print('-'*60)
        return f'{ self.context() } {Talk._line_separation.join(_talk.dialog)}\n{{"{next_speaker}": "'


    @staticmethod
    def _choose_completion(completion: Completion) -> str:
        return completion.choices[0].text

    def answer(self, speaker: str = 'unknown', says: str = '') -> str:
        talk = self._get_talk_with(speaker)
        talk.update(speaker, says)
        config = TangoBot.basic_config()

        print(config)
        input_dict = {
            'prompt': self._prompt_talk(talk, self.bot_name),
            **config,
            "stop": [f"{speaker}:", '\"}', '\"']
        }
        completion = Completion.create(**input_dict)
        answer = TangoBot._choose_completion(completion)

        talk.update(self.bot_name, answer)
        self._talks[speaker] = talk
        return answer


if __name__ == '__main__':
    tango_factory = Tango.get_instance()

    bot1 = TangoBot()

    bots_response = bot1.answer(speaker='Adrian',  says='Hey buddy')
    print(f'Bots answer is : \n{"-"*60}\n{bots_response}\n{"-"*60}')

    talk = bot1._get_talk_with('Adrian')
    bot1._prompt_talk(talk, talk.speaker)

    while True:
        new_sentence = input()
        bots_response = bot1.answer(speaker=talk.speaker,  says=new_sentence)
        print(f'Bots answer is : \n{"-"*60}\n{bots_response}\n{"-"*60}')















