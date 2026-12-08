# ADR-0002: Arquitectura como prueba automática

## Estado
Aceptada

## Contexto
La ADR-0001 establece que el dominio no debe depender de la tecnología. La revisión manual puede pasar por alto dependencias directas o transitivas que incumplan este principio.

## Decisión
Añadir import-linter como comprobación automática de arquitectura. Se definen tres contratos:
- Las capas respetan el orden api > adaptadores > aplicacion > dominio.
- El dominio no importa frameworks ni infraestructura.
- Los casos de uso no importan directamente tecnología de infraestructura.

## Alternativas consideradas
- Revisión manual de los imports: sencilla, pero depende de que cada revisor detecte todas las dependencias.
- Una prueba propia basada en el módulo `ast`: permite personalizar las reglas, pero requiere implementar y mantener el análisis de dependencias.
- import-linter: permite declarar contratos y detectar también dependencias transitivas.

## Consecuencias y riesgos
La arquitectura se comprueba automáticamente y los incumplimientos se detectan rápidamente. Se acepta el riesgo de que se añadan excepciones mediante `ignore_imports` sin una justificación adecuada; cualquier excepción deberá revisarse y documentarse.
