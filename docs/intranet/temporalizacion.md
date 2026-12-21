# Intranet: temporalización

Planificación del desarrollo de la intranet de gestión docente, entregable de la **Fase 1 — Cimientos** de la memoria técnica (apartado 5.14). Complementa el [modelo de datos](modelo-datos.md).

> **Proyecto individual.** La memoria está pensada para parejas que se reparten los módulos. Este proyecto lo desarrolla una sola persona, por lo que se planifica el alcance completo con prioridades: lo imprescindible primero y las mejoras solo si hay margen.

## 1. Fechas de entrega

| Entrega | Fecha oficial | Estado a 20/12/2026 |
|---|---|---|
| Fase 1 — Cimientos | 31/10/2026 | ⚠️ Fuera de plazo. Núcleo hecho; faltan los puntos del apartado 3. |
| Fase 2 — Núcleo funcional | 30/11/2026 | ❌ Fuera de plazo. Sin empezar. |
| Fase 3 — Guardias y firma | 22/12/2026 | ❌ Vence en 2 días. Sin empezar. |
| Fase 4 — Integraciones | Sin definir | — |
| Entrega final | Sin definir | — |

El trabajo empezó con retraso (primer código el 26/11/2026), por lo que las fechas oficiales de las fases 1 a 3 no se pueden cumplir. El [apartado 4](#4-plan-de-recuperación) propone un calendario nuevo **pendiente de validar con el profesorado**.

## 2. Prioridades

| Prioridad | Significado |
|---|---|
| 🔴 Imprescindible | Requisito explícito de la memoria o base de otros módulos. Sin esto la fase no se da por entregada. |
| 🟠 Importante | Requisito de la memoria que puede entregarse con un alcance reducido. |
| 🟢 Mejora | La memoria lo trata como "en la medida de lo posible" o depende de servicios externos. Solo si hay margen. |

Cada módulo incluye: modelo e índices, endpoints con sus permisos, tests con pytest, pantalla en la PWA y documentación en el README.

## 3. Estado actual (20/12/2026)

**Hecho**

- Autenticación JWT con access y refresh token, rotación del refresh y sesiones revocables en MongoDB.
- Roles y permisos de la memoria (5.9.1), sincronizados desde el código.
- Alta y listado de usuarios, perfil propio y auditoría de login, logout y altas.
- 17 tests con pytest y smoke test contra MongoDB real.
- PWA con login y estructura de navegación de escritorio y móvil.
- Modelo de datos completo y esta temporalización.

**Pendiente para cerrar la Fase 1**

| Tarea | Prioridad |
|---|---|
| Gestión de usuarios: edición, varios roles, estado (`active`, `pending_confirmation`, `inactive`) y cambio de contraseña | 🔴 |
| `GET /roles` protegido con el permiso `roles.read` | 🔴 |
| Auditoría consultable (`GET /audit-logs`) | 🔴 |
| Redis en Docker Compose (límite de intentos de login como primer uso) | 🔴 |
| `Dockerfile` de la API y `GET /health` | 🟠 |
| Separar dependencias de desarrollo y CI con GitHub Actions (pytest) | 🟠 |

## 4. Plan de recuperación

Propuesta de calendario para las fases pendientes, contando con las vacaciones de Navidad (23/12–07/01) y Semana Santa (aprox. 25/03–05/04/2027). **Las fechas son una propuesta**: deben confirmarse con el profesorado y actualizarse aquí.

| Fase | Inicio | Fin propuesto | Semanas lectivas |
|---|---|---|---|
| Cierre de la Fase 1 | 21/12/2026 | 10/01/2027 | 1 + vacaciones |
| Fase 2 — Núcleo funcional | 11/01/2027 | 28/02/2027 | 7 |
| Fase 3 — Guardias y firma | 01/03/2027 | 25/04/2027 | 6 |
| Fase 4 — Integraciones | 26/04/2027 | 23/05/2027 | 4 |
| Memoria y entrega final | 24/05/2027 | 06/06/2027 | 2 |

```mermaid
gantt
    title Intranet: plan de recuperación
    dateFormat YYYY-MM-DD
    axisFormat %d/%m

    section Fase 1
    Usuarios, auditoría, Redis, Docker   :f1, 2026-12-21, 2027-01-10

    section Fase 2
    Estructura del centro y settings     :f2a, 2027-01-11, 7d
    Entidad ticket + RMI + compras       :f2b, after f2a, 10d
    Tablón de anuncios                   :f2c, after f2b, 5d
    Retrasos y emplazamiento en el aula  :f2d, after f2c, 7d
    Seguimiento FEM (mapa)               :f2e, after f2d, 7d
    RRSS con IA y primeros pasos         :f2f, after f2e, 6d

    section Fase 3
    Horarios y comparador                :f3a, 2027-03-01, 7d
    Algoritmo de guardias                :f3b, after f3a, 10d
    Ausencias, PDF y firma manuscrita    :f3c, after f3b, 14d
    Comisiones de servicio               :f3d, after f3c, 4d
    Convivencia, documentos, reservas    :f3e, after f3d, 10d

    section Fase 4
    OAuth Google y alta pendiente        :f4a, 2027-04-26, 7d
    Notificaciones push y correo         :f4b, after f4a, 7d
    Dashboard y RGPD                     :f4c, after f4b, 10d

    section Entrega
    Memoria y entrega final              :f5, 2027-05-24, 2027-06-06
```

## 5. Detalle por fase

### Fase 2 — Núcleo funcional (11/01 – 28/02/2027)

| Orden | Módulo | Apartado | Prioridad | Depende de |
|---|---|---|---|---|
| 1 | Estructura del centro: departamentos, proyectos, ciclos, grupos, materias, clases, alumnado, huecos horarios y `settings` | — | 🔴 | Fase 1 |
| 2 | **Entidad genérica ticket** (estados, historial, cola por rol) | 5.7 | 🔴 | 1 |
| 3 | Incidencias RMI | 5.7 | 🔴 | 2 |
| 4 | Gestión de compras (con presupuesto adjunto en GridFS) | 5.7 | 🟠 | 2 |
| 5 | Tablón de anuncios (ámbito, caducidad, destacados, borrado lógico) | 5.2.1 | 🔴 | 1 |
| 6 | Gestión de retrasos (registro e histórico) | 5.3.2 | 🔴 | 1 |
| 7 | Emplazamiento en el aula (rejilla configurable) | 5.3.1 | 🟠 | 1 |
| 8 | Seguimiento FEM: listado, progreso sobre 500 h y mapa con Leaflet y Nominatim | 5.8 | 🔴 | 1 |
| 9 | Publicaciones RRSS con borrador de IA | 5.2.3 | 🟠 | 2 |
| 10 | Primeros pasos (guía y vídeos) | 5.10 | 🟢 | — |

La memoria permite repartir RMI y compras entre las fases 2 y 3. Se adelantan ambos a la Fase 2 porque, una vez hecha la entidad ticket, cada tipo es poco trabajo adicional.

### Fase 3 — Guardias y firma (01/03 – 25/04/2027)

| Orden | Módulo | Apartado | Prioridad | Depende de |
|---|---|---|---|---|
| 1 | Horarios del profesorado y comparador de huecos libres | 5.4.1 | 🔴 | Huecos horarios |
| 2 | **Algoritmo de asignación de guardias** con tests | 5.4.2 | 🔴 | 1 |
| 3 | Ausencias: tipos, máquina de estados y justificante | 5.4.3, 5.5 | 🔴 | 2 |
| 4 | Generación de PDF y firma manuscrita incrustada | 5.5 | 🔴 | 3 |
| 5 | Firma con AutoFirma | 5.5 | 🟢 | 4 |
| 6 | Comisiones de servicio (reutiliza 3 y 4) | 5.6.3 | 🔴 | 4 |
| 7 | Aula de convivencia (guardia con destino específico) | 5.3.3 | 🟠 | 2 |
| 8 | Repositorio documental | 5.6.1 | 🟠 | GridFS |
| 9 | Reserva de espacios y recursos sin solapamientos | 5.6.2 | 🟠 | Huecos horarios |

### Fase 4 — Integraciones (26/04 – 23/05/2027)

| Orden | Módulo | Apartado | Prioridad |
|---|---|---|---|
| 1 | OAuth de Google y alta en estado "pendiente de confirmación" | 5.9.2 | 🔴 |
| 2 | Notificaciones por correo | 5.2.2 | 🔴 |
| 3 | Notificaciones Web Push | 5.2.2 | 🟠 |
| 4 | Dashboard del equipo directivo (9 indicadores) | 5.11 | 🔴 |
| 5 | RGPD: consentimientos, acceso y rectificación, accesos sensibles | 5.9.3 | 🔴 |
| 6 | Sincronización con Google Calendar | 5.13 | 🟢 |
| 7 | Documentación técnica final | 5.14 | 🔴 |

El dashboard y el RGPD no tienen fase asignada en la memoria. Se dejan para la Fase 4 porque necesitan datos de casi todos los módulos, aunque la auditoría de accesos sensibles se aplica desde que exista la colección `students` (Fase 2).

## 6. Riesgos

| Riesgo | Impacto | Medida |
|---|---|---|
| Una sola persona para todo el alcance | Alto | Priorizar lo 🔴, entregar módulos completos aunque sean pocos y dejar las 🟢 para el final. |
| Fechas oficiales ya vencidas | Alto | Validar este calendario con el profesorado cuanto antes. |
| Servicios externos (Google, IA, Web Push, AutoFirma) | Medio | Aislarlos detrás de un servicio propio para poder simularlos en los tests y en la demo. |
| Datos reales del centro (alumnado, notas) | Medio | Trabajar con datos de ejemplo generados; nunca datos personales reales en el repositorio. |
| Complejidad del algoritmo de guardias | Medio | Función pura con tests que reproduzcan el ejemplo de la memoria antes de conectarla a la API. |

## 7. Seguimiento

- Cada módulo se desarrolla en su propia rama y entra en `main` mediante Pull Request.
- Al cerrar una fase se crea una etiqueta (`v0.1.0-fase1`, `v0.2.0-fase2`…).
- Este documento se actualiza al terminar cada fase con la fecha real de entrega.
