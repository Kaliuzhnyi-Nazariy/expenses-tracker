import os
from mailjet_rest import Client
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ['API_KEY_MAILJET']
api_secret = os.environ['SECRET_KEY_MAILJET']
frontend_url = os.environ['FRONTEND_URL']

mailjet = Client(auth=(api_key, api_secret), version='v3.1')


def email_send(email_to: str, name_to: str, token: str):
    data = {
        'Messages': [
            {
                "From": {
                    "Email": "kaliuzhnyinazariijob@gmail.com",
                    "Name": "Expenses tracker"
                },
                "To": [
                    {
                        "Email": email_to,
                        "Name": name_to
                    }
                ],
                "Subject": "Reset your password",
                "TextPart": f"Hi {name_to}, use this token to reset your password: {token}",
                "HTMLPart": f"""
                <div style="padding: 40px; background-color: lightblue; font-family: Arial, sans-serif;">
                    <div style="border-radius: 8px; background-color: white; max-width: 500px; margin: 0 auto; padding: 20px; display: flex; flex-direction: column; gap: 4px; ">
                        <h1 style='font-weight: 700;'>Hi {name_to},</h1>

                        <article style="margin-top: 18px;">We received a request to reset the password for your Expenses Tracker account.
                        If you did not request a password reset, you can safely ignore this email—your account remains secure.
                        </article>

                        <p style="margin-top: 4px;">Use the token below to reset your password:</p>
                        
                        <div style="display: flex; flex-direction: column; align-items: center; gap: 4px; margin-top: 12px">
                            <a target="_blank" href="{frontend_url}/reset-password/{token}" style="padding: 8px 12px; background-color: blue; color: white; border-radius: 4px; font-weight: bold; display: block;">
                               Reset password
                            </a>
                        
                            <small style="font-size: 12px; color: red; ">Reset password token will be valid for 15 minutes!</small>
                        </div>

                        <div style="display: flex; flex-direction: column; margin-top: 12px;">
                            <p>Best regards, </p>
                            <p>The Expenses Tracker Team</p>
                        </div>
                    </div>
                </div>
                """
            }
        ]
    }

    return mailjet.send.create(data=data)
