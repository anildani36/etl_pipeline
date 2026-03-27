import threading
import time


def rate_limit(calls_per_sec: float):
    """
        Decorator to enforce a maximum number of function calls per second.

        This is useful for avoiding API rate limits and implementing polite
        scraping behavior when sending HTTP requests.

        Args:
            calls_per_sec (float): Maximum number of allowed calls per second.

        Behavior:
            - If the decorated function is called faster than allowed,
              execution will sleep until the next permitted interval.
            - Thread-safe using a lock.

        Example:
            @rate_limit(1)  # allow 1 request per second
            def fetch(url):
                return client.get(url)
    """
    interval = 1.0 / calls_per_sec
    lock = threading.Lock()
    last_called = [0.0]

    def decorator(func):
        def wrapper(*args, **kwargs):
            with lock:
                elapsed = time.time() - last_called[0]
                if elapsed < interval:
                    time.sleep(interval - elapsed)

                result = func(*args, **kwargs)
                last_called[0] = time.time()
                return result

        return wrapper

    return decorator
