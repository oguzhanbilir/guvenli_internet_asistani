"""Per-process request cap for the analysis endpoint."""

from __future__ import annotations

import os
import time

from fastapi import HTTPException

_buckets: dict[str, list[float]] = {}


def reset_rate_limits() -> None:
    _buckets.clear()


def enforce_rate_limit(key: str) -> None:
    limit = int(os.environ.get("ANALYZE_RATE_LIMIT", "8"))
    window = float(os.environ.get("ANALYZE_RATE_WINDOW", "60"))
    now = time.monotonic()
    hits = [stamp for stamp in _buckets.get(key, []) if now - stamp < window]
    if len(hits) >= limit:
        raise HTTPException(
            status_code=429,
            detail="Çok fazla analiz isteği. Bir dakika sonra yeniden deneyin.",
        )
    hits.append(now)
    _buckets[key] = hits
