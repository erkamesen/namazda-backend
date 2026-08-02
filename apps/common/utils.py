from __future__ import annotations

import math
import secrets
from datetime import datetime, timezone


def generate_invite_code() -> str:
    return f"NAMAZDA-{secrets.token_hex(3).upper()}"


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    radius = 6371000
    phi_1 = math.radians(lat1)
    phi_2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi_1) * math.cos(phi_2) * math.sin(d_lambda / 2) ** 2
    return int(2 * radius * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)
