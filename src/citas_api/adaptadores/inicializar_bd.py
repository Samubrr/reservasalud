"""Inicialización del esquema y datos iniciales de ReservaSalud."""

from sqlalchemy import Engine, text


PROFESIONALES_INICIALES = [
    ("Dra. Lucía Ferrer", "cardiologia"),
    ("Dr. Andrés Molina", "cardiologia"),
    ("Dra. Carmen Ibáñez", "cardiologia"),
    ("Dr. Pablo Santos", "dermatologia"),
    ("Dra. Elena Vidal", "dermatologia"),
    ("Dr. Javier Ortega", "medicina_general"),
    ("Dra. Nuria Campos", "medicina_general"),
    ("Dr. Sergio Prieto", "medicina_general"),
]


def inicializar_bd(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE IF NOT EXISTS profesionales ("
                " id SERIAL PRIMARY KEY, nombre TEXT NOT NULL,"
                " especialidad TEXT NOT NULL)"
            )
        )
        conn.execute(
            text(
                "CREATE TABLE IF NOT EXISTS citas ("
                " id SERIAL PRIMARY KEY,"
                " profesional_id INTEGER NOT NULL REFERENCES profesionales(id),"
                " paciente TEXT NOT NULL, telefono TEXT NOT NULL,"
                " especialidad TEXT NOT NULL, inicio TIMESTAMP NOT NULL,"
                " fin TIMESTAMP NOT NULL, estado TEXT NOT NULL DEFAULT 'activa')"
            )
        )

        cantidad = conn.execute(
            text("SELECT count(*) FROM profesionales")
        ).scalar_one()

        if cantidad == 0:
            for nombre, especialidad in PROFESIONALES_INICIALES:
                conn.execute(
                    text(
                        "INSERT INTO profesionales (nombre, especialidad) "
                        "VALUES (:nombre, :especialidad)"
                    ),
                    {"nombre": nombre, "especialidad": especialidad},
                )
