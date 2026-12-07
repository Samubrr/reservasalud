"""Adaptador SQLAlchemy para el repositorio de citas."""

from sqlalchemy import Engine, text

from citas_api.dominio.modelos import Cita, Profesional


class RepositorioCitasSQL:
    def __init__(self, engine: Engine):
        self._engine = engine

    @staticmethod
    def _convertir(fila) -> Cita:
        profesional = Profesional(
            id=fila.profesional_id,
            nombre=fila.nombre,
            especialidad=fila.especialidad,
        )
        return Cita(
            id=fila.id,
            profesional=profesional,
            paciente=fila.paciente,
            telefono=fila.telefono,
            especialidad=fila.especialidad,
            inicio=fila.inicio,
            fin=fila.fin,
            estado=fila.estado,
        )

    def profesionales_de(self, especialidad: str) -> list[Profesional]:
        with self._engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT id, nombre, especialidad FROM profesionales "
                    "WHERE especialidad = :especialidad ORDER BY id"
                ),
                {"especialidad": especialidad},
            ).all()

        return [
            Profesional(id=f.id, nombre=f.nombre, especialidad=f.especialidad)
            for f in filas
        ]

    def citas_activas_de(self, profesional_id: int) -> list[Cita]:
        with self._engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre, c.paciente, "
                    "c.telefono, c.especialidad, c.inicio, c.fin, c.estado "
                    "FROM citas c JOIN profesionales p "
                    "ON p.id = c.profesional_id "
                    "WHERE c.profesional_id = :profesional_id "
                    "AND c.estado = 'activa' ORDER BY c.inicio"
                ),
                {"profesional_id": profesional_id},
            ).all()

        return [self._convertir(f) for f in filas]

    def guardar(self, cita: Cita) -> Cita:
        with self._engine.begin() as conn:
            nuevo_id = conn.execute(
                text(
                    "INSERT INTO citas "
                    "(profesional_id, paciente, telefono, especialidad, inicio, fin) "
                    "VALUES (:profesional_id, :paciente, :telefono, "
                    ":especialidad, :inicio, :fin) RETURNING id"
                ),
                {
                    "profesional_id": cita.profesional.id,
                    "paciente": cita.paciente,
                    "telefono": cita.telefono,
                    "especialidad": cita.especialidad,
                    "inicio": cita.inicio,
                    "fin": cita.fin,
                },
            ).scalar_one()

        return Cita(
            id=nuevo_id,
            profesional=cita.profesional,
            paciente=cita.paciente,
            telefono=cita.telefono,
            especialidad=cita.especialidad,
            inicio=cita.inicio,
            fin=cita.fin,
            estado=cita.estado,
        )

    def obtener(self, cita_id: int) -> Cita | None:
        with self._engine.connect() as conn:
            fila = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre, c.paciente, "
                    "c.telefono, c.especialidad, c.inicio, c.fin, c.estado "
                    "FROM citas c JOIN profesionales p "
                    "ON p.id = c.profesional_id WHERE c.id = :id"
                ),
                {"id": cita_id},
            ).first()

        return self._convertir(fila) if fila is not None else None

    def actualizar(self, cita: Cita) -> None:
        with self._engine.begin() as conn:
            conn.execute(
                text("UPDATE citas SET estado = :estado WHERE id = :id"),
                {"estado": cita.estado, "id": cita.id},
            )

    def historial(self, telefono: str) -> list[Cita]:
        with self._engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre, c.paciente, "
                    "c.telefono, c.especialidad, c.inicio, c.fin, c.estado "
                    "FROM citas c JOIN profesionales p "
                    "ON p.id = c.profesional_id "
                    "WHERE c.telefono = :telefono ORDER BY c.inicio"
                ),
                {"telefono": telefono},
            ).all()

        return [self._convertir(f) for f in filas]
