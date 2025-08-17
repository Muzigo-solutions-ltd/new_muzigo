from app.config import settings

class SmsSender:
    def send(self, to: str, text: str):
        raise NotImplementedError

class ConsoleSmsSender(SmsSender):
    def send(self, to: str, text: str):
        print(f"[SMS] to={to} text={text}")


def get_sms_sender() -> SmsSender:
    return ConsoleSmsSender() 