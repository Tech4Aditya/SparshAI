from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_demo_braille_translation():
    response = client.post("/v1/braille/translate", json={"text": "cab"})
    assert response.status_code == 200
    payload = response.json()
    assert [cell["dots"] for cell in payload["cells"]] == [[1, 4], [1], [1, 2]]
    assert payload["is_production_translation"] is False


def test_unsupported_braille_character_is_rejected():
    response = client.post("/v1/braille/translate", json={"text": "hello!"})
    assert response.status_code == 422


def test_diagram_validation_rejects_unknown_edge_node():
    response = client.post("/v1/diagram/validate", json={
        "title": "sample",
        "nodes": [{"id": "a", "label": "Atom A"}],
        "edges": [{"source": "a", "target": "missing"}],
    })
    assert response.status_code == 422


def test_device_simulation_command():
    response = client.post("/v1/device/command", json={
        "action": "SET_CELL", "dots": [1, 2, 4], "cell_index": 0
    })
    assert response.status_code == 200
    assert response.json()["mode"] == "simulation"
    assert response.json()["delivered"] is False


def test_board_rejection_is_not_reported_as_success(monkeypatch):
    import app.main as main

    class FakeSerial:
        def write(self, payload):
            self.payload = payload

        def flush(self):
            pass

        def readline(self):
            return b'{"ok":false,"message":"Servo fault"}\n'

    monkeypatch.setattr(main, "get_serial", lambda: FakeSerial())
    try:
        main.send_to_board({"action": "SET_CELL", "dots": [1], "cell_index": 0})
    except RuntimeError as exc:
        assert "Servo fault" in str(exc)
    else:
        raise AssertionError("A negative ESP32 acknowledgement must not be reported as delivered")
