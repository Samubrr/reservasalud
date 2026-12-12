from datetime import datetime

from citas_api.dominio.modelos import Cita, Profesional


class RepositorioCitasEnMemoria:
    """Doble de prueba del repositorio de citas."""

    def __init__(self, profesionales: list[Profesional] | None = None):
        self.profesionales = profesionales or []
        self.citas: list[Cita] = []
        self._siguiente_id = 1

    def profesionales_de(self, especialidad: str) -> list[Profesional]:
        return [
            profesional
            for profesional in self.profesionales
            if profesional.especialidad == especialidad
        ]

    def citas_activas_de(self, profesional_id: int) -> list[Cita]:
        return [
            cita
            for cita in self.citas
            if cita.profesional.id == profesional_id and cita.estado == "activa"
        ]

    def guardar(self, cita: Cita) -> Cita:
        cita_guardada = Cita(
            id=self._siguiente_id,
            profesional=cita.profesional,
            paciente=cita.paciente,
            telefono=cita.telefono,
            especialidad=cita.especialidad,
            inicio=cita.inicio,
            fin=cita.fin,
            estado=cita.estado,
        )
        self._siguiente_id += 1
        self.citas.append(cita_guardada)
        return cita_guardada

    def obtener(self, cita_id: int) -> Cita | None:
        return next((cita for cita in self.citas if cita.id == cita_id), None)

    def actualizar(self, cita: Cita) -> None:
        for indice, existente in enumerate(self.citas):
            if existente.id == cita.id:
                self.citas[indice] = cita
                return

    def historial(self, telefono: str) -> list[Cita]:
        return sorted(
            [
                cita
                for cita in self.citas
                if cita.telefono.replace(" ", "") == telefono.replace(" ", "")
            ],
            key=lambda cita: cita.inicio,
        )


class NotificadorEnMemoria:
    """Doble de prueba que guarda los mensajes enviados."""

    def __init__(self):
        self.mensajes: list[tuple[str, str, str]] = []

    def enviar(self, telefono: str, asunto: str, texto: str) -> None:
        self.mensajes.append((telefono, asunto, texto))


class RelojFijo:
    """Doble de prueba que devuelve una fecha y hora controladas."""

    def __init__(self, instante: datetime):
        self.instante = instante

    def ahora(self) -> datetime:
        return self.instante

    def establecer(self, instante: datetime) -> None:
        self.instante = instante
