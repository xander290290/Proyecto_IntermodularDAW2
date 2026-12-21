"""Roles y permisos de la intranet (memoria técnica, apartado 5.9.1).

- Perfil estándar: ``profesor``, accesible a todo el profesorado.
- Perfil de administrador: ``admin``, con acceso total.
- Perfiles por competencias: ``equipo_directivo``, ``jefatura_estudios``,
  ``secretaria``, ``responsable_rmi`` y ``admin_rrss``.

Los perfiles por competencias incluyen los permisos del perfil estándar, porque
quien los tiene sigue siendo docente. Así un usuario funciona con un solo rol,
aunque el modelo admite varios.

Los permisos de módulos aún no implementados se declaran ya para que el
reparto de responsabilidades quede definido desde la Fase 1.
"""

ALL_PERMISSIONS = "*"

PERMISSIONS: dict[str, str] = {
    # Administración, acceso y seguridad (5.9)
    "users.read": "Consultar usuarios.",
    "users.write": "Dar de alta, editar y aprobar usuarios.",
    "roles.read": "Consultar roles y permisos.",
    "audit.read": "Consultar el registro de auditoría.",
    # Comunicación interna (5.2)
    "announcements.read": "Ver el tablón de anuncios.",
    "announcements.write": "Publicar y destacar anuncios.",
    # Aula y alumnado (5.3)
    "lateness.write": "Registrar retrasos del alumnado.",
    "lateness.read": "Consultar el histórico de retrasos de un alumno.",
    "placements.write": "Definir diseños de aula y emplazamientos.",
    "coexistence.write": "Derivar alumnado al aula de convivencia.",
    # Horarios y guardias (5.4)
    "schedules.read": "Consultar horarios y comparar huecos libres.",
    "schedules.write": "Gestionar los horarios del profesorado.",
    "duties.read": "Consultar guardias asignadas.",
    "duties.manage": "Asignar guardias y registrar quién las realiza.",
    # Ausencias y comisiones de servicio (5.5 y 5.6.3)
    "absences.write": "Registrar, justificar y firmar ausencias propias.",
    "absences.manage": "Supervisar las ausencias de todo el profesorado.",
    "service_commissions.write": "Solicitar comisiones de servicio propias.",
    "service_commissions.manage": "Gestionar las comisiones de servicio.",
    # Documentación y recursos (5.6)
    "documents.read": "Consultar documentos de sus departamentos y proyectos.",
    "documents.write": "Subir y organizar documentos.",
    "reservations.write": "Reservar espacios y recursos.",
    "reservations.manage": "Gestionar espacios, recursos y reservas.",
    # Tickets (5.7)
    "tickets.create": "Crear solicitudes (RMI, compras, RRSS).",
    "tickets.manage.rmi": "Gestionar la cola de incidencias RMI.",
    "tickets.manage.purchases": "Gestionar la cola de compras.",
    "tickets.manage.rrss": "Gestionar la cola de publicaciones en RRSS.",
    # Formación en Empresas (5.8)
    "fem.read": "Consultar la FEM de los ciclos que tutoriza.",
    "fem.manage": "Consultar y gestionar la FEM de todos los ciclos.",
    # Dashboard del equipo directivo (5.11)
    "dashboard.read": "Ver los indicadores del equipo directivo.",
    "settings.write": "Modificar parámetros configurables (umbrales, textos).",
}

TEACHER_PERMISSIONS: tuple[str, ...] = (
    "announcements.read",
    "lateness.write",
    "lateness.read",
    "placements.write",
    "schedules.read",
    "duties.read",
    "absences.write",
    "service_commissions.write",
    "documents.read",
    "reservations.write",
    "tickets.create",
    "fem.read",
)


def _with_teacher(*extra: str) -> list[str]:
    return [*TEACHER_PERMISSIONS, *extra]


DEFAULT_ROLES: tuple[dict, ...] = (
    {
        "name": "admin",
        "description": "Administrador: acceso total a la intranet.",
        "permissions": [ALL_PERMISSIONS],
    },
    {
        "name": "profesor",
        "description": "Perfil estándar del profesorado.",
        "permissions": list(TEACHER_PERMISSIONS),
    },
    {
        "name": "equipo_directivo",
        "description": "Equipo directivo: dashboard, supervisión y configuración.",
        "permissions": _with_teacher(
            "users.read",
            "roles.read",
            "audit.read",
            "announcements.write",
            "absences.manage",
            "service_commissions.manage",
            "fem.manage",
            "dashboard.read",
            "settings.write",
        ),
    },
    {
        "name": "jefatura_estudios",
        "description": "Jefatura de estudios: horarios, guardias y convivencia.",
        "permissions": _with_teacher(
            "users.read",
            "announcements.write",
            "coexistence.write",
            "schedules.write",
            "duties.manage",
            "absences.manage",
        ),
    },
    {
        "name": "secretaria",
        "description": "Secretaría: compras, documentación y recursos.",
        "permissions": _with_teacher(
            "users.read",
            "tickets.manage.purchases",
            "documents.write",
            "reservations.manage",
        ),
    },
    {
        "name": "responsable_rmi",
        "description": "Responsable de RMI: incidencias de medios informáticos.",
        "permissions": _with_teacher("tickets.manage.rmi"),
    },
    {
        "name": "admin_rrss",
        "description": "Administrador de RRSS: publicaciones en redes sociales.",
        "permissions": _with_teacher("tickets.manage.rrss"),
    },
)

# Roles de versiones anteriores que ya no forman parte del catálogo.
LEGACY_ROLES: tuple[str, ...] = ("director", "staff")
