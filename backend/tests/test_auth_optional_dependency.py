import pytest
from fastapi import HTTPException

from app.utils.dependencies import get_current_user_optional
from app.utils.security import create_access_token


@pytest.mark.asyncio
async def test_get_current_user_optional_returns_none_without_token(db_session):
    user = await get_current_user_optional(token=None, db=db_session)
    assert user is None


@pytest.mark.asyncio
async def test_get_current_user_optional_raises_for_invalid_token(db_session):
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user_optional(token="invalid.token.value", db=db_session)

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_optional_returns_user_with_valid_token(db_session, test_user):
    token = create_access_token(data={"sub": str(test_user.user_id), "email": test_user.email})
    user = await get_current_user_optional(token=token, db=db_session)

    assert user is not None
    assert str(user.user_id) == str(test_user.user_id)