from datetime import datetime, timezone
import logging
from uuid import uuid4

from pydantic import EmailStr, TypeAdapter, ValidationError
from pymongo.database import Database

from app.core.config import Settings
from app.core.roles import DEFAULT_ROLES, LEGACY_ROLES, PERMISSIONS
from app.core.security import hash_password

logger = logging.getLogger(__name__)


def sync_roles_and_permissions(database: Database) -> None:
    # Los roles del sistema se definen en código: se sobrescriben al arrancar
    # para que un cambio de permisos llegue también a bases de datos existentes.
    for name, description in PERMISSIONS.items():
        database.permissions.update_one(
            {"name": name},
            {"$set": {"name": name, "description": description}},
            upsert=True,
        )
    database.permissions.delete_many({"name": {"$nin": list(PERMISSIONS)}})

    for role in DEFAULT_ROLES:
        database.roles.update_one(
            {"name": role["name"]},
            {"$set": {**role, "system": True}},
            upsert=True,
        )

    for legacy_role in LEGACY_ROLES:
        if database.users.count_documents({"roles": legacy_role}, limit=1):
            logger.warning(
                "El rol obsoleto '%s' sigue asignado a algun usuario. "
                "Reasignalo a un rol del catalogo para poder eliminarlo.",
                legacy_role,
            )
        else:
            database.roles.delete_one({"name": legacy_role})


def normalize_admin_email(email: str) -> str:
    # Misma validacion que el login: un email no admitido alli dejaria al admin sin acceso.
    try:
        return TypeAdapter(EmailStr).validate_python(email.strip()).lower()
    except ValidationError as exc:
        raise ValueError(
            "INITIAL_ADMIN_EMAIL no es un email valido. No se admiten dominios "
            "reservados como .local o .test."
        ) from exc


def initialize_database(database: Database, settings: Settings) -> None:
    database.users.create_index("email", unique=True)
    database.sessions.create_index("expires_at", expireAfterSeconds=0)
    database.audit_logs.create_index("occurred_at")
    database.roles.create_index("name", unique=True)
    database.permissions.create_index("name", unique=True)

    sync_roles_and_permissions(database)

    credentials = (
        settings.initial_admin_email,
        settings.initial_admin_name,
        settings.initial_admin_password,
    )
    if any(credentials) and not all(credentials):
        raise ValueError(
            "Para crear el administrador inicial configura INITIAL_ADMIN_EMAIL, "
            "INITIAL_ADMIN_NAME e INITIAL_ADMIN_PASSWORD."
        )

    if all(credentials) and database.users.count_documents({}) == 0:
        if len(settings.initial_admin_password) < 12:
            raise ValueError("INITIAL_ADMIN_PASSWORD debe tener al menos 12 caracteres.")
        admin_email = normalize_admin_email(settings.initial_admin_email)
        database.users.insert_one(
            {
                "_id": str(uuid4()),
                "name": settings.initial_admin_name.strip(),
                "surname": "",
                "email": admin_email,
                "password_hash": hash_password(settings.initial_admin_password),
                "roles": ["admin"],
                "is_active": True,
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
            }
        )
    elif database.users.count_documents({}) == 0:
        logger.warning(
            "No hay usuarios. Configure INITIAL_ADMIN_EMAIL, INITIAL_ADMIN_NAME e "
            "INITIAL_ADMIN_PASSWORD para crear el primer administrador."
        )
