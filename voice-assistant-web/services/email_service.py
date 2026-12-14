import logging
import smtplib
from email.mime.text import MIMEText
from config import Config

log = logging.getLogger(__name__)

def send_email(to_addr, subject, body):
    if not (Config.SMTP_USER and Config.SMTP_PASS):
        return {"ok": False, "speech": "Email not configured. Set SMTP_USER and SMTP_PASS."}
    if not to_addr or "@" not in to_addr:
        return {"ok": False, "speech": "Invalid recipient address."}
    msg = MIMEText(body)
    msg["Subject"] = subject or "(no subject)"
    msg["From"] = Config.SMTP_USER
    msg["To"] = to_addr
    try:
        with smtplib.SMTP_SSL(Config.SMTP_HOST, Config.SMTP_PORT, timeout=10) as s:
            s.login(Config.SMTP_USER, Config.SMTP_PASS)
            s.send_message(msg)
        return {"ok": True, "speech": f"Email sent to {to_addr}."}
    except Exception as e:
        log.error("Email error: %s", e)
        return {"ok": False, "speech": "Sorry, I couldn't send the email."}