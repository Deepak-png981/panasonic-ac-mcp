"""Represents an authenticated MirAIe user."""

from dataclasses import dataclass


@dataclass
class User:
    """An authenticated MirAIe user with a bearer token."""

    access_token: str
    expires_in: int
    refresh_token: str
    user_id: str
