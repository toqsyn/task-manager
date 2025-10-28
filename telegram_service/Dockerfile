FROM python:3.12-slim

WORKDIR /telegram_service

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app.bot.py"]
