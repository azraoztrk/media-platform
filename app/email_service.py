import os
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv

load_dotenv()


def _send_email(to_email: str, subject: str, body: str) -> None:
    script_url = os.getenv("GOOGLE_APPS_SCRIPT_URL")
    mailer_secret = os.getenv("MAILER_SECRET")

    if not script_url or not mailer_secret:
        raise RuntimeError(
            "GOOGLE_APPS_SCRIPT_URL veya MAILER_SECRET .env dosyasında eksik."
        )

    try:
        response = requests.post(
            script_url,
            json={
                "secret": mailer_secret,
                "to": to_email,
                "subject": subject,
                "body": body,
            },
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
    except requests.RequestException as exc:
        raise RuntimeError("E-posta gönderme servisine ulaşılamadı.") from exc
    except ValueError as exc:
        raise RuntimeError("E-posta servisinden geçersiz yanıt alındı.") from exc

    if not result.get("ok"):
        raise RuntimeError(result.get("error", "E-posta gönderilemedi."))


def send_verification_email(to_email: str, token: str) -> None:
    backend_base_url = os.getenv(
        "BACKEND_BASE_URL",
        "http://127.0.0.1:8000",
    ).rstrip("/")

    query = urlencode({"token": token})
    verification_url = (
        f"{backend_base_url}/api/auth/verify-email?{query}"
    )

    body = (
        "Merhaba,\n\n"
        "NewsTrack hesabını doğrulamak için bu bağlantıyı aç:\n"
        f"{verification_url}\n\n"
        "Bağlantı 24 saat geçerlidir. "
        "Bu kaydı sen yapmadıysan bu e-postayı yok sayabilirsin."
    )

    _send_email(
        to_email,
        "NewsTrack e-posta doğrulaması",
        body,
    )


def send_password_reset_email(to_email: str, token: str) -> None:
    frontend_url = os.getenv(
        "FRONTEND_URL",
        "http://localhost:5173",
    ).rstrip("/")

    query = urlencode({"token": token})
    reset_url = f"{frontend_url}/#reset-password?{query}"

    body = (
        "Merhaba,\n\n"
        "NewsTrack hesabının şifresini yenilemek için bu bağlantıyı aç:\n"
        f"{reset_url}\n\n"
        "Bağlantı 30 dakika geçerlidir. "
        "Bu isteği sen yapmadıysan bu e-postayı yok sayabilirsin."
    )

    _send_email(
        to_email,
        "NewsTrack şifre sıfırlama",
        body,
    )