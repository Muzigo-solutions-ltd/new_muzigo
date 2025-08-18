from pydantic import BaseSettings
from typing import List

class Settings(BaseSettings):
	DATABASE_URL: str
	REDIS_URL: str
	SECRET_KEY: str
	ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
	REFRESH_TOKEN_EXPIRE_DAYS: int = 14
	MIN_BID_DECREMENT: float = 100.0
	MIN_BID_PERCENT: float = 0.005
	MIN_ALLOWED_BID: float = 1000.0
	WEASYPRINT_BASE_URL: str = "http://localhost:8000"

	# Auth & security
	JWT_ALGORITHM: str = "HS256"
	COOKIE_DOMAIN: str | None = None
	CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:8080"]
	USE_COOKIES: bool = True

	# Email
	SMTP_HOST: str = "mailhog"
	SMTP_PORT: int = 1025
	SMTP_USER: str | None = None
	SMTP_PASSWORD: str | None = None
	SMTP_USE_TLS: bool = False
	EMAIL_FROM: str = "no-reply@muzigo.test"
	EMAIL_PROVIDER: str = "smtp"  # smtp|sendgrid|console
	SENDGRID_API_KEY: str | None = None

	# SMS
	SMS_PROVIDER: str = "console"  # console|twilio|termii
	SMS_FROM: str = "Muzigo"
	TWILIO_ACCOUNT_SID: str | None = None
	TWILIO_AUTH_TOKEN: str | None = None
	TWILIO_FROM: str | None = None
	TERMII_API_KEY: str | None = None
	TERMII_SENDER_ID: str | None = None
	TERMII_BASE_URL: str = "https://api.ng.termii.com"  # can switch to regional base if needed

	# KYC/Face match
	KYC_SIM_URL: str = "http://kyc-sim:5001"
	FACE_MATCH_THRESHOLD: float = 0.75

	class Config:
		env_file = ".env"

settings = Settings()
