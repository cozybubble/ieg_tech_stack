import random
import time

import requests

BASE_URL = "http://localhost:8000"
ROUTES = [("/ok", 0.7), ("/slow", 0.2), ("/error", 0.1)]


def pick_route() -> str:
    r = random.random()
    cumulative = 0.0
    for route, weight in ROUTES:
        cumulative += weight
        if r <= cumulative:
            return route
    return "/ok"


def run(duration_seconds: int = 180, interval_seconds: float = 0.05) -> None:
    started = time.time()
    total = 0
    errors = 0

    while time.time() - started < duration_seconds:
        route = pick_route()
        try:
            resp = requests.get(f"{BASE_URL}{route}", timeout=5)
            total += 1
            if resp.status_code >= 500:
                errors += 1
        except requests.RequestException:
            total += 1
            errors += 1
        time.sleep(interval_seconds)

    print(f"Load test finished. total={total}, errors={errors}")


if __name__ == "__main__":
    run()
