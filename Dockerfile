FROM python:3.9-slim as builder

RUN apt update && apt install ffmpeg -y

WORKDIR /app
RUN pip install poetry
RUN poetry config virtualenvs.in-project true

COPY pyproject.toml poetry.lock /app/
COPY . /app
RUN poetry install --no-ansi
ENV PYTHONPATH=/app/martybot

ENTRYPOINT ["poetry", "run", "main"]
