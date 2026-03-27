import random
import time


def polite_delay(min_delay=1, max_delay=3):
    """
        Decorator to introduce a random delay before executing a function.

        This helps mimic human browsing behavior and reduces the risk of
        triggering anti-scraping mechanisms on websites.

        Args:
            min_delay (float): Minimum delay in seconds.
            max_delay (float): Maximum delay in seconds.

        Behavior:
            - Sleeps for a random time between min_delay and max_delay
              before executing the wrapped function.

        Example:
            @polite_delay(1, 3)
            def fetch(url):
                return client.get(url)
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            delay = random.uniform(min_delay, max_delay)
            time.sleep(delay)
            return func(*args, **kwargs)

        return wrapper

    return decorator
