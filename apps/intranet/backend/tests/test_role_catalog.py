"""Tests del catálogo de roles y permisos (memoria técnica, apartado 5.9.1).

Comprueban que los roles solo usan permisos declarados en el catálogo, que los
perfiles por competencias conservan los permisos del perfil estándar, que solo
el equipo directivo accede al dashboard y a la auditoría, que al arrancar se
actualizan los permisos de roles ya existentes y que los roles antiguos se
eliminan solo si ningún usuario los tiene asignados.
"""

from datetime import datetime, timezone

import mongomock

from app.core.config import Settings
from app.core.roles import (
    ALL_PERMISSIONS,
    DEFAULT_ROLES,
    PERMISSIONS,
    TEACHER_PERMISSIONS,
)
from app.db.init_db import initialize_database


def empty_settings() -> Settings:
    return Settings(_env_file=None)


def test_every_role_permission_is_in_the_catalog():
    for role in DEFAULT_ROLES:
        for permission in role["permissions"]:
            assert permission == ALL_PERMISSIONS or permission in PERMISSIONS, (
                f"{role['name']} usa un permiso no declarado: {permission}"
            )


def test_competence_roles_keep_teacher_permissions():
    for role in DEFAULT_ROLES:
        if role["name"] != "admin":
            assert set(TEACHER_PERMISSIONS) <= set(role["permissions"])


def test_only_management_roles_see_dashboard_and_audit():
    with_dashboard = {
        role["name"]
        for role in DEFAULT_ROLES
        if "dashboard.read" in role["permissions"]
    }
    with_audit = {
        role["name"] for role in DEFAULT_ROLES if "audit.read" in role["permissions"]
    }
    assert with_dashboard == {"equipo_directivo"}
    assert with_audit == {"equipo_directivo"}


def test_init_db_updates_permissions_of_existing_roles():
    database = mongomock.MongoClient().intranet_test
    database.roles.insert_one(
        {"name": "profesor", "description": "Antiguo", "permissions": ["announcements.read"]}
    )

    initialize_database(database, empty_settings())

    profesor = database.roles.find_one({"name": "profesor"})
    assert profesor["permissions"] == list(TEACHER_PERMISSIONS)
    assert database.permissions.count_documents({}) == len(PERMISSIONS)


def test_unused_legacy_roles_are_removed_and_used_ones_are_kept():
    database = mongomock.MongoClient().intranet_test
    database.roles.insert_many(
        [
            {"name": "director", "description": "", "permissions": []},
            {"name": "staff", "description": "", "permissions": []},
        ]
    )
    database.users.insert_one(
        {
            "_id": "user-1",
            "email": "staff@centro.es",
            "roles": ["staff"],
            "created_at": datetime.now(timezone.utc),
        }
    )

    initialize_database(database, empty_settings())

    assert database.roles.find_one({"name": "director"}) is None
    assert database.roles.find_one({"name": "staff"}) is not None
