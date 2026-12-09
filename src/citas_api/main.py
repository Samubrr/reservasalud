"""Punto de entrada de la API HTTP de citas de ReservaSalud."""

import os

from sqlalchemy import create_engine

from citas_api.adaptadores.inicializar_bd import inicializar_bd
from citas_api.adaptadores.notificador_smtp import NotificadorSMTP
from citas_api.adaptadores.reloj_sistema import RelojSistema
from citas_api.adaptadores.repositorio_sql import RepositorioCitasSQL
from citas_api.api.app import crear_app

DATABASE_URL = os.environ["DATABASE_URL"]

engine = create_engine(DATABASE_URL)
inicializar_bd(engine)

repo = RepositorioCitasSQL(engine)
notificador = NotificadorSMTP()
reloj = RelojSistema()

app = crear_app(repo, notificador, reloj)
