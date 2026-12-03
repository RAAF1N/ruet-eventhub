import jsonschema


def _resolve_schema(schema, spec):
    """Resolve local #/definitions/... references inside the generated Swagger spec."""
    if "$ref" in schema:
        ref_name = schema["$ref"].split("/")[-1]
        return _resolve_schema(spec["definitions"][ref_name], spec)
    resolved = dict(schema)
    if resolved.get("type") == "array" and "items" in resolved:
        resolved["items"] = _resolve_schema(resolved["items"], spec)
    if resolved.get("type") == "object" and "properties" in resolved:
        resolved["properties"] = {
            key: _resolve_schema(val, spec)
            for key, val in resolved["properties"].items()
        }
    return resolved


def _assert_matches_openapi(spec, path, method, status_code, payload):
    schema = spec["paths"][path][method]["responses"][str(status_code)]["schema"]
    resolved = _resolve_schema(schema, spec)
    jsonschema.validate(instance=payload, schema=resolved)


def _login_organizer(client):
    client.post(
        "/register",
        data={
            "name": "Org",
            "email": "api_org@ruet.ac.bd",
            "password": "pw",
            "role": "organizer",
        },
    )
    client.post("/login", data={"email": "api_org@ruet.ac.bd", "password": "pw"})


def test_swagger_ui_and_spec_are_served(client):
    ui_res = client.get("/apidocs/")
    assert ui_res.status_code == 200

    spec_res = client.get("/apispec_1.json")
    assert spec_res.status_code == 200
    spec = spec_res.get_json()
    assert "/api/events" in spec["paths"]
    assert "/api/reports/summary" in spec["paths"]


def test_api_responses_match_openapi_spec(client):
    spec = client.get("/apispec_1.json").get_json()

    _login_organizer(client)

    create_res = client.post(
        "/api/events",
        json={
            "title": "OpenAPI Workshop",
            "event_date": "2026-12-27",
            "venue": "CSE 201",
            "capacity": 30,
        },
    )
    assert create_res.status_code == 201
    _assert_matches_openapi(spec, "/api/events", "post", 201, create_res.get_json())

    list_res = client.get("/api/events")
    assert list_res.status_code == 200
    events_payload = list_res.get_json()
    assert len(events_payload) == 1
    _assert_matches_openapi(spec, "/api/events", "get", 200, events_payload)

    report_res = client.get("/api/reports/summary")
    assert report_res.status_code == 200
    _assert_matches_openapi(
        spec, "/api/reports/summary", "get", 200, report_res.get_json()
    )


def test_api_rejects_unauthorized_event_creation_matching_spec(client):
    spec = client.get("/apispec_1.json").get_json()

    res = client.post(
        "/api/events",
        json={
            "title": "Unauthorized",
            "event_date": "2026-12-27",
            "venue": "CSE 201",
            "capacity": 10,
        },
    )
    assert res.status_code == 403
    _assert_matches_openapi(spec, "/api/events", "post", 403, res.get_json())
