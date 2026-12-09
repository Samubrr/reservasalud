from datetime import datetime

import pytest
from dobles import (
    NotificadorEnMemoria,
    RelojFijo,
    RepositorioCitasEnMemoria,
)

from citas_api.aplicacion.citas import ReservarCita
from citas_api.dominio.errores import SinDisponibilidad


def test_reservar_sin_profesionales_lanza_error_y_no_notifica():
    repo = RepositorioCitasEnMemoria()
    notificador = NotificadorEnMemoria()
    reloj = RelojFijo(datetime(2026, 12, 9, 9, 0))
    reservar = ReservarCita(repo, notificador, reloj)

    with pytest.raises(SinDisponibilidad):
        reservar(
            paciente="Paciente de prueba",
            telefono="600123456",
            especialidad="medicina_general",
            inicio="2026-12-10T10:00:00",
        )

    assert notificador.mensajes == []
    assert repo.citas == []


def test_cancelar_cita_inexistente_lanza_error_y_no_notifica():
    from citas_api.aplicacion.citas import CancelarCita
    from citas_api.dominio.errores import CitaNoEncontrada

    repo = RepositorioCitasEnMemoria()
    notificador = NotificadorEnMemoria()
    reloj = RelojFijo(datetime(2026, 12, 9, 9, 0))
    cancelar = CancelarCita(repo, notificador, reloj)

    with pytest.raises(CitaNoEncontrada):
        cancelar(999)

    assert notificador.mensajes == []


def test_cancelar_cita_con_menos_de_24_horas_se_rechaza():
    from datetime import timedelta

    from citas_api.aplicacion.citas import CancelarCita
    from citas_api.dominio.errores import OperacionNoPermitida
    from citas_api.dominio.modelos import Cita, Profesional

    ahora = datetime(2026, 12, 9, 9, 0)
    profesional = Profesional(1, "Profesional de prueba", "medicina_general")
    cita = Cita(
        id=1,
        profesional=profesional,
        paciente="Paciente de prueba",
        telefono="600123456",
        especialidad="medicina_general",
        inicio=ahora + timedelta(hours=23, minutes=59),
        fin=ahora + timedelta(hours=24, minutes=29),
    )

    repo = RepositorioCitasEnMemoria()
    repo.citas.append(cita)
    notificador = NotificadorEnMemoria()
    cancelar = CancelarCita(repo, notificador, RelojFijo(ahora))

    with pytest.raises(OperacionNoPermitida):
        cancelar(1)

    assert repo.obtener(1).estado == "activa"
    assert notificador.mensajes == []


def test_cancelar_cita_con_exactamente_24_horas_se_permite():
    from datetime import timedelta

    from citas_api.aplicacion.citas import CancelarCita
    from citas_api.dominio.modelos import Cita, Profesional

    ahora = datetime(2026, 12, 9, 9, 0)
    profesional = Profesional(1, "Profesional de prueba", "medicina_general")
    cita = Cita(
        id=1,
        profesional=profesional,
        paciente="Paciente de prueba",
        telefono="600123456",
        especialidad="medicina_general",
        inicio=ahora + timedelta(hours=24),
        fin=ahora + timedelta(hours=24, minutes=30),
    )

    repo = RepositorioCitasEnMemoria()
    repo.citas.append(cita)
    notificador = NotificadorEnMemoria()
    cancelar = CancelarCita(repo, notificador, RelojFijo(ahora))

    cancelar(1)

    assert repo.obtener(1).estado == "cancelada"
    assert len(notificador.mensajes) == 1


def test_cancelar_cita_pasada_se_rechaza():
    from citas_api.aplicacion.citas import CancelarCita
    from citas_api.dominio.errores import OperacionNoPermitida
    from citas_api.dominio.modelos import Cita, Profesional

    ahora = datetime(2026, 12, 9, 9, 0)
    profesional = Profesional(1, "Profesional de prueba", "medicina_general")
    cita = Cita(
        id=1,
        profesional=profesional,
        paciente="Paciente de prueba",
        telefono="600123456",
        especialidad="medicina_general",
        inicio=datetime(2026, 12, 9, 8, 30),
        fin=datetime(2026, 12, 9, 9, 0),
    )

    repo = RepositorioCitasEnMemoria()
    repo.citas.append(cita)
    notificador = NotificadorEnMemoria()
    cancelar = CancelarCita(repo, notificador, RelojFijo(ahora))

    with pytest.raises(OperacionNoPermitida):
        cancelar(1)

    assert repo.obtener(1).estado == "activa"
    assert notificador.mensajes == []


def test_cancelar_cita_con_24_horas_y_un_minuto_se_permite():
    from datetime import timedelta

    from citas_api.aplicacion.citas import CancelarCita
    from citas_api.dominio.modelos import Cita, Profesional

    ahora = datetime(2026, 12, 9, 9, 0)
    profesional = Profesional(1, "Profesional de prueba", "medicina_general")
    cita = Cita(
        id=1,
        profesional=profesional,
        paciente="Paciente de prueba",
        telefono="600123456",
        especialidad="medicina_general",
        inicio=ahora + timedelta(hours=24, minutes=1),
        fin=ahora + timedelta(hours=24, minutes=31),
    )

    repo = RepositorioCitasEnMemoria()
    repo.citas.append(cita)
    notificador = NotificadorEnMemoria()
    cancelar = CancelarCita(repo, notificador, RelojFijo(ahora))

    cancelar(1)

    assert repo.obtener(1).estado == "cancelada"
    assert len(notificador.mensajes) == 1
