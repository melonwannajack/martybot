FROM python:3.9

RUN apt update
RUN apt install ffmpeg -y
# RUN pip install --upgrade pip

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

WORKDIR app
COPY . .

ENV LOG_LEVEL=debug
ENTRYPOINT ["python", "bot.py"]
