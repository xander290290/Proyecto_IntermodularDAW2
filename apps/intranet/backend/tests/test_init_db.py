import mongomock
import pytest

from app.core.config import Settings
from app.db.init_db import initialize_database


def admin_settings(email: str) -> Settings:
    return Settings(
        _env_file=None,
        initial_admin_email=email,
        initial_admin_name="Admin",
        initial_admin_password="AdminPassword123!",
    )


@pytest.mark.parametrize("email", ["admin@intranet.local", "no-es-un-email"])
def test_invalid_initial_admin_email_is_rejected(email):
    database = mongomock.MongoClient().intranet_test

    with pytest.raises(ValueError, match="INITIAL_ADMIN_EMAIL"):
        initialize_database(database, admin_settings(email))

    assert database.users.count_documents({}) == 0


def test_initial_admin_email_is_normalized():
    database = mongomock.MongoClient().intranet_test

    initialize_database(database, admin_settings(" Admin@Centro.es "))

    assert database.users.find_one()["email"] == "admin@centro.es"
