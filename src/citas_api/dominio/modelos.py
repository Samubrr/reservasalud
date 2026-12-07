from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta

from citas_api.dominio.errores import DatosNoValidos, OperacionNoPermitida


DURACIONES = {
    "cardiologia": 45,
    "dermatologia": 30,
    "medicina_general": 30,
}

APERTURA = time(8, 0)
ULTIMO_INICIO = time(19, 30)
PASO_MINUTOS = 15
ANTELACION_CANCELAR = timedelta(hours=24)


@dataclass(frozen=True)
class Profesional:
    id: int
    nombre: str
    especialidad: str


@dataclass(frozen=True)
class Cita:
    id: int | None
    profesional: Profesional
    paciente: str
    telefono: str
    especialidad: str
    inicio: datetime
    fin: datetime
    estado: str = "activa"

    def cancelada(self) -> "Cita":
        return replace(self, estado="cancelada")


def normalizar_telefono(telefono: str) -> str:
    telefono = telefono.replace(" ", "")
    if not telefono.lstrip("+").isdigit() or len(telefono.lstrip("+")) < 9:
        raise DatosNoValidos("Teléfono no válido")
    return telefono


def validar_solicitud(
    paciente: str,
    telefono: str,
    especialidad: str,
    inicio_texto: str,
    ahora: datetime,
) -> tuple[str, datetime, datetime]:
    if especialidad not in DURACIONES:
        raise DatosNoValidos("Especialidad no válida")

    if not paciente.strip():
        raise DatosNoValidos("El nombre del paciente es obligatorio")

    telefono_normalizado = normalizar_telefono(telefono)

    try:
        inicio = datetime.fromisoformat(inicio_texto)
    except ValueError as exc:
        raise DatosNoValidos("Fecha no válida") from exc

    if inicio < ahora:
        raise DatosNoValidos("La cita no puede estar en el pasado")

    if inicio.weekday() >= 5:
        raise DatosNoValidos("No se pueden reservar citas en fin de semana")

    if inicio.minute % PASO_MINUTOS != 0 or inicio.second != 0:
        raise DatosNoValidos("La hora debe estar en intervalos de 15 minutos")

    if inicio.time() < APERTURA or inicio.time() > ULTIMO_INICIO:
        raise DatosNoValidos("La hora está fuera del horario de atención")

    fin = inicio + timedelta(minutes=DURACIONES[especialidad])
    return telefono_normalizado, inicio, fin


def comprobar_cancelable(cita: Cita, ahora: datetime) -> None:
    if cita.estado != "activa":
        raise OperacionNoPermitida("La cita no está activa")

    if cita.inicio < ahora:
        raise OperacionNoPermitida("No se puede cancelar una cita pasada")

    if cita.inicio - ahora < ANTELACION_CANCELAR:
        raise OperacionNoPermitida(
            "La cita debe cancelarse con al menos 24 horas de antelación"
        )
