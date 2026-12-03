import csv
import io
import json
from abc import ABC, abstractmethod

REPORT_COLUMNS = ["event_id", "title", "status", "registered", "capacity", "remaining"]


class ReportExporter(ABC):
    """Abstract product interface for exporting event summary rows."""

    @abstractmethod
    def export(self, rows):
        """Return (payload_str, mime_type) for the given summary rows."""


class CsvReportExporter(ReportExporter):
    """Concrete CSV exporter."""

    def export(self, rows):
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue(), "text/csv"


class JsonReportExporter(ReportExporter):
    """Concrete JSON exporter."""

    def export(self, rows):
        return json.dumps(rows, indent=2), "application/json"


class ExporterFactory:
    """Factory Method creating the matching ReportExporter for a requested format."""

    _EXPORTERS = {
        "csv": CsvReportExporter,
        "json": JsonReportExporter,
    }

    @classmethod
    def create(cls, fmt="csv"):
        clean_fmt = (fmt or "csv").strip().lower()
        exporter_cls = cls._EXPORTERS.get(clean_fmt)
        if exporter_cls is None:
            raise ValueError(f"Unsupported export format: {fmt}")
        return exporter_cls()
