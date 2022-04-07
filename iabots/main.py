## This script is used as exemple for a IA bot.
import openai
from openai import Completion
openai.api_key = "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"

def config(engine, stop_words):
    return {
        "engine": engine,
        "temperature": 0.9,
        "max_tokens": 25,
        "top_p": 1.0,
        "n": 1,
        "frequency_penalty": 0.5,
        "presence_penalty": 0.0,
        "stop": stop_words,
    }


if __name__ == '__main__':
    iaConfig = config('davinci', ['\n'])
    prompt = 'What is the meaning of life? \n'
    input = {'prompt': prompt, **iaConfig}
    completion = Completion.create(**input)

    bot_says = completion.choices[0].text
    print(bot_says)
