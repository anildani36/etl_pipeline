import re

from core import register
from post_processor.toc_sort_generator import TOCSortKeyGenerator


@register("post_processor", "virginia_admin_toc_sort")
class VirginiaTOCSortGenerator(TOCSortKeyGenerator):

    def __init__(self):
        pass

    def process(self, citation: str) -> str:
        """
            Example:
                Citation: 18 VAC 110-20-630
                TOC Sort Key: 1 01800 11000 02000 00000 00000 00000 00000 0630 0000 0000
        """
        # Format: [Title]VAC[Agency]-[Chapter]-[Section]
        pattern = r"(\d+)\sVAC\s(\d+)-(\d+)-(\d+)"

        match = re.search(pattern, citation.strip())
        if not match:
            # Return original or handle error if format is completely unrecognized
            raise Exception(f"Unsupported citation format: {citation}")

        # Extract parts and convert to integers for padding
        title_part: str = match.group(1)
        agency_part: str = match.group(2)
        chapter_part: str = match.group(3)
        section_part: str = match.group(4)

        return self.generate_toc_sort_key(1, [
            title_part,
            agency_part,
            chapter_part,
            "00000",
            "00000",
            "00000",
            "00000",
            ],
            section_part
        )

