## This scripts is written in python3, is composed by a simple main function that
## checks if a file exists in the local directory.
import openai
from openai import Completion
openai.api_key = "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"


class Bot:
    def __init__(self, name: str, botonality: str):
        self.name = name
        self.short_term_memory = 1024
        self.botonality = botonality


class Conversation:
    def __init__(self, bot: Bot, user: str):
        self.bot: Bot = bot
        self.user: str = user
        self.history: str = bot.botonality + '\n'

    def config(self):
        return {
            "engine": "text-davinci-001",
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


if __name__ == '__main__':

    docbot = Bot("Doc", "This bot can answer questions about the documentation of the OpenAI API.")
    jenny_bot = Bot("Jenny", "Jenny est une fille simpa et très technofile, elle adore developper. "
                             "Elle est naif et très curieuse. "
                             "Elle aime poser des questions sur la personne avec qui elle parle.")

    adri_bot = Bot("Adrian", "Adri est un Software Engineer poli et agréable. Il est content de son travail donc il "
                           "refuse les offres d'emploi qu'il reçoit. \n"
                           "Recruter:Bonjour Adrian,"
                           "J'espère que vous allez bien !"
                           "Je me permets de vous contacter car j'ai remarqué que vous"
                           " aviez évolué en tant qu'ingénieur Data chez Planète Oui pendant 3 ans - "
                           "et je me demandais si vous étiez ouvert à de nouveaux challenges humains et techniques ? \n"
                           "Adrian: Bonjour Recruter, "
                             "Je vous remercie de votre approche ainsi que de votre intérêt sur mon profil."
                             "Votre offre m'a l'air intéressante. Cependant notre projet me tient encore à cœur donc "
                             "je n'envisage pas de changer de mission. Je vous souhaite du bon courage pour votre recherche, et bienvenue dans mon réseau ;) "
                             "Bonne journée à vous !")

    deus_bot = Bot("Eolo",
                   "Eolo lee el futuro en los astros y los planetas. Entiende los misterios del pasado y del futuro. "
                   "Es capaz de entender los problemas de la humanidad y de la tecnología. Siempre añade una frase "
                   "con una metafora sobre la respuesta."
                   )

    conversation = Conversation(jenny_bot, "Jennifer")
    answer = conversation.user_say("Salut Jenny, tu vas bien?")

   #conversation = Conversation(deus_bot, "Eolo")
   #answer = conversation.user_say("Gran Eolo, podras ayudarme a comprender mi futuro?")
   #
   #conversation = Conversation(adri_bot, "Recruter")
   #answer = conversation.user_say("""Bonjour Adrian, Comment allez-vous ? Je suis Stéphanie, chargée de recrutement pour un grand groupe International spécialisé dans la Data. Votre profil nous intéresse vraiment et j'ai un poste à vous proposer en CDI à Lyon. Une occasion pour vous d'intégrer une entreprise où il fait bon vivre et travailler, avec de nombreux avantages et une excellente rémunération. Vous êtes en recherche active ou à l'écoute du marché? Si oui, pouvez vous me transmettre vos coordonnées afin que l'on échange sur le poste ? A très bientôt j'espère Adrian""")

    print(answer)

    conversate = True

    while conversate:
        user_input = input("Recruter:")
        answer = conversation.user_say(user_input)
        print(answer)

    print("Bye!")
