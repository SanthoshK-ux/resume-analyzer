"""
email_service.py — Sends OTP emails via Gmail SMTP
Uses App Password (not your real Gmail password — safe)
"""
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_otp_email(to_email: str, name: str, otp: str) -> bool:
    """
    Send OTP verification email.
    Returns True on success, False on failure.
    """
    gmail_user = os.getenv('GMAIL_USER', '')
    gmail_pass = os.getenv('GMAIL_APP_PASSWORD', '')  # App Password, not real password

    # Dev mode if not configured or still has placeholder values
    is_placeholder = (not gmail_user or not gmail_pass
                      or 'your_gmail' in gmail_user
                      or 'xxxx' in gmail_pass.replace(' ', ''))

    if is_placeholder:
        # Dev mode — just print OTP to console, return True so signup succeeds
        print(f"\n{'='*40}")
        print(f"[DEV MODE — No Gmail configured]")
        print(f"  OTP for {to_email}: {otp}")
        print(f"  (Set GMAIL_USER + GMAIL_APP_PASSWORD in .env to send real emails)")
        print(f"{'='*40}\n")
        return True

    subject = "Your ResumeAI Verification Code"

    # ── HTML Email Template ──────────────────────────────
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="UTF-8"/>
      <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #0f0f1a; margin: 0; padding: 20px; }}
        .container {{ max-width: 520px; margin: 0 auto; background: #1a1a2e; border-radius: 16px;
                      border: 1px solid rgba(108,99,255,0.3); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #6c63ff, #a78bfa);
                   padding: 32px; text-align: center; }}
        .header h1 {{ color: #fff; margin: 0; font-size: 24px; letter-spacing: 1px; }}
        .header p  {{ color: rgba(255,255,255,0.85); margin: 8px 0 0; font-size: 14px; }}
        .body {{ padding: 32px; }}
        .body p {{ color: #c0c0d0; font-size: 15px; line-height: 1.6; margin: 0 0 16px; }}
        .otp-box {{ background: #0f0f1a; border: 2px dashed #6c63ff; border-radius: 12px;
                    text-align: center; padding: 24px; margin: 24px 0; }}
        .otp-code {{ font-size: 42px; font-weight: 800; letter-spacing: 10px;
                     color: #6c63ff; font-family: monospace; }}
        .otp-note {{ color: #8888a0; font-size: 13px; margin-top: 10px; }}
        .warning {{ background: rgba(248,113,113,0.1); border-left: 3px solid #f87171;
                    border-radius: 4px; padding: 12px 16px; margin-top: 16px; }}
        .warning p {{ color: #f87171; font-size: 13px; margin: 0; }}
        .footer {{ text-align: center; padding: 20px 32px; border-top: 1px solid rgba(255,255,255,0.06); }}
        .footer p {{ color: #555570; font-size: 12px; margin: 0; }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="header">
          <h1>🧠 ResumeAI</h1>
          <p>Email Verification</p>
        </div>
        <div class="body">
          <p>Hi <strong style="color:#e0e0f0">{name}</strong>,</p>
          <p>Thanks for signing up! Use this OTP to verify your email address:</p>
          <div class="otp-box">
            <div class="otp-code">{otp}</div>
            <p class="otp-note">⏰ Valid for <strong>10 minutes</strong></p>
          </div>
          <p>Enter this code on the verification screen to activate your account.</p>
          <div class="warning">
            <p>⚠️ If you didn't sign up for ResumeAI, ignore this email.</p>
          </div>
        </div>
        <div class="footer">
          <p>© 2025 ResumeAI &nbsp;|&nbsp; This is an automated email, do not reply.</p>
        </div>
      </div>
    </body>
    </html>
    """

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From']    = f"ResumeAI <{gmail_user}>"
        msg['To']      = to_email
        msg.attach(MIMEText(html, 'html'))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(gmail_user, gmail_pass)
            server.sendmail(gmail_user, to_email, msg.as_string())

        print(f"[EMAIL] OTP sent to {to_email}")
        return True

    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send to {to_email}: {e}")
        return False
