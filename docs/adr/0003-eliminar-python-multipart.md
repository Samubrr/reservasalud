# ADR-0003: Eliminar python-multipart, dependencia sin uso

- **Estado:** aceptada
- **Fecha:** 2026-12-08
- **Decisores:** equipo de desarrollo

## Contexto
La dependencia `python-multipart` estaba incluida en `requirements.in`, aunque no se utiliza en el código de la aplicación. La búsqueda de `multipart`, `Form(` y `UploadFile` en `src/` no encontró usos.

La dependencia presentaba vulnerabilidades detectadas por Trivy. Se comprobó que podía eliminarse y que, tras regenerar `requirements.txt`, desinstalarla e instalar las dependencias restantes, las pruebas finalizaron correctamente: `28 passed`.

## Opciones consideradas
1. Actualizar `python-multipart` a una versión sin las vulnerabilidades detectadas.
2. Eliminar `python-multipart`, ya que no se utiliza en el código.
3. Mantener la dependencia sin cambios.

## Decisión
Eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt` con `pip-compile`. Se elige esta opción porque la dependencia no tiene usos identificados y eliminarla evita mantener una dependencia innecesaria.

## Consecuencias
- **Positivas:** se reduce el número de dependencias y la superficie de ataque; se elimina la dependencia vulnerable sin añadir otra versión.
- **Negativas (lo que aceptamos pagar):** si en el futuro se necesita funcionalidad basada en formularios o cargas de archivos que requiera esta biblioteca, habrá que volver a añadirla y revisar sus dependencias y vulnerabilidades.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si alguna prueba o funcionalidad requiere `python-multipart` y falla por su ausencia, se revisará esta decisión. Umbral: cualquier prueba fallida atribuible a su eliminación.
