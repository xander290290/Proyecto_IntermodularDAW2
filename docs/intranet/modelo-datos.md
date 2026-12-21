# Intranet: modelo de datos (MongoDB)

Esquema de datos completo de la intranet de gestión docente, entregable de la **Fase 1 — Cimientos** de la memoria técnica (apartado 5.14). Define todas las colecciones del proyecto, aunque cada una se implementa en la fase de su módulo.

> **Estado:** las colecciones marcadas con ✅ ya existen en el backend. El resto es diseño y puede ajustarse al implementar su módulo; cualquier cambio debe reflejarse en este documento.

## Índice

1. [Convenciones](#1-convenciones)
2. [Inventario de colecciones](#2-inventario-de-colecciones)
3. [Diagrama de relaciones](#3-diagrama-de-relaciones)
4. [Colecciones por ámbito](#4-colecciones-por-ámbito)
5. [Máquinas de estados](#5-máquinas-de-estados)
6. [Algoritmo de asignación de guardias](#6-algoritmo-de-asignación-de-guardias)
7. [Ficheros (GridFS)](#7-ficheros-gridfs)
8. [Redis](#8-redis)
9. [Indicadores del dashboard](#9-indicadores-del-dashboard)
10. [RGPD y datos de menores](#10-rgpd-y-datos-de-menores)
11. [Decisiones de diseño](#11-decisiones-de-diseño)

---

## 1. Convenciones

| Convención | Regla |
|---|---|
| Identificadores | `_id` de tipo cadena con un UUID v4, igual que en `users` y `sessions`. |
| Referencias | Campos `<entidad>_id` (o `<entidad>_ids` si son varios) con el `_id` de otra colección. MongoDB no impone claves foráneas: la API valida que la referencia exista. |
| Fechas | `datetime` en UTC. Las fechas sin hora (un día concreto) se guardan como `datetime` a las 00:00 UTC. |
| Auditoría de documento | `created_at` y `updated_at` en todas las colecciones editables. |
| Borrado lógico | Campo `deleted_at` (nulo si está vigente) en las colecciones donde la memoria pide no borrar. |
| Curso escolar | Campo `academic_year` con el formato `"2026-2027"` en los datos que se reinician cada curso. |
| Importes | `Decimal128` para precios, nunca `float`. |
| Nombres | Colecciones y campos en inglés y `snake_case`, igual que el código. |

## 2. Inventario de colecciones

| Ámbito | Colección | Contenido | Fase |
|---|---|---|---|
| Acceso y seguridad (5.9) | `users` ✅ | Profesorado y personal con acceso a la intranet. | 1 |
| | `roles` ✅ | Roles y sus permisos (sincronizados desde el código). | 1 |
| | `permissions` ✅ | Catálogo de permisos. | 1 |
| | `sessions` ✅ | Sesiones de login y refresh tokens. | 1 |
| | `audit_logs` ✅ | Registro de auditoría. | 1 |
| | `consents` | Consentimientos RGPD del profesorado. | 2 |
| Estructura del centro | `departments` | Departamentos didácticos. | 2 |
| | `projects` | Proyectos del centro. | 2 |
| | `cycles` | Ciclos formativos (para la FEM). | 2 |
| | `groups` | Grupos de alumnado por curso escolar. | 2 |
| | `subjects` | Materias y módulos profesionales. | 2 |
| | `classes` | Clase = grupo + materia + docente. | 2 |
| | `students` | Alumnado (datos de menores). | 2 |
| | `grades` | Resultados de evaluación (para el dashboard). | 3 |
| | `time_slots` | Huecos horarios del centro (día y tramo). | 2 |
| Comunicación (5.2) | `announcements` | Tablón de anuncios. | 2 |
| | `notifications` | Notificaciones de cada usuario. | 4 |
| | `push_subscriptions` | Suscripciones Web Push de cada dispositivo. | 4 |
| Tickets (5.7) | `tickets` | Incidencias RMI, compras y publicaciones RRSS. | 2 |
| Aula y alumnado (5.3) | `classroom_layouts` | Diseños de aula y emplazamiento del alumnado. | 2 |
| | `lateness_records` | Retrasos del alumnado. | 2 |
| | `coexistence_referrals` | Derivaciones al aula de convivencia. | 3 |
| Horarios y guardias (5.4) | `schedules` | Horario semanal de cada docente. | 3 |
| | `duties` | Guardias concretas (fecha y hueco). | 3 |
| | `duty_counters` | Contador de guardias realizadas por docente y hueco. | 3 |
| Ausencias y firma (5.5) | `absences` | Ausencias del profesorado. | 3 |
| | `activities` | Actividades extraescolares (generan ausencias). | 3 |
| | `service_commissions` | Comisiones de servicio. | 3 |
| Documentos y recursos (5.6) | `documents` | Repositorio documental. | 3 |
| | `resources` | Espacios y recursos reservables. | 3 |
| | `reservations` | Reservas de espacios y recursos. | 3 |
| FEM (5.8) | `companies` | Empresas colaboradoras geolocalizadas. | 2 |
| | `internships` | Periodos de FEM de cada alumno. | 2 |
| Configuración | `settings` | Parámetros configurables (clave-valor). | 2 |
| | `onboarding_guides` | Contenido de la guía de primeros pasos. | 2 |
| Ficheros | `files.files` / `files.chunks` | Bucket GridFS para todos los ficheros subidos. | 2 |

## 3. Diagrama de relaciones

Diagrama simplificado: solo se muestran las referencias principales.

```mermaid
erDiagram
    users }o--o{ roles : "roles[]"
    users }o--o{ departments : "department_ids[]"
    users }o--o{ projects : "project_ids[]"
    users }o--o{ cycles : "tutored_cycle_ids[]"
    users ||--o{ sessions : ""
    users ||--o{ audit_logs : "actor_id"
    users ||--o{ consents : ""

    groups }o--o| cycles : "cycle_id"
    students }o--|| groups : "group_id"
    subjects }o--|| departments : "department_id"
    classes }o--|| groups : "group_id"
    classes }o--|| subjects : "subject_id"
    classes }o--|| users : "teacher_id"

    announcements }o--|| users : "author_id"
    tickets }o--|| users : "requester_id"
    classroom_layouts }o--o| classes : "class_id"
    lateness_records }o--|| students : "student_id"
    lateness_records }o--|| classes : "class_id"
    coexistence_referrals }o--|| students : "student_id"

    schedules ||--|| users : "teacher_id"
    duties }o--|| time_slots : "time_slot_id"
    duties }o--o| absences : "absence_id"
    duties }o--o| users : "assigned / performed_by"
    duty_counters }o--|| users : "teacher_id"
    duty_counters }o--|| time_slots : "time_slot_id"

    absences }o--|| users : "teacher_id"
    absences }o--o| activities : "activity_id"
    service_commissions }o--|| users : "teacher_id"

    documents }o--o| departments : "department_id"
    documents }o--o| projects : "project_id"
    reservations }o--|| resources : "resource_id"
    reservations }o--|| time_slots : "time_slot_id"

    internships }o--|| students : "student_id"
    internships }o--|| companies : "company_id"
    internships }o--|| cycles : "cycle_id"
    internships }o--|| users : "tutor_id"
```

---

## 4. Colecciones por ámbito

En cada ficha: campos, índices y un documento de ejemplo. Los campos `created_at` y `updated_at` se omiten en las tablas salvo que tengan un uso especial.

### 4.1 Acceso y seguridad

#### `users` ✅ (se amplía)

| Campo | Tipo | Notas |
|---|---|---|
| `name`, `surname` | string | |
| `email` | string | Único, en minúsculas. |
| `password_hash` | string \| null | Argon2. Nulo si el usuario solo entra con Google. |
| `status` | string | `active`, `pending_confirmation` (alta por OAuth sin aprobar) o `inactive`. Sustituye al actual `is_active`. |
| `roles` | string[] | Uno o varios roles; los permisos se suman. |
| `department_ids` | string[] | Departamentos a los que pertenece (visibilidad de documentos y anuncios). |
| `project_ids` | string[] | Proyectos del centro en los que participa. |
| `tutored_cycle_ids` | string[] | Ciclos cuya FEM tutoriza. |
| `profile` | object | Datos para los documentos PDF: `dni`, `position` (cargo), `phone`. |
| `google` | object \| null | `sub`, `email`, `linked_at`. Se rellena al vincular OAuth. |
| `onboarding_completed_at` | datetime \| null | Guía de primeros pasos completada. |
| `last_login_at` | datetime \| null | |

Índices: `email` único; `google.sub` único y disperso (`sparse`); `status`.

```json
{
  "_id": "6f1c…",
  "name": "Ana", "surname": "García López",
  "email": "ana.garcia@centro.es",
  "password_hash": "$argon2id$…",
  "status": "active",
  "roles": ["profesor", "responsable_rmi"],
  "department_ids": ["dep-informatica"],
  "project_ids": ["proj-erasmus"],
  "tutored_cycle_ids": ["cyc-daw"],
  "profile": { "dni": "00000000T", "position": "Profesora de Informática", "phone": null },
  "google": null,
  "onboarding_completed_at": null
}
```

#### `roles` ✅, `permissions` ✅, `sessions` ✅

Ya implementadas; ver el [README del backend](../../apps/intranet/backend/README.md#qué-hace-la-api-con-la-base-de-datos). `sessions` tiene un índice TTL sobre `expires_at`.

#### `audit_logs` ✅ (se amplía)

| Campo | Tipo | Notas |
|---|---|---|
| `action` | string | Por ejemplo `auth.login`, `users.update`, `students.read`. |
| `outcome` | string | `success`, `failure` o `denied`. |
| `occurred_at` | datetime | |
| `actor_id` | string \| null | Usuario que realiza la acción. |
| `target_type`, `target_id` | string \| null | Colección y documento afectados. |
| `sensitive` | bool | `true` si se accede a datos de menores (5.9.3). |
| `ip` | string \| null | |
| `details` | object | Datos adicionales sin información personal ni credenciales. |

Índices: `occurred_at`; `actor_id` + `occurred_at`; `target_type` + `target_id`; `sensitive` + `occurred_at`.

#### `consents`

| Campo | Tipo | Notas |
|---|---|---|
| `user_id` | string | |
| `type` | string | Por ejemplo `privacy_policy`. |
| `version` | string | Versión del texto aceptado. |
| `granted` | bool | |
| `granted_at`, `revoked_at` | datetime \| null | |

Índice: `user_id` + `type` + `version` único.

### 4.2 Estructura del centro

| Colección | Campos principales | Índices |
|---|---|---|
| `departments` | `name`, `code`, `head_id` (jefe de departamento), `active` | `code` único |
| `projects` | `name`, `description`, `coordinator_id`, `active` | `name` único |
| `cycles` | `code`, `name`, `level` (`FPB`, `GM`, `GS`), `fem_total_hours` (500 por defecto), `active` | `code` único |
| `groups` | `name` (`"2º DAW"`), `academic_year`, `stage` (`ESO`, `BACH`, `FP`), `cycle_id`, `tutor_id`, `active` | `name` + `academic_year` único |
| `subjects` | `name`, `code`, `department_id`, `cycle_id`, `weekly_hours` | `code` único |
| `classes` | `group_id`, `subject_id`, `teacher_id`, `academic_year` | `group_id` + `subject_id` + `academic_year` único; `teacher_id` |
| `time_slots` | `weekday` (1–5), `period` (1–7), `start` (`"08:15"`), `end` (`"09:10"`), `is_break` | `weekday` + `period` único |

#### `students`

Contiene **datos de menores**: todo acceso individual se audita con `sensitive: true` (ver apartado 10).

| Campo | Tipo | Notas |
|---|---|---|
| `name`, `surname` | string | |
| `birth_date` | datetime | Permite saber si es menor de edad. |
| `group_id` | string | Grupo del curso actual. |
| `academic_year` | string | |
| `enrollment_status` | string | `enrolled`, `withdrawn` (abandono, KPI 1) o `transferred`. |
| `withdrawn_at` | datetime \| null | |
| `image_consent` | bool | Autorización de uso de imagen: se comprueba antes de publicar fotos en RRSS. |

Índices: `group_id` + `academic_year`; `surname` + `name`.

#### `grades`

Resultados de evaluación para el KPI 2 (rendimiento académico por grupo). Se importan desde el sistema de gestión académica del centro, no se introducen a mano.

Campos: `student_id`, `class_id`, `group_id`, `academic_year`, `evaluation` (`1EV`, `2EV`, `3EV`, `FINAL`), `score` (0–10). Índice: `group_id` + `evaluation`.

### 4.3 Comunicación interna

#### `announcements`

| Campo | Tipo | Notas |
|---|---|---|
| `title`, `body` | string | `body` en Markdown. |
| `author_id` | string | |
| `scope` | string | `general`, `department` o `group`. |
| `department_id` / `group_id` | string \| null | Obligatorio según el `scope`. |
| `published_at` | datetime | Permite programar la publicación. |
| `expires_at` | datetime \| null | Caducidad opcional. |
| `pinned` | bool | Destacado: genera notificación. |
| `deleted_at` | datetime \| null | Borrado lógico. |

Un anuncio es visible si `published_at <= ahora`, `expires_at` es nulo o futuro y `deleted_at` es nulo. **Los caducados no se borran**: simplemente dejan de cumplir el filtro (5.2.1).

Índices: `scope` + `published_at`; `expires_at`; `pinned` + `published_at`.

#### `notifications`

Campos: `user_id`, `type` (`announcement_pinned`, `duty_assigned`, `schedule_changed`, `ticket_status_changed`), `title`, `body`, `link`, `read_at`, `channels` (`{ "push": true, "email": false }`), `created_at`.

Índices: `user_id` + `read_at` + `created_at`; TTL de 180 días sobre `created_at`.

#### `push_subscriptions`

Campos: `user_id`, `endpoint` (único), `keys` (`p256dh`, `auth`), `user_agent`, `created_at`. Se borra la suscripción cuando el servicio push responde que ya no existe.

### 4.4 Tickets (entidad genérica, 5.7)

Una única colección para los tres flujos. Los campos comunes son fijos y lo específico de cada tipo va en `data`.

| Campo | Tipo | Notas |
|---|---|---|
| `type` | string | `rmi`, `purchase` o `rrss`. |
| `title` | string | |
| `status` | string | `pending`, `in_progress` o `done` (apartado 5). |
| `requester_id` | string | Solicitante. |
| `assignee_role` | string | Rol responsable: `responsable_rmi`, `secretaria` o `admin_rrss`. |
| `assignee_id` | string \| null | Persona que lo ha tomado. |
| `data` | object | Campos específicos del tipo (tabla siguiente). |
| `attachment_ids` | string[] | Ficheros en GridFS. |
| `history` | object[] | `{ at, by, from_status, to_status, comment }`, embebido. |
| `closed_at` | datetime \| null | |

| `type` | Contenido de `data` |
|---|---|
| `rmi` | `devices` (string[]), `room` |
| `purchase` | `items` (`[{ name, quantity }]`), `total_price` (Decimal128), `needs_quote` (bool), `quote_file_id` |
| `rrss` | `activity_title`, `department_id`, `description`, `image_ids`, `generated_text`, `ai_model`, `published` (bool), `published_at` |

Las **acciones disponibles** por tipo (copiar texto, descargar imágenes, adjuntar presupuesto…) se definen en el código, en un registro de tipos de ticket, no en la base de datos.

Índices: `type` + `status` + `created_at`; `requester_id`; `assignee_role` + `status`; `data.department_id` (KPI 7).

```json
{
  "_id": "a41b…",
  "type": "rmi",
  "title": "El proyector del aula 12 no enciende",
  "status": "in_progress",
  "requester_id": "6f1c…",
  "assignee_role": "responsable_rmi",
  "assignee_id": "9d2e…",
  "data": { "devices": ["Proyector Epson"], "room": "Aula 12" },
  "attachment_ids": [],
  "history": [
    { "at": "2027-01-12T08:20:00Z", "by": "6f1c…", "from_status": null, "to_status": "pending", "comment": null },
    { "at": "2027-01-12T10:05:00Z", "by": "9d2e…", "from_status": "pending", "to_status": "in_progress", "comment": "Reviso en el recreo" }
  ],
  "closed_at": null
}
```

### 4.5 Aula y alumnado

#### `classroom_layouts`

| Campo | Tipo | Notas |
|---|---|---|
| `name` | string | |
| `owner_id` | string | Docente que lo crea. |
| `class_id` | string \| null | Clase asociada (grupo + materia). |
| `rows`, `columns` | int | Rejilla de pupitres. |
| `disabled_seats` | `[row, col][]` | Huecos sin pupitre. |
| `clusters` | object[] | Agrupaciones: `{ name, seats: [[row, col]] }`. |
| `placements` | object[] | `{ row, col, student_id }`. |

La distribución se configura con una rejilla, sin editor visual libre (5.3.1). Índice: `class_id`.

#### `lateness_records`

Campos: `student_id`, `group_id`, `class_id`, `date`, `time` (`"08:23"`), `registered_by`, `academic_year`.

Índices: `student_id` + `date` (histórico del alumno); `group_id` + `academic_year` (KPI 3).

El profesorado solo registra y consulta el histórico de un alumno; las estadísticas agregadas se calculan únicamente para el dashboard (5.3.2).

#### `coexistence_referrals`

| Campo | Tipo | Notas |
|---|---|---|
| `student_id` | string | |
| `reason` | string | Motivo de la derivación. |
| `assigned_work` | string | Trabajo académico asignado. |
| `incident_ref` | string \| null | Referencia al parte disciplinario de origen. |
| `created_by` | string | Jefatura de estudios. |
| `sessions` | object[] | `{ date, time_slot_id }`: huecos en los que asiste. |
| `status` | string | `scheduled`, `completed` o `cancelled`. |

El docente con una guardia de destino `coexistence` en ese hueco ve las derivaciones de ese hueco, solo durante su hora (5.3.3). Índice: `sessions.date` + `sessions.time_slot_id`.

### 4.6 Horarios y guardias

#### `schedules`

Un documento por docente y curso, con las franjas **embebidas** (se leen siempre juntas y son pocas, unas 30).

| Campo | Tipo | Notas |
|---|---|---|
| `teacher_id` | string | |
| `academic_year` | string | |
| `entries` | object[] | `{ time_slot_id, type, class_id, room, duty_destination }` |

Valores de `type`: `class`, `duty` (guardia; `duty_destination` = `general`, `coexistence`, `patio` o `library`), `reduction` (reducción horaria, bloque de no disponibilidad, 5.4.1) y `other`.

Índice: `teacher_id` + `academic_year` único; `entries.time_slot_id` + `entries.type` (docentes de guardia en un hueco).

El **comparador de horarios** no necesita colección: calcula, para varios docentes, los `time_slots` que no aparecen en ninguno de sus `entries`.

#### `duties`

Una guardia concreta en una fecha y un hueco.

| Campo | Tipo | Notas |
|---|---|---|
| `date` | datetime | |
| `time_slot_id` | string | |
| `destination` | string | `general`, `coexistence`, `patio`, `library`. |
| `absence_id` | string \| null | Ausencia que origina la guardia. |
| `class_id` | string \| null | Clase que hay que cubrir. |
| `assigned_teacher_id` | string \| null | **Docente asignado**: a quien le corresponde por ronda. |
| `performed_by_id` | string \| null | **Docente que realiza** la guardia. Puede no coincidir con el asignado. |
| `assignment_reason` | string | `lowest_count`, `random_tiebreak` o `substitute`. |
| `status` | string | `pending`, `assigned`, `done` o `uncovered`. |

Índices: `date` + `time_slot_id`; `assigned_teacher_id` + `date`; `performed_by_id` + `date`.

La distinción entre `assigned_teacher_id` y `performed_by_id` es la nota de diseño obligatoria del apartado 5.4.2.

#### `duty_counters`

| Campo | Tipo | Notas |
|---|---|---|
| `teacher_id` | string | |
| `time_slot_id` | string | El contador es **por hueco horario**, no global. |
| `academic_year` | string | |
| `count` | int | Guardias **realizadas** en ese hueco. |

Índice: `teacher_id` + `time_slot_id` + `academic_year` único. Se incrementa con `$inc`, que es atómico. El algoritmo está en el [apartado 6](#6-algoritmo-de-asignación-de-guardias).

### 4.7 Ausencias, actividades y comisiones de servicio

#### `absences`

| Campo | Tipo | Notas |
|---|---|---|
| `teacher_id` | string | |
| `type` | string | `generic`, `administrative` o `extracurricular` (5.4.3). |
| `full_day` | bool | |
| `date_from`, `date_to` | datetime | |
| `time_slot_ids` | string[] | Vacío si es de día completo. |
| `reason` | string | |
| `activity_id` | string \| null | Actividad extraescolar que la genera. |
| `status` | string | Máquina de estados del [apartado 5](#5-máquinas-de-estados). |
| `justification` | object \| null | `{ text, file_id, submitted_at }`. Solo ausencias genéricas. |
| `personal_data` | object | Copia de los datos usados en el PDF: `{ name, dni, email, source }`, con `source` = `google` o `profile` (5.5 paso 3). |
| `document` | object \| null | `{ file_id, generated_at }`: PDF generado. |
| `signature` | object \| null | `{ method, file_id, signed_at }`, con `method` = `handwritten` o `autofirma`. |
| `history` | object[] | Cambios de estado, igual que en `tickets`. |

`personal_data` es una **copia**: si el docente cambia su perfil después, el documento firmado sigue reflejando los datos con los que se generó.

Índices: `teacher_id` + `date_from`; `status`; `date_from` + `date_to` (KPI 4 y guardias del día).

#### `activities`

Actividades extraescolares: `name`, `date_from`, `date_to`, `time_slot_ids`, `teacher_ids`, `group_ids`, `created_by`. Al guardarla se crea una ausencia `extracurricular` para cada docente participante (5.4.3).

#### `service_commissions`

Campos propios: `teacher_id`, `event_title`, `convening_body` (Consejería), `location`, `date_from`, `date_to`, `time_slot_ids`, `reason`. Comparte con `absences` los campos `status`, `personal_data`, `document`, `signature` e `history`, y la misma máquina de estados (5.6.3).

### 4.8 Documentos y recursos

#### `documents`

Campos: `title`, `description`, `file_id`, `owner_id`, `department_id`, `project_id` (al menos uno de los dos), `category`, `deleted_at`.

Visibilidad (5.6.1): un docente ve un documento si su `department_id` está en `user.department_ids` **o** su `project_id` está en `user.project_ids`. Índices: `department_id`; `project_id`.

#### `resources`

Campos: `name`, `kind` (`space` o `material`), `category` (`assembly_hall`, `library`, `computer_room`, `laptop`, `projector`…), `location`, `active`.

#### `reservations`

| Campo | Tipo | Notas |
|---|---|---|
| `resource_id` | string | |
| `user_id` | string | |
| `date` | datetime | |
| `time_slot_id` | string | Las reservas usan los huecos horarios del centro. |
| `purpose` | string | |
| `status` | string | `confirmed` o `cancelled`. |

**Prevención de solapamientos (5.6.2):** índice único `resource_id` + `date` + `time_slot_id` con filtro parcial `status = "confirmed"`. Es MongoDB quien rechaza la segunda reserva (la API responde 409), así que no hay carreras entre dos peticiones simultáneas.

### 4.9 Formación en Empresas (FEM)

#### `companies`

| Campo | Tipo | Notas |
|---|---|---|
| `name`, `cif` | string | |
| `address`, `municipality` | string | |
| `location` | GeoJSON Point | `{ "type": "Point", "coordinates": [lon, lat] }`, obtenido con Nominatim. |
| `active` | bool | Activa o inactiva (mapa y KPI 5). |
| `cycle_ids` | string[] | Ciclos con los que colabora. |
| `contact` | object | `{ name, email, phone }`. |

Índices: `location` `2dsphere`; `municipality`; `cycle_ids`.

#### `internships`

| Campo | Tipo | Notas |
|---|---|---|
| `student_id`, `company_id`, `cycle_id` | string | |
| `tutor_id` | string | Docente que hace el seguimiento. |
| `academic_year` | string | |
| `start_date`, `end_date` | datetime | |
| `total_hours` | int | Copiado de `cycles.fem_total_hours` (500). |
| `completed_hours` | int | El progreso es `completed_hours / total_hours`. |
| `status` | string | `pending`, `in_progress`, `completed` o `cancelled`. |
| `follow_ups` | object[] | `{ date, notes, by }`, embebido. |

Cada docente ve las FEM con `tutor_id` igual a su usuario o con `cycle_id` en sus `tutored_cycle_ids` (5.8). Índices: `tutor_id`; `cycle_id` + `academic_year`; `company_id`.

### 4.10 Configuración y onboarding

#### `settings`

Parámetros configurables fuera del código (checklist 8.1 de la memoria).

| Campo | Tipo | Notas |
|---|---|---|
| `key` | string | Único. |
| `value` | any | |
| `description` | string | |
| `updated_by`, `updated_at` | | |

Claves iniciales: `lateness.high_rate_threshold` (umbral de "tasa alta" de retrasos, KPI 3), `fem.default_total_hours` (500), `rrss.ai_prompt` (instrucciones para el borrador de IA).

#### `onboarding_guides`

Campos: `module`, `title`, `body` (Markdown), `video_url`, `order`, `active`. El progreso de cada docente se guarda en `users.onboarding_completed_at`.

---

## 5. Máquinas de estados

### Tickets

Estados de la memoria (5.7): pendiente, en curso y finalizado.

```mermaid
stateDiagram-v2
    [*] --> pending : se crea (notifica al responsable)
    pending --> in_progress : el responsable lo toma
    in_progress --> pending : lo devuelve a la cola
    in_progress --> done : lo finaliza
    pending --> done : lo cierra directamente
    done --> [*]
```

Cada transición añade una entrada a `history` y genera una notificación al solicitante (5.2.2).

### Ausencias y comisiones de servicio

Una única máquina de estados reutilizada por `absences` y `service_commissions` (5.5):

```mermaid
stateDiagram-v2
    [*] --> registered : el docente la registra
    registered --> pending_justification : genérica, pasada la guardia
    pending_justification --> justified : adjunta el justificante
    registered --> document_generated : administrativa, extraescolar o comisión
    justified --> document_generated : se genera el PDF
    document_generated --> signed : firma manuscrita o AutoFirma
    registered --> cancelled
    pending_justification --> cancelled
    signed --> [*]
    cancelled --> [*]
```

Las transiciones permitidas se definen en el código, en una tabla `{estado_actual: [estados_siguientes]}`. Cualquier otra transición devuelve 409.

---

## 6. Algoritmo de asignación de guardias

Implementación de la regla del apartado 5.4.2 sobre `duties` y `duty_counters`:

1. **Candidatos:** docentes cuyo `schedule` tiene una entrada `duty` en ese `time_slot_id` y que no tienen una ausencia que cubra esa fecha y hueco. La comparación se hace **solo entre ellos**, nunca contra todo el claustro (regla 4).
2. **Selección:** se elige al candidato con menor `count` en `duty_counters` para ese hueco. Si hay empate, se sortea entre los empatados (regla 3). El elegido queda como `assigned_teacher_id`.
3. Si hay varias guardias en el mismo hueco, se repite el paso 2 sin los ya elegidos (regla 1).
4. **Al realizarse:** se registra `performed_by_id` y se incrementa en 1 el `count` de **quien la realiza**, no del asignado.
5. **Sustitución (regla 5):** si el asignado no puede asistir, otro candidato la realiza (`assignment_reason: "substitute"`) y su contador sube. Como el asignado no la realizó, su contador no cambia y sigue siendo el más bajo, así que el paso 2 le da prioridad en las semanas siguientes hasta igualarse.

Ejemplo de la memoria: A tiene 3, B tiene 5. A no puede asistir y la cubre B, que pasa a 6. En ese hueco, A gana el paso 2 en cada guardia (4, 5, 6) hasta empatar a 6 con B; a partir de ahí decide el sorteo.

La selección se implementa como una función pura (candidatos y contadores de entrada, elegido de salida) con el generador aleatorio inyectable, para poder probarla con pytest de forma determinista.

---

## 7. Ficheros (GridFS)

Todos los ficheros subidos o generados (justificantes, PDFs firmados, imágenes de RRSS, presupuestos y documentos del repositorio) se guardan en MongoDB mediante **GridFS**, en el bucket `files`.

Metadatos de cada fichero (`files.files.metadata`): `owner_id`, `purpose` (`justification`, `signed_pdf`, `rrss_image`, `quote`, `document`), `related_collection`, `related_id`, `sensitive`.

Motivos: un único sistema que proteger y respaldar, los ficheros solo se sirven a través de la API (que comprueba permisos) y encaja con "MongoDB como almacén principal" (5.13). Límites: 10 MB por fichero y tipos permitidos (PDF, JPEG, PNG).

## 8. Redis

Redis es un **complemento**, nunca la fuente de verdad (5.13): si se vacía, no se pierde ningún dato.

| Uso | Claves | Caducidad |
|---|---|---|
| Caché de indicadores del dashboard | `cache:dashboard:<kpi>` | 10 minutos |
| Límite de intentos de login | `ratelimit:login:<ip>` | 15 minutos |
| Caché de permisos del usuario | `cache:perms:<user_id>` | 5 minutos; se borra al cambiar sus roles |
| Revocación inmediata de sesiones | `revoked:session:<sid>` | Hasta que caduque el access token |

Las sesiones siguen guardándose en `sessions` (MongoDB). Redis solo acelera la comprobación de revocación. Las tareas en segundo plano (correos, PDF, push) usan `BackgroundTasks` de FastAPI, suficiente para el volumen de un centro (5.13).

## 9. Indicadores del dashboard

Los indicadores no tienen colección propia: se calculan con *aggregation pipelines* sobre las colecciones de origen y se cachean en Redis.

| # | Indicador (5.11) | Colecciones de origen |
|---|---|---|
| 1 | Tasa de abandono por curso | `students` (`enrollment_status`), `groups` |
| 2 | Rendimiento académico por grupo | `grades`, `groups` |
| 3 | Retrasos por grupo y alumnado sobre el umbral | `lateness_records`, `students`, `settings` |
| 4 | Ausencias del profesorado | `absences` |
| 5 | FEM: % de empresas activas por municipio y ciclo | `companies` |
| 6 | FEM: % de horas cursadas sobre el total | `internships` |
| 7 | RRSS por departamento y % publicado | `tickets` (`type: rrss`, `data.published`) |
| 8 | Uso del aula de convivencia | `coexistence_referrals` |
| 9 | Comisiones de servicio gestionadas | `service_commissions` |

## 10. RGPD y datos de menores

| Medida | Cómo se aplica en el modelo |
|---|---|
| Minimización | `students` guarda solo lo necesario para los módulos; sin dirección, teléfono ni datos de salud. |
| Trazabilidad (5.9.3) | Cada consulta individual a `students`, `lateness_records` o `coexistence_referrals` crea un `audit_logs` con `sensitive: true`. |
| Consentimientos | `consents` para el profesorado; `students.image_consent` se comprueba antes de adjuntar imágenes de alumnado a un ticket RRSS. |
| Acceso y rectificación | El usuario consulta y corrige sus datos con `GET` y `PATCH /users/me`; la exportación de sus datos se genera desde las colecciones que lo referencian. |
| Acceso a ficheros | Los justificantes y PDFs firmados se marcan como `sensitive` en GridFS y solo los descargan su titular y los roles con permiso de gestión. |
| Conservación | Los datos con `academic_year` se archivan al cerrar el curso; `notifications` y `sessions` caducan solas por TTL. |

## 11. Decisiones de diseño

| Decisión | Motivo |
|---|---|
| **Embeber** `history`, `follow_ups`, `entries` del horario y `placements` del aula | Se leen siempre junto a su documento, su tamaño está acotado y se escriben de forma atómica. |
| **Referenciar** alumnado, docentes, grupos y clases | Los usan muchos módulos y cambian de forma independiente; embeberlos duplicaría datos. |
| Una sola colección `tickets` con `data` flexible | Lo pide la memoria (5.7) y aprovecha el esquema flexible de MongoDB: un solo flujo, una sola cola y un solo código de estados. |
| Una sola máquina de estados para ausencias y comisiones | Lo exige la memoria (5.5); evita duplicar la generación de PDF y el flujo de firma. |
| `personal_data` copiado en ausencias y comisiones | Un documento firmado no debe cambiar si el docente edita después su perfil. |
| Contador de guardias por docente **y hueco** | La regla 4 compara solo dentro del mismo hueco horario. |
| Reservas por hueco horario con índice único parcial | La base de datos garantiza que no hay solapamientos, incluso con peticiones simultáneas. |
| Roles en el código, sincronizados al arrancar | Los permisos son parte de la lógica de la aplicación y quedan versionados en Git. |
| Huecos horarios como colección (`time_slots`) | Horarios, guardias, convivencia y reservas comparten la misma definición de tramo. |
| Parámetros en `settings` | El umbral de retrasos y los textos configurables no pueden estar en el código (5.11 y 8.1). |
