from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "esperado"),
    [
        (7, 45, 422),
        (8, 0, 201),
        (8, 15, 201),
        (19, 15, 201),
        (19, 30, 201),
        (19, 45, 422),
        (10, 7, 422),
    ],
    ids=[
        "07:45-antes-apertura",
        "08:00-apertura",
        "08:15-dentro-horario",
        "19:15-antes-ultimo-inicio",
        "19:30-ultimo-inicio",
        "19:45-despues-ultimo-inicio",
        "10:07-minuto-no-valido",
    ],
)
def test_horario_y_limites(cliente, hora, minuto, esperado):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    respuesta = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert respuesta.status_code == esperado


def test_reserva_rechaza_fin_de_semana(cliente):
    inicio = dia_laborable(dias_vista=14)
    sabado = inicio + timedelta(days=5 - inicio.weekday())

    respuesta = cliente.post(
        "/citas",
        json=solicitud(inicio=sabado.replace(hour=10).isoformat()),
    )

    assert respuesta.status_code == 422


def test_cardiologia_a_las_1930_termina_a_las_2015(cliente):
    inicio = dia_laborable(hora=19, minuto=30)

    respuesta = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=inicio.isoformat(),
        ),
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["fin"] == inicio.replace(
        hour=20, minute=15
    ).isoformat()