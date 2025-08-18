from celery import shared_task
from app.services.email import get_email_sender
from app.services.sms import get_sms_sender

@shared_task(name="send_email_verification")
def send_email_verification(email: str, link: str):
	sender = get_email_sender()
	sender.send([email], "Verify your Muzigo account", f"<p>Please verify your account:</p><p><a href='{link}'>Verify</a></p>")

@shared_task(name="send_sms_otp")
def send_sms_otp(phone: str, code: str):
	sender = get_sms_sender()
	sender.send(phone, f"Your Muzigo OTP is {code}")

@shared_task(name="admin_send_email")
def admin_send_email(recipients: list[str], subject: str, html: str):
	sender = get_email_sender()
	sender.send(recipients, subject, html)

@shared_task(name="admin_send_sms")
def admin_send_sms(phone_numbers: list[str], text: str):
	sender = get_sms_sender()
	for p in phone_numbers:
		sender.send(p, text) 