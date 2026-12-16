"""Protection for the one endpoint that spends money: the copilot.

Both checks are kept in memory, so they apply per server process. Behind a proxy, start uvicorn
with ``--proxy-headers`` or every visitor shares one address.
"""

from __future__ import annotations

import hmac
import os
import time
from collections import deque
from typing import Optional

TOKEN_VARIABLE = "RETROFITIQ_DEMO_TOKEN"
TOKEN_HEADER = "X-Demo-Token"
RATE_VARIABLE = "RETROFITIQ_COPILOT_RATE_PER_MINUTE"
DEFAULT_RATE = 10
WINDOW_SECONDS = 60.0


def positive_int(variable: str, default: int) -> int:
    """An unset, unreadable or non-positive setting falls back to the default."""
    try:
        value = int(os.environ.get(variable, ""))
    except ValueError:
        return default
    return value if value > 0 else default


def demo_token() -> str:
    return os.environ.get(TOKEN_VARIABLE, "").strip()


def token_accepted(sent: Optional[str]) -> bool:
    """Open when no token is configured, which is the local-development default."""
    expected = demo_token()
    return not expected or hmac.compare_digest((sent or "").encode(), expected.encode())


class RateLimit:
    """A sliding one-minute window per caller."""

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.calls: dict[str, deque] = {}

    def retry_after(self, caller: str) -> int:
        """0 and the call is counted, or the number of seconds to wait."""
        now = self.clock()
        for key in [k for k, seen in self.calls.items() if not seen or now - seen[-1] >= WINDOW_SECONDS]:
            del self.calls[key]
        seen = self.calls.setdefault(caller, deque())
        while seen and now - seen[0] >= WINDOW_SECONDS:
            seen.popleft()
        if len(seen) >= positive_int(RATE_VARIABLE, DEFAULT_RATE):
            return max(1, int(WINDOW_SECONDS - (now - seen[0])) + 1)
        seen.append(now)
        return 0

    def reset(self) -> None:
        self.calls.clear()


copilot_limit = RateLimit()


ORIGINS_VARIABLE = "RETROFITIQ_ALLOWED_ORIGINS"
LOCAL_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173", "http://127.0.0.1:4173"]


def allowed_origins() -> list[str]:
    """Comma-separated list from the environment; the local dev and preview addresses when unset.

    "*" is ignored: the origins must be named.
    """
    listed = [o.strip().rstrip("/") for o in os.environ.get(ORIGINS_VARIABLE, "").split(",")]
    return [o for o in listed if o and o != "*"] or LOCAL_ORIGINS
