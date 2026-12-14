import json
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "http://backend:5000"  # the compose service name


def try_create():
    payload = json.dumps({"title": "Buy groceries"}).encode()
    req = urllib.request.Request(
        f"{BASE_URL}/api/todos",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = json.loads(resp.read())
        return resp.status, body


def try_count():
    req = urllib.request.Request(
        f"{BASE_URL}/api/todos/count",
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = json.loads(resp.read())
        return resp.status, body


def main():
    # The backend may still be booting; retry for a while before giving up.
    for attempt in range(1, 31):
        try:
            status, body = try_create()
            if not (status == 201 and body.get("title") == "Buy groceries"):
                print("TEST FAILED: unexpected response", status, body)
                return 1

            count_status, count_body = try_count()
            if count_status == 200 and "count" in count_body:
                print("TEST PASSED:", body, count_body)
                return 0

            print("TEST FAILED: unexpected count response", count_status, count_body)
            return 1
        except urllib.error.URLError as exc:
            print(f"attempt {attempt}: backend not ready ({exc}); retrying...")
            time.sleep(2)

    print("TEST FAILED: backend never became reachable")
    return 1


if __name__ == "__main__":
    sys.exit(main())
