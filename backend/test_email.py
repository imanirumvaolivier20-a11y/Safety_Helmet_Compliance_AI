import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

sender = os.getenv("EMAIL_SENDER")
password = os.getenv("EMAIL_PASSWORD")
receiver = os.getenv("EMAIL_RECEIVER")

print(f"Sender:   {sender}")
print(f"Receiver: {receiver}")
print(f"Password: {'*' * len(password) if password else 'NOT SET'}")

msg = MIMEMultipart()
msg["Subject"] = "✅ Helmet System — Email Test"
msg["From"] = sender
msg["To"] = receiver

body = """
<h2>Email Test Successful!</h2>
<p>Your helmet compliance system email alerts are working correctly.</p>
"""
msg.attach(MIMEText(body, "html"))

try:
    print("\nConnecting to Gmail SMTP...")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        print("Connected! Logging in...")
        server.login(sender, password)
        print("Logged in! Sending email...")
        server.sendmail(sender, receiver, msg.as_string())
        print("✅ Email sent successfully!")
        print(f"Check inbox of: {receiver}")
except smtplib.SMTPAuthenticationError:
    print("❌ Authentication failed!")
    print("Fix: Make sure you are using App Password not your Gmail password")
    print("Go to: myaccount.google.com → Security → App Passwords")
except smtplib.SMTPException as e:
    print(f"❌ SMTP Error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")