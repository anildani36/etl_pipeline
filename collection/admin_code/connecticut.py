from collection.http_collector import HttpCollector
from core.registry import register


@register("collector", "connecticut_admin")
class ConnecticutCollector(HttpCollector):

    def collect(self):
        """
        Collect the data from state site using http collector

        Returns:
            None
        """
        pass