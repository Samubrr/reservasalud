"""Adaptador que envía notificaciones mediante SMTP."""

import os
import smtplib
from email.message import EmailMessage


class NotificadorSMTP:
    def __init__(self):
        self._host = os.environ.get("SMTP_HOST", "localhost")
        self._puerto = int(os.environ.get("SMTP_PORT", "11025"))

    def enviar(self, telefono: str, asunto: str, texto: str) -> None:
        msg = EmailMessage()
        msg["From"] = "avisos@reservasalud.test"
        msg["To"] = telefono.lstrip("+") + "@sms.reservasalud.test"
        msg["Subject"] = asunto
        msg.set_content(texto)

        with smtplib.SMTP(self._host, self._puerto, timeout=10) as smtp:
            smtp.send_message(msg)
