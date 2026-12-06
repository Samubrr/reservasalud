Herramienta: GitHub Copilot Chat | Fecha: 06/12/2026 | Contexto: chat en VS Code
Read , lines 1 to 208
Completed with input: {
  "path": "/home/sbernabeu/proyectos/reservasalud/src/citas_api/servicio_citas.py",
  "view_range": [
    1,
    208
  ]
}

Ran terminal command: nl -ba /home/sbernabeu/proyectos/reservasalud/src/citas_api/servicio_citas.py

## Revisión de `servicio_citas.py`

### Hallazgos

1. **[L99–121] — Alta — Integridad / concurrencia.** La comprobación de disponibilidad y la inserción no son atómicas frente a otras reservas concurrentes. Dos transacciones pueden elegir al mismo profesional y crear citas solapadas.  
   **Cambio propuesto:** proteger la asignación en la base de datos —por ejemplo, con una restricción de exclusión para citas activas solapadas en PostgreSQL— y manejar el conflicto como respuesta 409. Un bloqueo apropiado durante la asignación también puede ser necesario.

2. **[L145–163, L178–187] — Alta — Seguridad / autorización.** La cancelación acepta solo un `cita_id` y el historial solo un teléfono. Si las rutas no comprueban identidad y autorización antes de llamar al servicio, se puede cancelar una cita ajena o consultar datos de salud asociados a un teléfono conocido.  
   **Cambio propuesto:** verificar autorización por usuario/paciente en cada operación y no tratar el ID o el teléfono como credenciales. Confirmar que esta protección existe en las rutas y añadir pruebas de acceso cruzado.

3. **[L76–80, L155–157] — Media — Manejo de fechas.** Se aceptan fechas con zona horaria mediante `fromisoformat`, pero se comparan con `datetime.now()` sin zona. Una fecha con offset puede provocar `TypeError` y un error 500; además, la base de datos usa `TIMESTAMP` sin zona.  
   **Cambio propuesto:** definir una política única (por ejemplo, exigir fechas con zona, normalizar a UTC y persistir con tipo consciente de zona) y validarla en entrada y comparaciones.

4. **[L86–91] — Media — Regla de negocio.** Solo se valida la hora de inicio. Una cita que empieza a las 19:30 puede terminar después del cierre. Además, `DURACIONES` no se usa para calcular el fin: la duración está duplicada en una condición aparte.  
   **Cambio propuesto:** calcular `fin` desde `DURACIONES` y validar que `fin` no exceda el horario de cierre.

5. **[L84–85] — Baja — Validación.** La comprobación de intervalo ignora los microsegundos: por ejemplo, `08:00:00.500000` pasa como si empezara exactamente a las 08:00.  
   **Cambio propuesto:** exigir `inicio.microsecond == 0`, además de validar minutos y segundos.

6. **[L133–143, L161–176] — Media — Fiabilidad / consistencia.** La reserva o cancelación se confirma en la base de datos antes de enviar el SMS. Si SMTP falla, el cliente recibe un error aunque la operación ya se haya aplicado; un reintento puede duplicar reservas o generar un segundo fallo de cancelación.  
   **Cambio propuesto:** registrar notificaciones pendientes en una outbox transaccional y procesarlas con reintentos; hacer las operaciones idempotentes. Usar también un gestor de contexto para cerrar SMTP si el envío falla.

7. **[L31–38, L40–65] — Media — Diseño / despliegue.** El constructor crea el motor y ejecuta DDL y carga inicial de datos. Esto acopla la creación del servicio con el estado de la base de datos y hace que el inicio de varias instancias pueda sembrar profesionales duplicados: no hay unicidad ni inserción atómica.  
   **Cambio propuesto:** mover el esquema a migraciones y la carga inicial a un proceso controlado e idempotente, con una restricción única adecuada.

8. **[L33–35] — Media — Seguridad / configuración segura.** Si falta `DATABASE_URL`, el servicio usa credenciales conocidas como valor predeterminado. Un despliegue mal configurado podría arrancar con credenciales inseguras en vez de fallar explícitamente.  
   **Cambio propuesto:** requerir la variable en producción y permitir el valor por defecto únicamente mediante una configuración de desarrollo explícita.

9. **[L151–163] — Media — Concurrencia.** Dos solicitudes de cancelación simultáneas pueden leer la cita como activa y ambas actualizarla y enviar el aviso.  
   **Cambio propuesto:** actualizar con condición `estado = 'activa'` y comprobar cuántas filas se modificaron, o bloquear la fila durante la lectura y la actualización.

10. **[L190–194] — Baja — Rendimiento.** `historial` ejecuta una consulta adicional por cada cita para obtener el profesional (N+1).  
    **Cambio propuesto:** obtener el nombre con un `JOIN` en la consulta original.

11. **[L67–79] — Media — Robustez / contrato de entrada.** `datos.get("inicio", "")` solo convierte `ValueError` en 422. Si el valor es `None` u otro tipo no textual, `fromisoformat` puede lanzar `TypeError` y producir un error 500. El método tampoco declara el tipo esperado de `datos`.  
    **Cambio propuesto:** validar la entrada con un modelo tipado (por ejemplo, un modelo Pydantic en la frontera de la API) y traducir errores de formato al error 422 estándar.

12. **[L29–40, L67, L145, L178] — Baja — Mantenibilidad / tipado.** La clase concentra acceso a datos, reglas de disponibilidad, configuración, creación de esquema y envío de notificaciones; además, los métodos carecen de anotaciones de entrada y retorno. Esto dificulta probar reglas por separado y detectar errores estáticamente.  
    **Cambio propuesto:** separar esas responsabilidades siguiendo el diseño ya usado por el proyecto y añadir tipos explícitos, comenzando por el contrato de entrada y los retornos públicos.

### Pruebas que conviene exigir

Añadir pruebas para reservas simultáneas con intervalos solapados; fechas con y sin zona y entradas mal tipadas; citas que terminan después del cierre; dos cancelaciones concurrentes; y fallos SMTP tras reservar o cancelar. Para las rutas, comprobar que un usuario no puede consultar ni cancelar citas ajenas. Con las pruebas de base de datos, usar PostgreSQL si se depende de sus restricciones o bloqueos específicos.