import logging
import time
from functools import wraps

logger = logging.getLogger(__name__)

def ttl_cache(ttl_seconds=600):
    """
        Decorator implementing a simple in-memory TTL cache.

        Cached results expire after the specified TTL (time-to-live).
        This reduces repeated network calls when scraping the same URLs.

        Args:
            ttl_seconds (int): Cache expiration time in seconds.

        Behavior:
            - Stores function results in memory.
            - Returns cached value if it exists and has not expired.
            - Recomputes and updates cache after expiration.

        Notes:
            - Cache key is based on the function URL argument.
            - Suitable for lightweight scraping tasks.

        Example:
            @ttl_cache(600)  # cache responses for 10 minutes
            def fetch(url):
                return client.get(url)
    """
    cache = {}

    def decorator(func):
        @wraps(func)
        def wrapper(self, url, *args, **kwargs):
            key = str(url)
            now = time.time()

            if key in cache:
                result, timestamp = cache[key]
                if (now - timestamp) < ttl_seconds:
                    logger.info(f"Cache hit for {url}")
                    return result

            result = func(self, url, *args, **kwargs)

            if result:
                cache[key] = (result, now)

            return result

        return wrapper
    return decorator