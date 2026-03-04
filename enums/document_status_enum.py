from enum import Enum
from typing import Optional


class DocumentStatusEnum(Enum):
    CURRENT = "current"
    REPEALED = "repealed"
    REMOVED = "removed"
    TRANSFERRED = "transferred"

    @classmethod
    def from_string(cls, status_str: Optional[str]) -> "DocumentStatusEnum":
        if not status_str:
            return cls.CURRENT

        # Normalize the string
        normalized = status_str.strip().lower()

        try:
            # Attempt to return the matching Enum member
            return cls(normalized)
        except ValueError:
            # Fallback for unexpected status types (e.g., "expired", "withdrawn")
            return cls.CURRENT