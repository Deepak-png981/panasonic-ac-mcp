"""Small utility helpers shared by the client layer."""

from __future__ import annotations

INVALID_FLOAT = -1.0


def to_float(value: str | float | int | None) -> float:
    """Convert ``value`` to ``float``.

    Returns :data:`INVALID_FLOAT` (``-1.0``) when the value is ``None`` or
    cannot be parsed. The MirAIe firmware sometimes emits empty strings or
    non-numeric placeholders for sensor values, so the loose contract is
    intentional.
    """

    if value is None:
        return INVALID_FLOAT
    try:
        return float(value)
    except (TypeError, ValueError):
        return INVALID_FLOAT
