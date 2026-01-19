import os
import logging
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from dotenv import load_dotenv
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Notifications")
conf = ConnectionConfig(
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", ""),
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", ""),
    MAIL_FROM = os.getenv("MAIL_FROM", "noreply@eventsystem.com"),
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587)),
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com"),
    MAIL_FROM_NAME = os.getenv("MAIL_FROM_NAME", "Event System"),
    MAIL_STARTTLS = True,
    MAIL_SSL_TLS = False,
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True
)
async def send_simple_notification(user_email: str, subject: str, body: str):
\
\
\
    print(f"\n[NOTIFICATION SENT TO {user_email}]")
    print(f"Subject: {subject}")
    print(f"Message: {body}\n")
    if os.getenv("MAIL_USERNAME") and os.getenv("MAIL_PASSWORD"):
        message = MessageSchema(
            subject=subject,
            recipients=[user_email],
            body=body,
            subtype=MessageType.plain
        )
        fm = FastMail(conf)
        try:
            await fm.send_message(message)
            logger.info(f"Email successfully sent to {user_email}")
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
    else:
        logger.warning(f"SMTP Credentials missing. Notification logged to console only.")
async def send_sms_simulation(phone: str, message: str):
\
\
    print(f"\n[SMS SENT TO {phone}]")
    print(f"Message: {message}\n")
    logger.info(f"SMS simulation completed for {phone}")
