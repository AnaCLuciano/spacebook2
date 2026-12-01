# SpaceBook

API REST para reservar salas de un espacio de coworking: salas, clientes y reservaciones por hora.
Stack: Python 3.12 · FastAPI · SQLAlchemy 2 · SQLite.

## Estructura

```
app/
  main.py       punto de entrada de FastAPI
  database.py   engine, sesión y Base de SQLAlchemy
  models.py     tablas: rooms, customers, bookings
  schemas.py    esquemas Pydantic de entrada/salida
  services.py   lógica de negocio
  routers.py    endpoints HTTP
  static/       interfaz web (index.html)
tests/          pruebas de humo (pytest)
```

## Ejecutar en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Interfaz web: http://localhost:8000/ (HTML + JS sin dependencias, servida por la propia API).
Documentación interactiva: http://localhost:8000/docs

## Ejecutar con Docker

```bash
docker compose up --build
```

La base SQLite se persiste en `./data/`.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

## Endpoints principales

| Recurso        | Endpoints |
|----------------|-----------|
| Salas          | `POST/GET /rooms`, `GET/PUT/DELETE /rooms/{id}` |
| Clientes       | `POST/GET /customers`, `GET/PUT/DELETE /customers/{id}` |
| Reservaciones  | `POST/GET /bookings` (`?room_id=&status=`), `GET/PUT /bookings/{id}`, `POST /bookings/{id}/cancel` |
| Meta           | `GET /health` |
