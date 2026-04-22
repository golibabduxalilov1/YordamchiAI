import time
from collections import defaultdict
from config import settings


class RateLimiter:
    def __init__(self):
        self._requests: dict[int, list[float]] = defaultdict(list)

    def is_allowed(self, user_id: int) -> bool:
        now = time.time()
        window_start = now - settings.RATE_LIMIT_WINDOW
        self._requests[user_id] = [t for t in self._requests[user_id] if t > window_start]
        if len(self._requests[user_id]) >= settings.RATE_LIMIT_MESSAGES:
            return False
        self._requests[user_id].append(now)
        return True


rate_limiter = RateLimiter()
