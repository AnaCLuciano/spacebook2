import os
import tempfile

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

from datetime import datetime, timedelta  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def _slot(days=3, start_hour=10, hours=2):
    day = (datetime.now() + timedelta(days=days)).replace(hour=start_hour, minute=0, second=0, microsecond=0)
    return day.isoformat(), (day + timedelta(hours=hours)).isoformat()


def _setup(tag, capacity=6, rate=100.0, member=False):
    room = client.post("/rooms", json={"name": f"Sala {tag}", "capacity": capacity, "hourly_rate": rate}).json()
    cust = client.post("/customers", json={"name": "Ana", "email": f"{tag}@mail.com", "is_member": member}).json()
    return room, cust


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_reserva_y_precio():
    room, cust = _setup("a")
    start, end = _slot(hours=2)
    res = client.post("/bookings", json={"room_id": room["id"], "customer_id": cust["id"], "start": start, "end": end, "attendees": 4})
    assert res.status_code == 201 and res.json()["total_price"] == 200.0


def test_capacidad_y_horario():
    room, cust = _setup("b", capacity=3)
    start, end = _slot()
    body = {"room_id": room["id"], "customer_id": cust["id"], "start": start, "end": end, "attendees": 9}
    assert client.post("/bookings", json=body).status_code == 422
    s2, e2 = _slot(start_hour=6)
    body.update(start=s2, end=e2, attendees=2)
    assert client.post("/bookings", json=body).status_code == 422


def test_cancelacion_con_reembolso_total():
    room, cust = _setup("c")
    start, end = _slot(days=5)
    booking = client.post("/bookings", json={"room_id": room["id"], "customer_id": cust["id"], "start": start, "end": end, "attendees": 2}).json()
    cancelled = client.post(f"/bookings/{booking['id']}/cancel").json()
    assert cancelled["status"] == "CANCELADA" and cancelled["refund_amount"] == booking["total_price"]
    assert client.post(f"/bookings/{booking['id']}/cancel").status_code == 409


def test_interfaz_web_disponible():
    res = client.get("/")
    assert res.status_code == 200 and "<title>" in res.text
