import smtplib
from email.message import EmailMessage
from config import Config
from database import execute_write, query_one


def create_notification(user_id, title, message, notif_type="system", related_id=None):
    notif_id = execute_write(
        """
        INSERT INTO notifications (user_id, title, message, type, related_id)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (user_id, title, message, notif_type, related_id),
    )

    if Config.SMTP_ENABLED and Config.SMTP_USER and Config.SMTP_PASSWORD:
        try:
            user = query_one("SELECT email FROM users WHERE user_id = %s", (user_id,))
            if user and user.get("email"):
                _send_email(user["email"], f"[UnityGig] {title}", message)
        except Exception:
            # Never fail a core transaction if optional SMTP delivery fails
            pass

    return notif_id


def _send_email(to_email, subject, body):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = Config.SMTP_FROM
    msg["To"] = to_email
    msg.set_content(body)

    with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT, timeout=5) as server:
        server.starttls()
        server.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
        server.send_message(msg)
