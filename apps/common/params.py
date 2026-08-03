"""Query parameter parsing for public endpoints.

The anonymous endpoints (mosques, prayer times, qibla) are hit directly from the
mobile client, so a missing or malformed parameter has to come back as a 400
with a readable message instead of surfacing as an unhandled KeyError/ValueError.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from rest_framework.exceptions import ValidationError

_MISSING = object()


def _require(params: Mapping[str, str], name: str, default):
    value = params.get(name, _MISSING)
    if value is _MISSING or value == "":
        if default is _MISSING:
            raise ValidationError({name: "Bu alan zorunludur."})
        return None
    return value


def get_float(
    params: Mapping[str, str],
    name: str,
    *,
    default: float | object = _MISSING,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    raw = _require(params, name, default)
    if raw is None:
        return default  # type: ignore[return-value]
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValidationError({name: "Sayısal bir değer olmalıdır."}) from None
    if minimum is not None and value < minimum:
        raise ValidationError({name: f"En az {minimum} olmalıdır."})
    if maximum is not None and value > maximum:
        raise ValidationError({name: f"En fazla {maximum} olmalıdır."})
    return value


def get_int(
    params: Mapping[str, str],
    name: str,
    *,
    default: int | object = _MISSING,
    minimum: int | None = None,
    maximum: int | None = None,
) -> int:
    raw = _require(params, name, default)
    if raw is None:
        return default  # type: ignore[return-value]
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ValidationError({name: "Tam sayı olmalıdır."}) from None
    # Out-of-range values are clamped rather than rejected: a client asking for
    # more results than we serve should still get an answer.
    if minimum is not None:
        value = max(value, minimum)
    if maximum is not None:
        value = min(value, maximum)
    return value


def get_date(params: Mapping[str, str], name: str, *, default: date | None = None) -> date:
    raw = params.get(name)
    if not raw:
        if default is not None:
            return default
        raise ValidationError({name: "Bu alan zorunludur."})
    try:
        return date.fromisoformat(raw)
    except ValueError:
        raise ValidationError({name: "YYYY-AA-GG biçiminde olmalıdır."}) from None
