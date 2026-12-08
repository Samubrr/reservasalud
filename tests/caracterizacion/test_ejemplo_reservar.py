"""Pruebas de caracterización de la Parte E."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_reservar_dermatologia_asigna_primer_profesional_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == 201
    assert r.json() == {
        "id": 1,
        "profesional": "Dr. Pablo Santos",
        "especialidad": "dermatologia",
        "inicio": inicio.isoformat(),
        "fin": inicio.replace(minute=30).isoformat(),
    }

    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"
    assert sms[0]["asunto"] == "Cita confirmada"


def test_reserva_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=10)

    r = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=inicio.isoformat(),
        ),
    )

    assert r.status_code == 201
    assert r.json()["fin"] == (inicio + timedelta(minutes=45)).isoformat()


def test_reserva_asigna_siguiente_cardiologo_si_primero_esta_ocupado(cliente):
    inicio = dia_laborable(hora=10)
    datos = solicitud(especialidad="cardiologia", inicio=inicio.isoformat())

    primera = cliente.post("/citas", json=datos)
    segunda = cliente.post("/citas", json=datos)

    assert primera.status_code == 201
    assert primera.json()["profesional"] == "Dra. Lucía Ferrer"
    assert segunda.status_code == 201
    assert segunda.json()["profesional"] == "Dr. Andrés Molina"


def test_reservas_cardio_solapadas_se_asignan_a_profesionales_distintos(cliente):
    inicio = dia_laborable(hora=10)

    primera = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )
    segunda = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=(inicio + timedelta(minutes=15)).isoformat(),
        ),
    )

    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert primera.json()["profesional"] != segunda.json()["profesional"]


def test_reserva_devuelve_409_si_todos_los_dermatologos_estan_ocupados(cliente):
    inicio = dia_laborable(hora=10)
    datos = solicitud(especialidad="dermatologia", inicio=inicio.isoformat())

    primera = cliente.post("/citas", json=datos)
    segunda = cliente.post("/citas", json=datos)
    tercera = cliente.post("/citas", json=datos)

    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert tercera.status_code == 409


def test_reserva_normaliza_telefono_y_envia_sms_al_destinatario_correcto(cliente, buzon_sms):
    datos = solicitud(
        telefono="+34 600 111 222",
        inicio=dia_laborable().isoformat(),
    )

    respuesta = cliente.post("/citas", json=datos)

    assert respuesta.status_code == 201

    mensajes = buzon_sms.mensajes()
    assert len(mensajes) == 1
    assert mensajes[0]["para"] == "34600111222@sms.reservasalud.test"
    assert mensajes[0]["asunto"] == "Cita confirmada"


def test_reserva_rechaza_especialidad_desconocida(cliente):
    respuesta = cliente.post(
        "/citas",
        json=solicitud(especialidad="neurologia"),
    )

    assert respuesta.status_code == 422


@pytest.mark.parametrize(
    "cambios",
    [
        {"paciente": ""},
        {"telefono": ""},
    ],
    ids=["sin-paciente", "sin-telefono"],
)
def test_reserva_rechaza_datos_paciente_obligatorios(cliente, cambios):
    respuesta = cliente.post("/citas", json=solicitud(**cambios))

    assert respuesta.status_code == 422


def test_reserva_rechaza_telefono_invalido(cliente):
    respuesta = cliente.post(
        "/citas",
        json=solicitud(telefono="abc"),
    )

    assert respuesta.status_code == 422


def test_reserva_rechaza_fecha_invalida(cliente):
    respuesta = cliente.post(
        "/citas",
        json=solicitud(inicio="esto-no-es-una-fecha"),
    )

    assert respuesta.status_code == 422


def test_reserva_rechaza_fecha_pasada(cliente):
    inicio_pasado = dia_laborable(dias_vista=-7)

    respuesta = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio_pasado.isoformat()),
    )

    assert respuesta.status_code == 422
