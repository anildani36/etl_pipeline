from typing import Dict, Callable

REGISTRY: Dict[str, Dict[str, Callable]] = {
    "collector": {},
    "extractor": {},
    "transformer": {},
    "post_processor": {},
}

def register(category: str, name: str):
    def decorator(cls):
        REGISTRY[category][name] = cls
        return cls
    return decorator


def get_component(category: str, name: str):
    return REGISTRY[category][name]
