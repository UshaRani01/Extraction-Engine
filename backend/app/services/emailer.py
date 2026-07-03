from __future__ import annotations

import smtplib
from email.mime.text import MIMEText

from app.core.config import settings


class FinanceEmailer:
    def send_report(self, subject: str, body: str) -> str:
        if not settings.smtp_host or not settings.smtp_username or not settings.smtp_password:
            return "Email skipped: SMTP is not configured."

        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = settings.smtp_username
        msg["To"] = settings.finance_team_email

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
            server.sendmail(settings.smtp_username, [settings.finance_team_email], msg.as_string())

        return f"Email sent to {settings.finance_team_email}"


emailer = FinanceEmailer()
