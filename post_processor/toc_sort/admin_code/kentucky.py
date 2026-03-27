import re

from core import register
from post_processor.toc_sort_generator import TOCSortKeyGenerator


@register("post_processor", "kentucky_admin_toc_sort")
class KentuckyTOCSortGenerator(TOCSortKeyGenerator):

    def __init__(self):
        pass

    def process(self, citation: str) -> str:
        """
            Example:
                Citation: 001 KAR 004:005
                TOC Sort Key: 1 00100 00400 00000 00000 00000 00000 00000 0005 0000 0000
        """
        # Format: [Title] KAR [Chapter]:[Regulation]
        pattern = r"(\d+)\sKAR\s(\d+):(\d+)"

        match = re.search(pattern, citation.strip())
        if not match:
            raise Exception(f"Unsupported citation format: {citation}")

        # Extract parts and convert to integers for padding
        title_part = int(match.group(1))
        chapter_part = int(match.group(2))
        reg_part = int(match.group(3))

        return self.generate_toc_sort_key(1, [
            title_part,
            chapter_part,
            "00000",
            "00000",
            "00000",
            "00000",
            "00000",
            ],
            reg_part
        )
