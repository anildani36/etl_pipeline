from collection.http_collector import HttpCollector
from core.registry import register


@register("collector", "california_admin")
class CaliforniaCollector(HttpCollector):

    def collect(self):
        """
        Collect the data from state site using http collector

        Returns:
            None
        """
        pass