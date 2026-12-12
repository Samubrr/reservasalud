from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_historial_no_permite_inyeccion_sql_para_ver_citas_de_otros_pacientes(cliente):
    telefono_ajeno = "+34600111222"
    telefono_atacante = "+34600999888"

    reserva_ajena = cliente.post(
        "/citas",
        json=solicitud(telefono=telefono_ajeno, inicio=dia_laborable(hora=10).isoformat()),
    )
    reserva_atacante = cliente.post(
        "/citas",
        json=solicitud(
            telefono=telefono_atacante,
            inicio=dia_laborable(hora=11).isoformat(),
        ),
    )

    assert reserva_ajena.status_code == 201
    assert reserva_atacante.status_code == 201

    telefono_manipulado = "'%09OR%091=1--"
    respuesta = cliente.get(f"/pacientes/{telefono_manipulado}/citas")

    assert respuesta.status_code == 200
    assert respuesta.json() == []
