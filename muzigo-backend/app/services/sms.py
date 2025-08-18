from app.config import settings
import httpx

class SmsSender:
    def send(self, to: str, text: str):
        raise NotImplementedError

class ConsoleSmsSender(SmsSender):
    def send(self, to: str, text: str):
        print(f"[SMS] to={to} text={text}")

class TwilioSmsSender(SmsSender):
    def send(self, to: str, text: str):
        if not (settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and (settings.TWILIO_FROM or settings.SMS_FROM)):
            raise RuntimeError("Twilio not configured")
        account = settings.TWILIO_ACCOUNT_SID
        auth = (settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        from_num = settings.TWILIO_FROM or settings.SMS_FROM
        url = f"https://api.twilio.com/2010-04-01/Accounts/{account}/Messages.json"
        httpx.post(url, data={"From": from_num, "To": to, "Body": text}, auth=auth, timeout=10)

class TermiiSmsSender(SmsSender):
    def send(self, to: str, text: str):
        if not (settings.TERMII_API_KEY and settings.TERMII_SENDER_ID):
            raise RuntimeError("Termii not configured")
        url = f"{settings.TERMII_BASE_URL}/api/sms/send"
        payload = {"to": to, "from": settings.TERMII_SENDER_ID, "sms": text, "type": "plain", "channel": "generic", "api_key": settings.TERMII_API_KEY}
        httpx.post(url, json=payload, timeout=10)


def get_sms_sender() -> SmsSender:
    provider = (settings.SMS_PROVIDER or 'console').lower()
    if provider == 'twilio':
        return TwilioSmsSender()
    if provider == 'termii':
        return TermiiSmsSender()
    return ConsoleSmsSender() 