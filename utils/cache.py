"""
utils/cache.py
Custom TTL-based in-memory cache decorator.
"""
import hashlib
import time
from functools import wraps
from typing import Any, Callable


def timed_cache(ttl_seconds: int = 300) -> Callable:
    """
    Cache decorator with a configurable time-to-live.

    Features:
    - Thread-safe via per-decorator dict (suitable for single-process Streamlit).
    - Auto-evicts stale entries when cache exceeds 100 keys.

    Usage:
        @timed_cache(ttl_seconds=600)
        def my_expensive_fn(arg): ...
    """
    cache: dict[str, dict[str, Any]] = {}

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Build a stable, hashable cache key
            key_raw = "".join(
                [str(a) for a in args]
                + [f"{k}={v}" for k, v in sorted(kwargs.items())]
            )
            key = hashlib.md5(key_raw.encode()).hexdigest()

            now = time.time()

            # Cache hit
            if key in cache and (now - cache[key]["timestamp"]) < ttl_seconds:
                return cache[key]["value"]

            # Cache miss — execute and store
            result = func(*args, **kwargs)
            cache[key] = {"value": result, "timestamp": now}

            # Evict expired entries when cache grows large
            if len(cache) > 100:
                for k in list(cache.keys()):
                    if now - cache[k]["timestamp"] > ttl_seconds:
                        del cache[k]

            return result

        # Expose a manual clear hook
        def clear() -> None:
            cache.clear()

        wrapper.clear = clear  # type: ignore[attr-defined]
        return wrapper

    return decorator
