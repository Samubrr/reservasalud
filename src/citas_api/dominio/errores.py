class ErrorDeDominio(Exception):
    """Error base para las reglas de negocio."""


class DatosNoValidos(ErrorDeDominio):
    """Los datos de una solicitud no son válidos."""


class SinDisponibilidad(ErrorDeDominio):
    """No hay disponibilidad para la cita solicitada."""


class CitaNoEncontrada(ErrorDeDominio):
    """La cita solicitada no existe."""


class OperacionNoPermitida(ErrorDeDominio):
    """La operación no está permitida según las reglas de negocio."""
