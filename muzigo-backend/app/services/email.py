from typing import List
import smtplib
from email.mime.text import MIMEText
from app.config import settings

class EmailSender:
    def send(self, to: List[str], subject: str, html: str):
        raise NotImplementedError

class SmtpEmailSender(EmailSender):
    def send(self, to: List[str], subject: str, html: str):
        msg = MIMEText(html, 'html')
        msg['Subject'] = subject
        msg['From'] = settings.EMAIL_FROM
        msg['To'] = ", ".join(to)
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as s:
            s.sendmail(settings.EMAIL_FROM, to, msg.as_string())

class ConsoleEmailSender(EmailSender):
    def send(self, to: List[str], subject: str, html: str):
        print(f"[EMAIL] to={to} subject={subject} html={html}")


def get_email_sender() -> EmailSender:
    if settings.EMAIL_PROVIDER == 'smtp':
        return SmtpEmailSender()
    return ConsoleEmailSender() 