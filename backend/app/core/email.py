import smtplib
from email.message import EmailMessage

from app.config import settings


def send_dataset_inactivity_reminder(recipient: str, dataset_count: int) -> None:
    if not settings.SMTP_HOST or not settings.SMTP_FROM_EMAIL:
        raise RuntimeError("SMTP_HOST and SMTP_FROM_EMAIL must be configured to send email.")

    inactivity_text = (
        "one of your datasets has"
        if dataset_count == 1
        else f"{dataset_count} of your datasets have"
    )
    library_url = f"{settings.FRONTEND_BASE_URL.rstrip('/')}/datasets"
    message = EmailMessage()
    message["Subject"] = "A reminder about your DataForge data"
    message["From"] = settings.SMTP_FROM_EMAIL
    message["To"] = recipient
    message.set_content(
        f"We noticed that {inactivity_text} not been used for 3 days.\n\n"
        "Your data will remain saved if you do nothing. Sign in to DataForge to continue working "
        "with it, or delete it from your Dataset Library if you no longer need it.\n\n"
        f"Open your Dataset Library: {library_url}\n\n"
        "This is an account notification. The email does not include your dataset names or contents."
    )

    if settings.SMTP_USE_SSL:
        with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=30) as smtp:
            _send_message(smtp, message)
    else:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=30) as smtp:
            if settings.SMTP_USE_TLS:
                smtp.starttls()
            _send_message(smtp, message)


def _send_message(smtp: smtplib.SMTP, message: EmailMessage) -> None:
    if settings.SMTP_USERNAME:
        smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD or "")
    smtp.send_message(message)
