from datetime import datetime

from dobles import (
    NotificadorEnMemoria,
    RelojFijo,
    RepositorioCitasEnMemoria,
)
from fastapi.testclient import TestClient

from citas_api.api.app import crear_app


def crear_cliente():
    app = crear_app(
        RepositorioCitasEnMemoria(),
        NotificadorEnMemoria(),
        RelojFijo(datetime(2026, 12, 9, 10, 0)),
    )
    return TestClient(app)


def test_api_cancelar_cita_inexistente_devuelve_404():
    cliente = crear_cliente()

    respuesta = cliente.delete("/citas/999")

    assert respuesta.status_code == 404


def test_api_reserva_con_especialidad_no_valida_devuelve_422():
    cliente = crear_cliente()

    respuesta = cliente.post(
        "/citas",
        json={
            "paciente": "Paciente de prueba",
            "telefono": "600123456",
            "especialidad": "especialidad_inexistente",
            "inicio": "2026-12-10T10:00:00",
        },
    )

    assert respuesta.status_code == 422
