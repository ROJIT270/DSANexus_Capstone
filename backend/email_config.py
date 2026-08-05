from fastapi_mail import ConnectionConfig

conf = ConnectionConfig(
    MAIL_USERNAME="sushrinstha@gmail.com",
    MAIL_PASSWORD="hved ltnu idhd bbqv",
    MAIL_FROM="sushrinstha@gmail.com",
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)