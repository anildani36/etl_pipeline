import importlib
import pkgutil


def auto_import(package_name: str):
    package = importlib.import_module(package_name)

    for _, module_name, is_pkg in pkgutil.walk_packages(
            package.__path__,
            package.__name__ + "."
    ):
        importlib.import_module(module_name)


def initialize_registry():
    registry_list = ["collection", "extraction", "post_processor", "transformation"]

    for module in registry_list:
        auto_import(module)

