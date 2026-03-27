from enum import Enum
from typing import Optional


class PostProcessorEnum(Enum):
    MARKUP = "markup"
    TOC_SORT = "toc_sort"
    CSI = "csi"
    LST = "lst"

    @classmethod
    def from_string(cls, name: Optional[str]) -> "PostProcessorEnum":
        if not name:
            raise ValueError(f"Invalid post process config!! Unknown post processor: {name}")

        # Normalize the string
        normalized = name.strip().lower()

        try:
            # Attempt to return the matching Enum member
            return cls(normalized)
        except ValueError:
            raise ValueError(f"Unknown post processor {name}")
