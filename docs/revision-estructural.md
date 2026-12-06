# Parte F — Revisión estructural y revisión con IA

## F.1 — Nuestra revisión estructural

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---:|---|---|
| SRP — demasiadas responsabilidades | 29–38, 40–65, 67–143, 145–176, 178–207 | Alta | `issue (blocking):` ServicioCitas gestiona configuración, creación de tablas, reglas de reserva y cancelación, acceso a datos, envío de avisos y formato de respuestas. Son motivos distintos para cambiar. Propongo separar casos de uso, persistencia y notificaciones. |
| DIP — dependencias concretas creadas dentro del servicio | 30–38, 134, 175 | Media | `suggestion (non-blocking):` La clase crea directamente el motor SQLAlchemy y abre conexiones SMTP. Esto dificulta sustituir esas dependencias en pruebas. Propongo recibirlas mediante el constructor o abstraerlas tras interfaces/adaptadores. |
| OCP / duplicación de la duración | 15, 89–92 | Media | `issue (non-blocking):` Existe `DURACIONES`, pero `reservar` no la consulta: vuelve a decidir la duración con un `if` que solo distingue cardiología del resto. Al añadir una especialidad habría que modificar esta lógica y podría haber dos fuentes de verdad. Propongo calcular `fin` usando `DURACIONES[esp]`. |
| DRY — envío de avisos repetido | 124–135, 165–176 | Baja | `suggestion (non-blocking):` La construcción del mensaje y el envío SMTP aparecen tanto en reservar como en cancelar, con diferencias en el texto. Propongo extraer una función o componente de notificaciones que reciba los datos del aviso. |
| La lógica de servicio depende de HTTP | 70–76, 80–88, 113–114, 152–160 | Media | `thought (non-blocking):` `ServicioCitas` lanza `HTTPException`, por lo que las reglas de negocio conocen FastAPI y sus códigos HTTP. Si se quisiera reutilizar el servicio desde otra interfaz, habría que conservar esa dependencia. Propongo usar excepciones de dominio y traducirlas a HTTP en la capa API. |

## F.2 — Revisión realizada por IA

Se solicitó a un asistente de IA una revisión del archivo `servicio_citas.py` con el siguiente prompt:

> Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request. Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja) y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.

La revisión generada se conserva íntegra en `docs/evidencias/lab2/E8_revision-ia.md`.

## F.3 — Auditoría de la revisión de IA

| Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|
| La clase ServicioCitas acumula responsabilidades de configuración, persistencia, reglas de negocio y notificaciones. | Correcto | En las líneas 29–38 configura el motor y SMTP; en 40–65 crea tablas; en 67–143 reserva; en 145–176 cancela y envía avisos; y en 178–207 consulta el historial. |
| El motor SQLAlchemy se crea dentro del constructor. | Correcto | Las líneas 30–36 leen `DATABASE_URL`, llaman a `create_engine(url)` y guardan el resultado en `self.engine`. |
| El servicio abre conexiones SMTP directamente. | Correcto | Las líneas 134–135 y 175–176 crean `smtplib.SMTP`, envían el mensaje y llaman a `quit()`. |
| La duración de las citas está duplicada o puede quedar desincronizada. | Correcto | `DURACIONES` está definida en la línea 15, pero en las líneas 89–92 la duración se decide mediante un `if` independiente. |
| La lógica de negocio depende de excepciones HTTP de FastAPI. | Correcto | `HTTPException` se importa en la línea 12 y se lanza en las validaciones y errores de reserva/cancelación, por ejemplo en las líneas 70–76 y 113–114. |
| El envío de avisos está repetido en reserva y cancelación. | Correcto | La construcción y envío del mensaje aparece en las líneas 124–135 y vuelve a aparecer en las líneas 165–176. |
| El método `historial` realiza una consulta adicional por cada cita para obtener el nombre del profesional. | Correcto | Las líneas 190–195 recorren `filas` y ejecutan un `SELECT nombre FROM profesionales` para cada resultado. |
| La consulta de historial concatena directamente el teléfono recibido y permite inyección SQL. | Alucinación | En las líneas 183–187 la consulta utiliza `WHERE telefono = :telefono` y pasa el valor mediante `{"telefono": tel}`. La prueba de seguridad `tests/caracterizacion/test_seguridad.py` comprueba que una entrada de inyección no devuelve citas ajenas. |
| El método `reservar` comprueba que la especialidad exista antes de calcular la duración. | Correcto | Las líneas 68–71 consultan `DURACIONES` y rechazan especialidades que no estén en ella con un `HTTPException` 422. |
| El método `cancelar` comprueba que la cita exista, esté activa y cumpla el plazo de cancelación. | Correcto | Las comprobaciones aparecen en las líneas 152–160: cita inexistente, estado distinto de activa, cita pasada y menos de 24 horas de antelación. |

### Comparación entre las dos revisiones

Nuestra revisión identificó la acumulación de responsabilidades, la creación directa de dependencias, la duplicación del cálculo de duración, el envío de avisos repetido y la dependencia de HTTP en la lógica del servicio.

La revisión de IA también señaló esos problemas y añadió la consulta adicional por cada cita en `historial`. Esta observación es comprobable en el código, aunque la conveniencia de cambiarla depende de factores como el volumen de citas y los requisitos de rendimiento.

La IA también puede producir afirmaciones incorrectas. En particular, afirmar que la consulta de historial concatena el teléfono y permite inyección SQL sería falso para el código revisado: la consulta está parametrizada y la prueba de seguridad verifica el comportamiento esperado.

Las pruebas de caracterización y la inspección de las líneas citadas permiten comprobar las afirmaciones de la IA en lugar de aceptarlas sin revisión. Sin esas pruebas, habría sido necesario reproducir y verificar manualmente cada afirmación, con mayor riesgo de aceptar una conclusión errónea.
## F.3 — Auditoría de la revisión de IA

| Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|
| La comprobación de disponibilidad y la inserción podrían permitir reservas solapadas concurrentes. | Correcto | En las líneas 99–121 se consulta si el profesional está ocupado y después se inserta la cita. No se observa un bloqueo o restricción que impida que dos transacciones concurrentes superen la comprobación. |
| La cancelación por `cita_id` y el historial por teléfono podrían permitir acceso a citas ajenas si las rutas no comprueban autorización. | Discutible | El comentario está condicionado a cómo estén implementadas las rutas. Este archivo no permite confirmar si la API autentica y autoriza antes de llamar al servicio; habría que revisar las rutas y sus pruebas. |
| Las fechas con zona horaria pueden compararse con `datetime.now()` sin zona y provocar un error. | Correcto | En las líneas 77–81 se convierte la fecha con `datetime.fromisoformat` y se compara con `datetime.now()`. Una fecha con zona es incompatible en comparación con una fecha sin zona. |
| La duración está duplicada y una cita puede terminar después del cierre. | Correcto | `DURACIONES` está definida en la línea 15, pero las líneas 89–92 calculan la duración mediante una condición independiente. Las líneas 86–88 validan solo la hora de inicio. |
| La validación del intervalo no comprueba los microsegundos. | Correcto | Las líneas 84–85 comprueban minutos y segundos, pero no `inicio.microsecond`. |
| Si falla SMTP después de guardar o cancelar, la operación de base de datos ya puede haberse aplicado. | Correcto | La transacción de reserva termina antes del envío SMTP (líneas 93–121 y 133–135). En cancelar, la actualización termina antes del envío (líneas 147–163 y 175–176). |
| Crear tablas y cargar profesionales al construir el servicio puede causar problemas al iniciar varias instancias. | Discutible | Las líneas 30–38 llaman a `crear_tablas` y las líneas 60–65 insertan profesionales si el recuento es cero. El posible duplicado en arranques concurrentes depende de la concurrencia y de las restricciones del esquema. |
| El valor predeterminado de `DATABASE_URL` contiene credenciales conocidas. | Correcto | Las líneas 32–35 muestran el valor predeterminado con usuario y contraseña `reservasalud`. El riesgo depende de que ese valor pueda usarse en producción. |
| Dos cancelaciones concurrentes podrían procesar la misma cita y enviar avisos duplicados. | Correcto | Las líneas 147–163 leen el estado y luego actualizan la cita, sin bloqueo visible ni actualización condicional por estado. El aviso se envía después, en las líneas 175–176. |
| `historial` ejecuta una consulta adicional por cada cita para obtener el nombre del profesional. | Correcto | Las líneas 190–195 recorren las citas y ejecutan un `SELECT nombre` por cada fila: patrón N+1. |
| `fromisoformat` puede lanzar `TypeError` si `inicio` no es texto, pero solo se captura `ValueError`. | Correcto | Las líneas 77–80 capturan únicamente `ValueError`; no validan previamente el tipo de `datos["inicio"]`. |
| La clase concentra responsabilidades y los métodos carecen de anotaciones de tipos. | Correcto | La clase reúne configuración, persistencia, reglas de reserva/cancelación, notificaciones e historial (líneas 29–207). Los métodos mostrados no tienen anotaciones de parámetros ni de retorno. |

### Comparación entre las dos revisiones

Nuestra revisión detectó la acumulación de responsabilidades, la creación directa de dependencias, la duplicación del cálculo de duración, el envío de avisos repetido y la dependencia de excepciones HTTP en el servicio.

La IA coincidió en varios problemas y añadió observaciones sobre concurrencia, fechas con zona horaria, microsegundos, posibles fallos SMTP después de confirmar la operación y el patrón N+1 en el historial.

La IA no señaló la inyección SQL en su revisión. En el código actual, la consulta de historial está parametrizada en las líneas 183–187, y la prueba de seguridad del apartado E comprobó que una entrada de inyección no devuelve citas ajenas.

Las pruebas de caracterización permiten comprobar las afirmaciones de la IA en lugar de aceptarlas sin revisión. Sin ellas, habría que verificar manualmente cada observación mediante inspección del código, pruebas y revisión de las rutas.
