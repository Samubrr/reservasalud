# ADR-0001: Adoptar arquitectura hexagonal en `citas-api`

- **Estado:** propuesta
- **Fecha:** 2026-12-06
- **Decisores:** equipo de desarrollo; profesor en el rol de Tech Lead

## Contexto

La Parte C permitió identificar varios problemas de calidad en `citas-api`: la función `reservar` tiene una complejidad ciclomática de 13, se detectó una vulnerabilidad SQL Injection en `ServicioCitas.historial()` y el 80 % de los cambios registrados en `servicio_citas.py` se atribuyen a una sola persona.

Estos datos indican que conviene mejorar la separación de responsabilidades, facilitar las pruebas y reducir el acoplamiento entre la lógica de negocio y las dependencias externas, como la base de datos y los servicios de mensajería.

## Opciones consideradas

1. **Adoptar arquitectura hexagonal:** separar la lógica de negocio de las dependencias externas mediante puertos y adaptadores.
2. **Mantener capas clásicas sin inversión de dependencias:** conservar la estructura por capas, aunque la lógica de negocio siga dependiendo directamente de algunos servicios externos.
3. **No refactorizar y mantener el sistema actual:** añadir principalmente pruebas end-to-end, sin modificar la arquitectura.

## Decisión

Se propone adoptar arquitectura hexagonal en `citas-api`, separando la lógica de negocio de las dependencias externas mediante puertos y adaptadores.

Esta opción permitirá probar las reglas de negocio de forma aislada, sustituir las dependencias externas por dobles de prueba y facilitar el mantenimiento y la evolución del servicio. También permitirá abordar la refactorización de forma progresiva, apoyándose en pruebas de caracterización para preservar el comportamiento existente.

## Consecuencias

- **Positivas:**
  - Facilitará las pruebas unitarias de las reglas de reserva y cancelación sin depender de servicios externos.
  - Reducirá el acoplamiento entre la lógica de negocio y la infraestructura.
  - Hará más sencillo mantener y modificar el servicio.

- **Negativas (lo que aceptamos pagar):**
  - La refactorización requerirá tiempo y esfuerzo.
  - Será necesario adaptar o crear pruebas y definir los puertos y adaptadores.
  - Durante la transición habrá que comprobar que se conserva el comportamiento actual.

- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - Indicador: proporción de pruebas automatizadas de las reglas de negocio que pueden ejecutarse sin levantar PostgreSQL ni Mailpit.
  - Umbral: si, al terminar la refactorización, menos del 80 % de esas pruebas puede ejecutarse sin dichas dependencias, revisaremos la decisión y el diseño de los puertos y adaptadores.
