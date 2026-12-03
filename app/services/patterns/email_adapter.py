from abc import ABC, abstractmethod


class EmailPort(ABC):
    """Target interface expected by NotificationService and EmailAlertObserver."""

    @abstractmethod
    def send_email(self, recipient_email, subject, body):
        """Send an email alert."""


class ExternalMailerClient:
    """Simulated third-party mail SDK with an incompatible method signature."""

    def __init__(self):
        self.dispatched = []

    def dispatch(self, to_addr, header, content):
        self.dispatched.append(
            {"to_addr": to_addr, "header": header, "content": content}
        )


class EmailGatewayAdapter(EmailPort):
    """Adapter translating EmailPort.send_email() into ExternalMailerClient.dispatch()."""

    def __init__(self, external_client):
        self.external_client = external_client

    def send_email(self, recipient_email, subject, body):
        self.external_client.dispatch(
            to_addr=recipient_email,
            header=subject,
            content=body,
        )
