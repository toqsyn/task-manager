import httpx
from celery import shared_task
from env import settings


@shared_task(name="send_telegram_message")
def send_telegram_message(chat_id: str, text: str) -> str:
    """
    Sends a message to a Telegram user via Bot API.
    """
    url = f"{settings.TELEGRAM_API_URL}/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}

    try:
        response = httpx.post(url, json=payload, timeout=10.0)
        response.raise_for_status()
        return f"Message sent to {chat_id}"
    except Exception as e:
        raise Exception(f"Failed to send Telegram message: {str(e)}")
