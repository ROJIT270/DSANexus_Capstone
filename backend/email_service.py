from fastapi_mail import FastMail, MessageSchema
from email_config import conf

async def send_otp_email(email: str, otp: str):
    print("Sending OTP email to:", email)
    message = MessageSchema(
        subject="Your OTP Code",
        recipients=[email],
        body=f"Your OTP is: {otp}",
        subtype="plain"
    )

    fm = FastMail(conf)
    await fm.send_message(message)