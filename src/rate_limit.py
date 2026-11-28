import time
from collections import deque
from threading import Lock

requests = deque()
lock = Lock()


def check_rate_limit():
    with lock:
        now = time.monotonic()

        while requests and now - requests[0] >= 86400:
            requests.popleft()

        recent = sum(
            now - t < 60 for t in requests
        )

        if recent >= 5:
            raise ValueError("Minute usage limit reached.")

        if len(requests) >= 50:
            raise ValueError("Daily usage limit reached.")

        requests.append(now)
