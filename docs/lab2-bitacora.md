# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)
Parte A: comprobaste las versiones del entorno (E1), verificaste que el intento de hacer push directamente a main fue rechazado (E2) y que el ruleset proteger-main estaba activo (E2b). También preparaste la declaración de uso de IA y sus evidencias.
B.1: levantaste los servicios de ReservaSalud y comprobaste que PostgreSQL estaba healthy y que la API y Mailpit estaban funcionando.
B.2 — Probé la creación de una cita, la consulta del historial y la recepción del SMS en Mailpit. La reserva respondió 201 (cita id 4), el historial respondió 200 y mostró la cita activa, y Mailpit recibió el SMS de confirmación. Generé la evidencia E3, que registra una segunda prueba (cita id 5), con código de salida 0.
B.3 — Probé tres solicitudes inválidas para comprobar las validaciones de reservar: una especialidad desconocida, la ausencia del teléfono y un teléfono no válido. Las tres fueron rechazadas con HTTP 422. Los mensajes obtenidos fueron “Especialidad desconocida”, “Field required” para el campo telefono y “Teléfono no válido”, respectivamente. No se crearon citas con estas pruebas.
### B.3 — Reglas de negocio

Revisé los métodos `reservar` y `cancelar` de `servicio_citas.py` e identifiqué sus condiciones de rechazo, códigos HTTP y mensajes.

Probé en `/docs` tres solicitudes inválidas por motivos distintos: especialidad desconocida, teléfono ausente y teléfono no válido. Las tres fueron rechazadas con HTTP 422.
B.4: dibujé el mapa de componentes de la reserva. Identifiqué tres dependencias externas de ServicioCitas —PostgreSQL, Mailpit y el reloj del sistema— y concluí que se pueden sustituir o simular para probar reservar sin arrancar Docker.
C.1 — Línea base de SonarQube Cloud en la rama main: 622 líneas de código, mantenibilidad A con 0 issues abiertos, deuda técnica de 36 minutos y ratio de deuda del 0,2 %. Se detectaron 9 incidencias de seguridad, 0 hotspots pendientes de revisión (100 % revisados) y 0,0 % de duplicaciones.

C.2 — La complejidad ciclomática calculada para `cancelar` es V(G) = 5, porque contiene cuatro decisiones y se aplica V(G) = P + 1. Ruff indica V(G) = 13 para `reservar`. Propongo un umbral de V(G) = 10 para el código nuevo, tomando como referencia el umbral predeterminado de Ruff. Las funciones que lo superen se revisarían para valorar si conviene dividirlas y facilitar su comprensión, mantenimiento y pruebas.

C.3 — `src/citas_api/servicio_citas.py` es el hotspot: tiene 10 cambios, suma de V(G) = 23 y puntuación 230. `src/citas_api/main.py` tiene 3 cambios, suma de V(G) = 5 y puntuación 15. Marta Ruiz realizó 8 de los 10 cambios de `servicio_citas.py` (80 %), lo que supone concentración de conocimiento y un bus factor bajo: si no está disponible, puede ser más difícil mantener o modificar el archivo. De los últimos 15 mensajes de commit, 7 siguen Conventional Commits.

C.4 — Cálculo del ratio de deuda técnica: L = 622 líneas, D = 36 minutos y c = 30 minutos por línea. Ratio = D / (c × L) = 36 / (30 × 622) = 36 / 18 660 ≈ 0,00193 = 0,193 %, aproximadamente 0,2 %, coincidiendo con SonarQube. La calificación de mantenibilidad es A porque el ratio está por debajo del 5 %. Esta calificación no refleja todos los riesgos de modificación: en C.2 `reservar` obtuvo V(G) = 13 y en C.3 `servicio_citas.py` fue el hotspot, con el 80 % de sus cambios realizados por una sola persona. Por tanto, el ratio bajo no elimina los riesgos de complejidad y concentración de conocimiento.

C.5 — La consulta normal devolvió la cita del teléfono solicitado, mientras que la petición manipulada devolvió citas de varios pacientes, confirmando una inyección SQL en `ServicioCitas.historial`. Se asignó severidad crítica por la exposición de datos de salud; el plazo de corrección es de 48 horas. SonarQube detectó la vulnerabilidad en C.1 y la clasificó como Blocker. Se creó un borrador privado de security advisory en GitHub. La vulnerabilidad queda sin corregir para abordarla mediante una prueba de regresión en la Parte E.

## Sesión 2 (Partes D a F)
### E.3 — Horario: partición de equivalencia y valores límite

Se creó `tests/caracterizacion/test_horario.py` para comprobar las clases de equivalencia y los valores límite del horario de reservas. Se probaron horas anteriores a la apertura, dentro del horario, posteriores al último inicio permitido, minutos no múltiplos de 15 y reservas en fin de semana.

También se comprobaron los límites de apertura (08:00) y último inicio permitido (19:30). La prueba adicional confirmó que una cita de cardiología a las 19:30 es aceptada y termina a las 20:15.

**Resultado:** 9 pruebas superadas.

### E.4 — Regla de cancelación con 24 horas de antelación

La implementación rechaza la cancelación cuando faltan menos de 24 horas para el inicio de la cita, devolviendo HTTP 409. Esta comprobación depende de la fecha y hora reales de ejecución, por lo que no se añadió en esta parte una prueba automatizada estable. Se retomará en la Parte G, donde se podrá controlar el tiempo.

### F.3 — Comparación entre las dos revisiones

Nuestra revisión detectó la inyección SQL mediante las pruebas de caracterización: comprobamos el comportamiento vulnerable y verificamos que la consulta parametrizada lo corregía. Copilot no identificó esta vulnerabilidad.

En cambio, Copilot señaló problemas que nuestra revisión inicial no había destacado, como posibles condiciones de carrera al reservar o cancelar citas, incompatibilidades con fechas que incluyen zona horaria, fallos de SMTP después de guardar los cambios y consultas N+1 en el historial. Contrastamos estas observaciones con el código y las clasificamos según la evidencia disponible.

Las pruebas de caracterización nos permitieron comprobar el comportamiento real del servicio y distinguir los defectos demostrables de las recomendaciones que dependían del contexto. No medimos cuánto tiempo habría llevado revisar todas las afirmaciones de Copilot sin esas pruebas, por lo que no podemos dar una cifra exacta; habría sido necesario inspeccionar el código y ejecutar comprobaciones específicas para cada observación.

## Sesión 3 (Partes G y H)
**Observación H.2 — Dependencias transitivas:** Al introducir una dependencia prohibida, también se rompe el contrato de los casos de uso aunque no se haya modificado `aplicacion/`. Esto ocurre porque el análisis considera las dependencias transitivas: una capa puede alcanzar una dependencia prohibida indirectamente a través de otros módulos. Por tanto, no basta con evitar imports directos; hay que controlar el grafo completo de dependencias entre capas.

## Sesión 4 (Partes I y J)

