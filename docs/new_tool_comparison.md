# Self-Directed New Tool: Swagger / OpenAPI (`flasgger`)

## 1. Why This Tool Was Chosen
In **RUET EventHub**, we exposed REST JSON endpoints (`/api/events`, `/api/reports/summary`) alongside the HTML web pages so external clients and frontend scripts can read events and reports. Maintaining separate API documentation manually goes out of sync quickly. **Flasgger** generates an OpenAPI/Swagger specification (`/apispec_1.json`) and interactive Swagger UI (`/apidocs/`) directly from the Flask route docstrings and schema template.

## 2. Real Use in the Project (Not a Demo)
1. **Live Interactive Docs:** Running `python run.py` serves Swagger UI at `http://127.0.0.1:5000/apidocs/`.
2. **Code-First Spec:** `app/routes/api_routes.py` documents request bodies, status codes (`200`, `201`, `400`, `403`), and response schemas (`EventItem`, `ReportSummaryItem`, `ErrorResponse` in `app/__init__.py`).
3. **Automated Contract Verification:** `tests/integration/test_openapi_contract.py` fetches the live `/apispec_1.json` and validates actual Flask JSON responses against the spec schemas using `jsonschema`. If an endpoint drops a required field or changes a type, CI fails immediately.

## 3. Comparison: `flasgger` (Swagger/OpenAPI) vs Postman Collections / Manual Docs

| Criterion | Chosen: Swagger/OpenAPI (`flasgger`) | Rejected Alternative: Postman Collections / Manual Docs |
|---|---|---|
| **Setup Effort** | Low — `pip install flasgger`, register `Swagger(app, template=...)`, and add YAML docstrings to routes. | Moderate — must install Postman GUI, create environments/requests, and export/commit JSON files separately. |
| **Learning Curve** | Low-to-moderate — basic YAML/OpenAPI schema keywords (`type`, `properties`, `required`, `$ref`). | Low — familiar GUI form-filling, no YAML syntax needed initially. |
| **Maintenance** | **High reliability** — docs live right next to the Python route code, and `pytest` validates API responses against the spec automatically. | **Drift-prone** — changing a JSON field in Flask does not warn you that the Postman collection or Markdown doc is now stale. |
| **Fit for This Project** | Ideal — serves live `/apidocs/` inside Flask, requires zero extra apps during viva, and integrates directly into GitHub Actions `pytest`. | Poorer fit for CI contract checking without adding Node/Newman tooling. |
