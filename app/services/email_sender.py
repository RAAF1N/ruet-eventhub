class ConsoleEmailSender:
    """Simple email sender stub for local runs (no external SMTP server required)."""

    def __init__(self):
        self.sent_messages = []

    def send_email(self, recipient_email, subject, body):
        self.sent_messages.append(
            {"to": recipient_email, "subject": subject, "body": body}
        )
