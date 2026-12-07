"""API HTTP de citas de ReservaSalud."""

import os

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import create_engine

from citas_api.adaptadores.inicializar_bd import inicializar_bd
from citas_api.adaptadores.notificador_smtp import NotificadorSMTP
from citas_api.adaptadores.reloj_sistema import RelojSistema
from citas_api.adaptadores.repositorio_sql import RepositorioCitasSQL
from citas_api.aplicacion.citas import (
    CancelarCita,
    ConsultarHistorial,
    ReservarCita,
)
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from citas_api.dominio.modelos import DURACIONES

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://reservasalud:reservasalud@localhost:15432/reservasalud",
)

engine = create_engine(DATABASE_URL)
inicializar_bd(engine)

repo = RepositorioCitasSQL(engine)
notificador = NotificadorSMTP()
reloj = RelojSistema()

reservar_cita = ReservarCita(repo, notificador, reloj)
cancelar_cita = CancelarCita(repo, notificador, reloj)
consultar_historial = ConsultarHistorial(repo)

app = FastAPI(title="ReservaSalud · citas-api", version="0.9.0")


class SolicitudCita(BaseModel):
    paciente: str
    telefono: str
    especialidad: str
    inicio: str


def cita_a_dict(cita):
    return {
        "id": cita.id,
        "profesional": cita.profesional.nombre,
        "especialidad": cita.especialidad,
        "inicio": cita.inicio.isoformat(),
        "fin": cita.fin.isoformat(),
    }


def traducir_error(exc: Exception) -> HTTPException:
    if isinstance(exc, DatosNoValidos):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, SinDisponibilidad):
        return HTTPException(status_code=409, detail=str(exc))
    if isinstance(exc, CitaNoEncontrada):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, OperacionNoPermitida):
        return HTTPException(status_code=409, detail=str(exc))
    raise exc


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.get("/especialidades")
def especialidades():
    return [
        {"especialidad": especialidad, "duracion_min": duracion}
        for especialidad, duracion in DURACIONES.items()
    ]


@app.post("/citas", status_code=201)
def reservar(solicitud: SolicitudCita):
    try:
        cita = reservar_cita(**solicitud.model_dump())
        return cita_a_dict(cita)
    except (DatosNoValidos, SinDisponibilidad) as exc:
        raise traducir_error(exc) from exc


@app.delete("/citas/{cita_id}", status_code=204)
def cancelar(cita_id: int):
    try:
        cancelar_cita(cita_id)
    except (CitaNoEncontrada, OperacionNoPermitida) as exc:
        raise traducir_error(exc) from exc
    return Response(status_code=204)


@app.get("/pacientes/{telefono}/citas")
def historial(telefono: str):
    citas = consultar_historial(telefono)
    return [
        {
            **cita_a_dict(cita),
            "estado": cita.estado,
        }
        for cita in citas
    ]
