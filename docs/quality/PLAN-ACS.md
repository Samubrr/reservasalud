# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-06 | Equipo de prácticas | Primera versión del plan de ACS para el Lab 2. |

## 1. Propósito, alcance y contexto  ·  Lab 2
`citas-api` es el servicio de ReservaSalud que permite gestionar reservas, cancelaciones e historial de citas. Lo utilizan los pacientes y el personal o servicio que consulta la información de citas.

La línea base de la Parte C identifica los siguientes aspectos relevantes:
- 622 líneas de código.
- 9 vulnerabilidades detectadas por SonarQube Cloud.
- 18 incidencias de fiabilidad.
- Ratio de deuda técnica: 0,2 % (36 minutos).
- Complejidad ciclomática de `reservar`: 13.
- Hotspot SQL Injection en `ServicioCitas.historial()`, clasificado como Blocker.
- Concentración de cambios en `servicio_citas.py`: 8 de 10 cambios atribuibles a una persona (80 %).

### Requisitos de calidad

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8. | Semgrep y Trivy en G1; SonarQube Cloud en G2. |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en `main`. | `import-linter` en G0 y G1. |
| RC-3 | Mantenibilidad · Capacidad para ser probado (testability) | El 100 % de los casos de rechazo de reserva y cancelación identificados en la Parte B tendrá una prueba automatizada. | Comparación de los casos de rechazo documentados con las pruebas automatizadas; informe de pruebas. |
| RC-4 | Fiabilidad · Corrección | En el Lab 5, al menos el 95 % de las solicitudes válidas de reserva deberá completarse correctamente bajo una carga de prueba acordada. | Prueba de integración/carga e informe de resultados del Lab 5. |
| RC-5 | Eficiencia de desempeño · Comportamiento temporal | En el Lab 5, el percentil 95 del tiempo de respuesta de `POST /citas` será inferior a 500 ms bajo una carga de prueba acordada. | Medición de latencia e informe de resultados del Lab 5. |

## 2. Marco normativo  ·  Lab 2
### RGPD

ReservaSalud trata datos personales y datos relativos a la salud, por lo que las pruebas y los registros deben utilizar datos ficticios o anonimizados. No se incluirán datos reales de pacientes en evidencias, incidencias ni prompts enviados a herramientas de IA. El acceso a los datos deberá limitarse a quienes lo necesiten.

### CRA / NIS2

Se toma como referencia la normativa europea de ciberseguridad aplicable a productos y servicios digitales. La elección entre CRA y NIS2 y su aplicabilidad concreta se justificará según el análisis realizado en la Práctica 2. En este plan se consideran relevantes la gestión de vulnerabilidades, la seguridad durante el desarrollo y la respuesta ante incidencias.

### AI Act

La funcionalidad de sugerencia de huecos mediante IA se considera inicialmente de riesgo mínimo, siguiendo el plan de referencia del Tema 3 (§3.8.4, pág. 154). Esta clasificación es provisional y se revisará en el Lab 3. La IA no debe recibir datos personales reales para generar sugerencias.

## 3. Organización y roles  ·  Lab 2
### Matriz RACI

R = realiza la tarea; A = responde por la decisión; C = consultado; I = informado.

| Actividad | Autor del cambio | Revisor asignado | Profesor (Tech Lead) |
|---|---|---|---|
| Preparar cambios y pruebas | R | C | I |
| Revisar el Pull Request | C | R | I |
| Aprobar decisiones de arquitectura y calidad | C | C | A |
| Resolver comentarios de revisión | R | C | I |
| Aceptar excepciones a los criterios de calidad | C | C | A |

El revisor asignado se solicita en cada Pull Request. Las decisiones y excepciones relevantes quedan registradas en el PR o en una ADR, según corresponda.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2
### Estándares

- Los cambios se registran mediante Pull Request; no se trabaja directamente sobre `main`.
- Los mensajes de commit siguen Conventional Commits.
- El código debe respetar las reglas de estilo y análisis estático configuradas en el repositorio.
- Los cambios relevantes de arquitectura se documentan mediante ADR.
- Las pruebas y la documentación se actualizan cuando el cambio lo requiere.

### Definition of Done de un Pull Request

Un Pull Request se considera terminado cuando:

1. Está enlazado a un Issue.
2. Tiene un título y commits que siguen Conventional Commits.
3. Ha sido revisado y aprobado por el revisor asignado.
4. Los Quality Gates aplicables pasan y no quedan fallos sin resolver.
5. Las pruebas de caracterización y las pruebas correspondientes al cambio pasan.
6. La documentación y las evidencias necesarias están actualizadas.
7. El uso de IA, si lo hubo, cumple la declaración y las condiciones de `docs/lab2-ia.md`.
8. Los comentarios de revisión están resueltos antes de fusionar.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3
### Pirámide de pruebas (inicio · Lab 2)

Se seguirá una pirámide de pruebas con mayor cantidad de pruebas unitarias, un nivel intermedio de pruebas de integración y un conjunto reducido de pruebas de extremo a extremo.

- **Pruebas unitarias:** verificarán las reglas de negocio de reserva y cancelación de forma aislada, incluyendo los casos de rechazo identificados en la Parte B.
- **Pruebas de integración:** comprobarán la interacción del servicio con PostgreSQL y las dependencias externas, utilizando entornos controlados o dobles de prueba cuando corresponda.
- **Pruebas de extremo a extremo:** comprobarán los flujos principales de la API, como reservar, consultar y cancelar una cita.

Se priorizarán datos ficticios y reproducibles. La definición de cobertura, pruebas de mutación, datos y entornos se completará en el Lab 3.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)
| Gate | Estado | Criterio | Umbral | Acción | Responsable | Evidencia |
|---|---|---|---|---|---|---|
| G0 · Pre-commit | En implantación (Lab 2) | Comprobaciones locales de formato, estilo y contratos de arquitectura. | Todas las comprobaciones configuradas deben pasar. | Hard: impedir el commit si falla una comprobación. | Autor | Salida de pre-commit y configuración del repositorio. |
| G1 · CI | En implantación (Lab 2) | Pruebas y análisis estático; detección de vulnerabilidades y secretos. | Pruebas correctas; sin secretos detectados ni vulnerabilidades altas/críticas fuera del plazo de §8. | Hard para fallos de pruebas y secretos; las vulnerabilidades se gestionan según §8. | Autor y CI | Ejecución del workflow y resultados de las herramientas. |
| G2 · Análisis de calidad | En implantación (Lab 2) | Análisis de calidad y seguridad en SonarQube Cloud. | Sin nuevas incidencias bloqueantes; mantener visibles las métricas de la línea base. | Hard para condiciones de calidad configuradas; seguimiento de los demás hallazgos. | Autor y revisor | Resultado del análisis de SonarQube Cloud. |
| G3 · Pull Request | En implantación (Lab 2) | Revisión del cambio y aprobación antes de fusionar. | PR enlazado a un Issue, aprobado por el revisor y con comentarios resueltos. | Hard: no fusionar hasta cumplir los criterios. | Revisor asignado | PR, aprobación y conversación de revisión. |
| G4 · Seguridad de despliegue | Planificado | Verificaciones de seguridad previas al despliegue. | Se definirán en el Lab 4. | Se definirá en el Lab 4. | Se definirá en el Lab 4. | Evidencias del pipeline de despliegue (Lab 4). |
| G5 · Pruebas ampliadas | Planificado (Lab 3) | Pruebas ampliadas, incluyendo los tipos y medidas que se definan en el Lab 3. | Se definirá en el Lab 3. | Se definirá en el Lab 3. | Autor y revisor | Informes de pruebas del Lab 3. |
| G6 · SLO | Planificado (Lab 5) | Comprobación de los SLO y presupuesto de error. | Se definirá en el Lab 5. | Se definirá en el Lab 5. | Se definirá en el Lab 5. | Panel e informe de medición del Lab 5. |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4
### Plazos de corrección por severidad

| Severidad | Plazo máximo de corrección |
|---|---|
| Crítica | 48 horas |
| Alta | 7 días |
| Media | 30 días |

Ante una vulnerabilidad con explotación activa, se emitirá una alerta en menos de 24 horas al responsable de seguridad (CISO).

### Controles de seguridad previstos al finalizar el Lab 2

- **G0 · Pre-commit:** comprobaciones locales configuradas en el repositorio.
- **G1 · CI:** análisis de secretos y vulnerabilidades con Semgrep y Trivy, junto con las pruebas.
- **G2 · SonarQube Cloud:** análisis de calidad y seguridad.
- **Gestión de vulnerabilidades:** los hallazgos se registran, clasifican por severidad y corrigen dentro de los plazos establecidos.

Los controles ejecutables se mantienen en la configuración del repositorio y en los workflows; este plan describe los criterios y plazos.

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5
### Línea base · Parte C

| Métrica | Línea base (Parte C) | v1.0.0 |
|---|---:|---|
| Líneas de código (ncloc) | 622 | |
| Vulnerabilidades detectadas por SonarQube Cloud | 9 | |
| Incidencias de fiabilidad | 18 | |
| Deuda técnica | 36 minutos | |
| Ratio de deuda técnica | 0,2 % | |
| Complejidad ciclomática de `reservar` | 13 | |
| Hotspot SQL Injection en `ServicioCitas.historial()` | 1 (Blocker) | |
| Cambios en `servicio_citas.py` atribuibles a la autora con más cambios | 8 de 10 (80 %) | |

Las métricas se utilizarán para evaluar la evolución del producto y del proceso, no para evaluar el rendimiento individual de las personas. En el Lab 5 se completarán los indicadores y objetivos de calidad correspondientes.

## 13. Riesgos  ·  Lab 2
| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Vulnerabilidad SQL Injection en `ServicioCitas.historial()` que permita acceder a citas de otros pacientes. | Alta | Crítico: exposición de datos personales y de salud. | Corregir mediante consultas parametrizadas; añadir pruebas de regresión y mantener el hallazgo registrado hasta verificar la corrección. |
| Concentración del conocimiento y de los cambios en `servicio_citas.py` (80 % de los cambios atribuidos a una persona). | Media | Alto: retrasos o bloqueo si esa persona no está disponible. | Revisiones por pares, documentación de decisiones mediante ADR y reparto progresivo del mantenimiento. |
| Complejidad elevada de `reservar` (V(G)=13), que dificulte el mantenimiento y la cobertura de pruebas. | Alta | Alto: mayor probabilidad de defectos y regresiones. | Añadir pruebas de caracterización y valorar dividir la función en unidades más pequeñas durante la refactorización. |
| Incidencias de fiabilidad detectadas en la línea base de SonarQube Cloud. | Media | Alto: posibles fallos en el servicio. | Revisar y priorizar las incidencias, corregirlas y comprobar el resultado con análisis y pruebas posteriores. |

## 14. Mejora continua y revisión  ·  Lab 2
### Revisión del plan

El plan se revisará trimestralmente y también cuando un cambio relevante de arquitectura, seguridad o calidad lo haga necesario.

Las modificaciones se tramitarán mediante Pull Request. El profesor, en el rol de Tech Lead, aprobará el plan; el revisor asignado comprobará los cambios y podrá solicitar ajustes.

El historial de versiones y las decisiones quedarán registrados en Git, mediante los Pull Requests y las ADR correspondientes.
