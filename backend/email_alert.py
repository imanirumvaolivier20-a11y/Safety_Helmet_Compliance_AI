import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def send_alert(violation_count, frame_bytes=None):
    sender   = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")

    # Validate credentials are set
    if not sender or not password or not receiver:
        print("❌ Email credentials missing in .env file!")
        print(f"   EMAIL_SENDER:   {'✅' if sender else '❌ MISSING'}")
        print(f"   EMAIL_PASSWORD: {'✅' if password else '❌ MISSING'}")
        print(f"   EMAIL_RECEIVER: {'✅' if receiver else '❌ MISSING'}")
        return False

    msg = MIMEMultipart()
    msg["Subject"] = (
        f"⚠️ HELMET VIOLATION ALERT — "
        f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    msg["From"] = sender
    msg["To"] = receiver

    body = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px;">
        <div style="background: #dc2626; padding: 20px; border-radius: 8px 8px 0 0;">
            <h2 style="color: white; margin: 0;">⚠️ Helmet Violation Detected</h2>
        </div>
        <div style="background: #f9fafb; padding: 20px; border: 1px solid #e5e7eb;">
            <p style="font-size: 16px;">
                <strong>{violation_count} person(s)</strong> detected 
                <span style="color: #dc2626;">WITHOUT a safety helmet.</span>
            </p>
            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 8px; color: #6b7280;">Date & Time:</td>
                    <td style="padding: 8px; font-weight: bold;">
                        {datetime.now().strftime('%A, %B %d %Y at %H:%M:%S')}
                    </td>
                </tr>
                <tr style="background: #fff;">
                    <td style="padding: 8px; color: #6b7280;">Violations:</td>
                    <td style="padding: 8px; font-weight: bold; color: #dc2626;">
                        {violation_count} person(s) without helmet
                    </td>
                </tr>
            </table>
            <p style="margin-top: 20px; color: #374151;">
                Please take immediate action to ensure all personnel 
                are wearing proper safety equipment.
            </p>
            <p style="color: #6b7280; font-size: 12px; margin-top: 20px;">
                This is an automated alert from the Helmet Compliance System.
            </p>
        </div>
    </div>
    """
    msg.attach(MIMEText(body, "html"))

    # Attach snapshot image if available
    if frame_bytes:
        try:
            image = MIMEImage(frame_bytes, name="violation_snapshot.jpg")
            image.add_header(
                "Content-Disposition",
                "attachment",
                filename="violation_snapshot.jpg"
            )
            msg.attach(image)
            print("📸 Snapshot attached to email")
        except Exception as e:
            print(f"⚠️ Could not attach snapshot: {e}")

    try:
        print(f"📧 Sending alert email to {receiver}...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.sendmail(sender, receiver, msg.as_string())
        print(f"✅ Alert email sent to {receiver}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("❌ Email authentication failed!")
        print("   Use App Password from: myaccount.google.com → Security → App Passwords")
        return False
    except Exception as e:
        print(f"❌ Email error: {e}")
        return False