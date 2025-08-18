from typing import List
import smtplib
from email.mime.text import MIMEText
from app.config import settings
import httpx

class EmailSender:
	def send(self, to: List[str], subject: str, html: str):
		raise NotImplementedError

class SmtpEmailSender(EmailSender):
	def send(self, to: List[str], subject: str, html: str):
		msg = MIMEText(html, 'html')
		msg['Subject'] = subject
		msg['From'] = settings.EMAIL_FROM
		msg['To'] = ", ".join(to)
		s = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
		try:
			if settings.SMTP_USE_TLS:
				s.starttls()
			if settings.SMTP_USER and settings.SMTP_PASSWORD:
				s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
			s.sendmail(settings.EMAIL_FROM, to, msg.as_string())
		finally:
			s.quit()

class SendGridEmailSender(EmailSender):
	def send(self, to: List[str], subject: str, html: str):
		if not settings.SENDGRID_API_KEY:
			raise RuntimeError("SENDGRID_API_KEY not configured")
		payload = {
			"personalizations": [{"to": [{"email": addr} for addr in to]}],
			"from": {"email": settings.EMAIL_FROM},
			"subject": subject,
			"content": [{"type": "text/html", "value": html}],
		}
		headers = {"Authorization": f"Bearer {settings.SENDGRID_API_KEY}", "Content-Type": "application/json"}
		httpx.post("https://api.sendgrid.com/v3/mail/send", json=payload, headers=headers, timeout=10)

class ConsoleEmailSender(EmailSender):
	def send(self, to: List[str], subject: str, html: str):
		print(f"[EMAIL] to={to} subject={subject} html={html}")


def get_email_sender() -> EmailSender:
	provider = (settings.EMAIL_PROVIDER or 'console').lower()
	if provider == 'smtp':
		return SmtpEmailSender()
	if provider == 'sendgrid':
		return SendGridEmailSender()
	return ConsoleEmailSender()