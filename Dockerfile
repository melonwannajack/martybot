FROM python:3.9

# RUN apk add --no-cache linux-headers g++ pkgconfig

# RUN pip install --upgrade pip

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . .

ENTRYPOINT ["python", "bot.py"]
