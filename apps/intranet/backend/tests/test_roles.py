"""Tests de los endpoints de roles.

Comprueban que un usuario autenticado puede listar los roles definidos en la
memoria y consultar los permisos de un rol, y que pedir los permisos de un rol
inexistente devuelve 404.
"""

from app.core.roles import TEACHER_PERMISSIONS


def test_authenticated_user_can_read_roles_and_permissions(client, login):
    tokens = login()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    roles = client.get("/api/intranet/v1/roles", headers=headers)
    assert roles.status_code == 200
    assert {role["name"] for role in roles.json()} == {
        "admin",
        "profesor",
        "equipo_directivo",
        "jefatura_estudios",
        "secretaria",
        "responsable_rmi",
        "admin_rrss",
    }

    permissions = client.get(
        "/api/intranet/v1/roles/profesor/permissions",
        headers=headers,
    )
    assert permissions.status_code == 200
    assert permissions.json() == list(TEACHER_PERMISSIONS)


def test_unknown_role_returns_404(client, login):
    tokens = login()
    response = client.get(
        "/api/intranet/v1/roles/unknown/permissions",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert response.status_code == 404
