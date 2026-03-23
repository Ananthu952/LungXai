from fastapi_mail import FastMail, MessageSchema
from utils.mail_config import conf


async def send_account_email(email, name, password):

    message = MessageSchema(
        subject="LungXAI Account Created",
        recipients=[email],
        body=f"""
Hello {name},

Your LungXAI account has been created.

Email: {email}
Password: {password}

Please login and change your password.

LungXAI System
""",
        subtype="plain"
    )

    fm = FastMail(conf)
    await fm.send_message(message)