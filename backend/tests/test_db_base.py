import app.models  # noqa: F401
from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


def test_db_base_is_configured() -> None:
    assert Base.metadata is not None
    assert hasattr(UUIDPrimaryKeyMixin, "id")
    assert hasattr(TimestampMixin, "created_at")
    assert hasattr(TimestampMixin, "updated_at")
    assert hasattr(TimestampMixin, "deleted_at")


def test_day3_models_are_registered() -> None:
    expected_tables = {
        "permission",
        "project",
        "project_member",
        "project_module",
        "role",
        "role_permission",
        "user_account",
        "user_role",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))
