from datetime import timedelta

import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


def test_password_hash_can_be_verified() -> None:
    password_hash = get_password_hash("secret")

    assert verify_password("secret", password_hash)
    assert not verify_password("wrong", password_hash)


def test_access_token_round_trip() -> None:
    token = create_access_token("admin")

    assert decode_access_token(token) == "admin"


def test_expired_token_is_rejected() -> None:
    token = create_access_token("admin", expires_delta=timedelta(seconds=-1))

    with pytest.raises(ValueError):
        decode_access_token(token)
