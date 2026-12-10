from datetime import datetime, timezone
import logging
from uuid import uuid4

from pydantic import EmailStr, TypeAdapter, ValidationError
from pymongo.database import Database

from app.core.config import Settings
from app.core.security import hash_password

DEFAULT_ROLES = (
    {
        "name": "admin",
        "description": "Acceso total a la intranet.",
        "permissions": ["*"],
    },
    {
        "name": "profesor",
        "description": "Acceso estandar del profesorado.",
        "permissions": ["announcements.read"],
    },
    {
        "name": "director",
        "description": "Acceso de direccion y supervision.",
        "permissions": ["users.read", "roles.read", "announcements.read"],
    },
    {
        "name": "staff",
        "description": "Acceso de gestion general.",
        "permissions": ["users.read", "roles.read"],
    },
)
logger = logging.getLogger(__name__)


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

    for role in DEFAULT_ROLES:
        database.roles.update_one(
            {"name": role["name"]},
            {"$setOnInsert": role},
            upsert=True,
        )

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
