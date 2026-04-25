from typing import Annotated
from uuid import UUID

from fastapi import Header

from app.core.config import get_settings


def get_current_user_id(
    x_user_id: Annotated[UUID | None, Header(alias="X-User-Id")] = None,
) -> UUID:
    """MVP ownership hook; replace with real auth when auth is introduced."""

    return x_user_id or get_settings().default_user_id
