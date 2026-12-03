from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services.patterns.email_adapter import EmailGatewayAdapter
from app.services.patterns.event_observer import (
    EmailAlertObserver,
    EventSubject,
    InAppAlertObserver,
)
from app.services.patterns.exporter_factory import (
    CsvReportExporter,
    ExporterFactory,
    JsonReportExporter,
)


def test_exporter_factory_creates_csv_and_json_exporters():
    csv_exporter = ExporterFactory.create("csv")
    json_exporter = ExporterFactory.create("json")

    assert isinstance(csv_exporter, CsvReportExporter)
    assert isinstance(json_exporter, JsonReportExporter)

    with pytest.raises(ValueError, match="Unsupported export format"):
        ExporterFactory.create("xml")


def test_email_gateway_adapter_translates_interface():
    external_client = MagicMock()
    adapter = EmailGatewayAdapter(external_client)

    adapter.send_email("stu@ruet.ac.bd", "Subject", "Body text")

    external_client.dispatch.assert_called_once_with(
        to_addr="stu@ruet.ac.bd",
        header="Subject",
        content="Body text",
    )


def test_event_subject_notifies_attached_observers():
    notif_repo = MagicMock()
    notif_repo.create.side_effect = lambda item: item
    email_port = MagicMock()

    subject = EventSubject()
    subject.attach(InAppAlertObserver(notif_repo))
    subject.attach(EmailAlertObserver(email_port))

    user = SimpleNamespace(id=7, email="rafin@ruet.ac.bd")
    subject.notify(user, "Registered for: Tech Fest", subject="RUET EventHub Alert")

    notif_repo.create.assert_called_once()
    email_port.send_email.assert_called_once_with(
        "rafin@ruet.ac.bd",
        "RUET EventHub Alert",
        "Registered for: Tech Fest",
    )
