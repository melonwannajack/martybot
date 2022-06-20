from google.cloud.texttospeech_v1beta1 import TextToSpeechClient, VoiceSelectionParams, SsmlVoiceGender, AudioConfig, AudioEncoding, SynthesisInput
from playsound import playsound
from time import sleep


def get_voice(language_code: str, gender: SsmlVoiceGender):
    return {"language_code": language_code,
            "name": f"{language_code}-WaveNet-B",
            "ssml_gender": gender}


class MySynth:
    def __init__(self,
                 preferred_language='en-US',
                 gender: SsmlVoiceGender = SsmlVoiceGender.MALE):
        self.client = TextToSpeechClient()
        self.preferred_language = preferred_language
        self.gender = gender
        self.voice = VoiceSelectionParams(
            get_voice(self.preferred_language, self.gender)
        )
        self.audio_config = AudioConfig(
            {
                "audio_encoding": AudioEncoding.MP3,
                "pitch": -0.8,
                "speaking_rate": 1.1
            }
        )

    def synth(self, message: str):
        synthesis_input = SynthesisInput({"text": message})
        # Perform the text-to-speech request on the text input with the selected
        # voice parameters and audio file type
        return self.client.synthesize_speech(
            input=synthesis_input,
            voice=self.voice,
            audio_config=self.audio_config
        )


if __name__ == '__main__':

    # Instantiates a client

    # Set the text input to be synthesized
    text = "¿Cómo acordarme también de quién te quiere tanto? "

    my_synth = MySynth('es-ES', SsmlVoiceGender.MALE)
    response = my_synth.synth(text)
    # The response's audio_content is binary.
    with open("output.mp3", "wb") as out:
        # Write the response to the output file.
        out.write(response.audio_content)
        print('Audio content written to file "output.mp3"')
    sleep(1.5)
    playsound("/home/adrian/eureka/martybot/iabots/output.mp3")
