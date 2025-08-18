from pydantic import BaseSettings
from typing import List

class Settings(BaseSettings):
	# Core infra
	# DEV: Use docker-compose defaults
	# PROD: Point to managed services (RDS/Aurora/MySQL, Elasticache/Redis, etc.) via secrets
	DATABASE_URL: str
	REDIS_URL: str
	SECRET_KEY: str  # PROD: set a long random value via secret manager

	# Auth timeouts
	ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
	REFRESH_TOKEN_EXPIRE_DAYS: int = 14

	# Bidding defaults
	MIN_BID_DECREMENT: float = 100.0
	MIN_BID_PERCENT: float = 0.005
	MIN_ALLOWED_BID: float = 1000.0

	# Base URL used in emails for links (dev points to local backend; in prod, set to public frontend URL)
	WEASYPRINT_BASE_URL: str = "http://localhost:8000"  # PROD: set to your public FRONTEND URL (e.g., https://app.muzigo.com)

	# Auth & security
	JWT_ALGORITHM: str = "HS256"
	COOKIE_DOMAIN: str | None = None  # PROD: set your domain (e.g., .muzigo.com) if you need cross-subdomain cookies
	CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:8080"]  # PROD: restrict to your frontend origins
	USE_COOKIES: bool = True

	# Email providers
	# DEV: Use smtp + Mailhog container
	# PROD options:
	#  - SMTP: set SMTP_HOST/PORT/USER/PASSWORD/SMTP_USE_TLS and EMAIL_FROM
	#  - SendGrid: set EMAIL_PROVIDER=sendgrid and SENDGRID_API_KEY, EMAIL_FROM
	SMTP_HOST: str = "mailhog"
	SMTP_PORT: int = 1025
	SMTP_USER: str | None = None
	SMTP_PASSWORD: str | None = None
	SMTP_USE_TLS: bool = False
	EMAIL_FROM: str = "no-reply@muzigo.test"  # PROD: set to a verified sender/domain
	EMAIL_PROVIDER: str = "smtp"  # smtp|sendgrid|console (console prints to logs)
	SENDGRID_API_KEY: str | None = None

	# SMS providers
	# DEV: SMS_PROVIDER=console (logs to stdout)
	# PROD options:
	#  - Twilio: good global coverage; set SMS_PROVIDER=twilio + TWILIO_ACCOUNT_SID/TWILIO_AUTH_TOKEN/TWILIO_FROM
	#  - Termii: strong Africa coverage (UG/KE/TZ/RW commonly supported via international routes);
	#            set SMS_PROVIDER=termii + TERMII_API_KEY/TERMII_SENDER_ID
	SMS_PROVIDER: str = "console"  # console|twilio|termii
	SMS_FROM: str = "Muzigo"  # fallback sender label; Twilio requires a valid number in TWILIO_FROM
	TWILIO_ACCOUNT_SID: str | None = None
	TWILIO_AUTH_TOKEN: str | None = None
	TWILIO_FROM: str | None = None
	TERMII_API_KEY: str | None = None
	TERMII_SENDER_ID: str | None = None  # Sender ID must be approved where required
	TERMII_BASE_URL: str = "https://api.ng.termii.com"  # adjust if using different regional endpoint

	# KYC/Face match
	KYC_SIM_URL: str = "http://kyc-sim:5001"  # DEV: internal docker name; PROD: set to real KYC provider or remove
	FACE_MATCH_THRESHOLD: float = 0.75  # PROD: tune based on provider guidance

	class Config:
		env_file = ".env"  # Load values from .env in dev; PROD: use real env vars or a secret manager

settings = Settings()
