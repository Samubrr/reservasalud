from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_cita_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    reserva = cliente.post("/citas", json=solicitud())
    assert reserva.status_code == 201
    cita_id = reserva.json()["id"]

    respuesta = cliente.delete(f"/citas/{cita_id}")

    assert respuesta.status_code == 204

    mensajes = buzon_sms.mensajes()
    assert len(mensajes) == 2
    assert mensajes[1]["asunto"] == "Cita cancelada"
    assert "se ha cancelado su cita" in mensajes[1]["texto"]


def test_cancelar_cita_dos_veces_devuelve_409(cliente):
    reserva = cliente.post("/citas", json=solicitud())
    assert reserva.status_code == 201
    cita_id = reserva.json()["id"]

    primera_cancelacion = cliente.delete(f"/citas/{cita_id}")
    segunda_cancelacion = cliente.delete(f"/citas/{cita_id}")

    assert primera_cancelacion.status_code == 204
    assert segunda_cancelacion.status_code == 409


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    respuesta = cliente.delete("/citas/99999")

    assert respuesta.status_code == 404


def test_cancelar_cita_libera_hueco_para_otra_reserva(cliente):
    datos = solicitud()

    primera = cliente.post("/citas", json=datos)
    segunda = cliente.post("/citas", json=datos)
    tercera_antes_de_cancelar = cliente.post("/citas", json=datos)

    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert tercera_antes_de_cancelar.status_code == 409

    cita_id = primera.json()["id"]
    cancelacion = cliente.delete(f"/citas/{cita_id}")

    assert cancelacion.status_code == 204

    tercera_despues_de_cancelar = cliente.post("/citas", json=datos)
    assert tercera_despues_de_cancelar.status_code == 201


def test_historial_ordenado_por_fecha_muestra_estado_de_cada_cita(cliente):
    telefono = "+34600111222"
    inicio_10 = dia_laborable(hora=10)
    inicio_11 = dia_laborable(hora=11)

    primera = cliente.post(
        "/citas",
        json=solicitud(telefono=telefono, inicio=inicio_11.isoformat()),
    )
    segunda = cliente.post(
        "/citas",
        json=solicitud(telefono=telefono, inicio=inicio_10.isoformat()),
    )

    assert primera.status_code == 201
    assert segunda.status_code == 201

    cancelacion = cliente.delete(f"/citas/{primera.json()['id']}")
    assert cancelacion.status_code == 204

    historial = cliente.get(f"/pacientes/{telefono}/citas")

    assert historial.status_code == 200
    citas = historial.json()
    assert len(citas) == 2
    assert citas[0]["inicio"] == inicio_10.isoformat()
    assert citas[0]["estado"] == "activa"
    assert citas[1]["inicio"] == inicio_11.isoformat()
    assert citas[1]["estado"] == "cancelada"


def test_historial_paciente_sin_citas_devuelve_lista_vacia(cliente):
    respuesta = cliente.get("/pacientes/+34600999888/citas")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_especialidades_devuelve_tres_especialidades_con_duracion(cliente):
    respuesta = cliente.get("/especialidades")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
