import re
from typing import Literal, List, Union


class TOCSortKeyGenerator:

    def __init__(self):
        self.DEFAULT_SORT_KEY = "9" * 48

    def generate_toc_sort_key(self, doc_type: int, levels: List[Union[str, int, None]], section: Union[str, int, None] = 0) -> str:
        """
            Generates 48-character TOC sort key based on citation.

            TOC Sort Key Template:
                [Doc Type][Level 1][Level 2][Level 3][Level 4][Level 5][Level 6][Level 7][Section][Section Float][Reserved]

            Segment	    Purpose	            Format	                    Chars	Total
            -------------------------------------------------------------------------
            Doc Type	Sorting Priority	0=Preface,                  1	    01
                                            1=Standard,
                                            2=Appx/Form
            Level 1	    Primary Heading     3 digits + 2 alpha/float	5       06
            Level 2	    Heading	            3 digits + 2 alpha/float	5	    11
            Level 3	    Heading             3 digits + 2 alpha/float	5	    16
            Level 4	    Heading	            3 digits + 2 alpha/float	5	    21
            Level 5	    Heading	            3 digits + 2 alpha/float	5	    26
            Level 6	    Heading	            3 digits + 2 alpha/float	5	    31
            Level 7	    Heading	            3 digits + 2 alpha/float	5	    36
            Section	    Main Number	        4 digits	                4       40
            Sec Float	Decimal Part        4 digits	                4	    44
            Reserved	Buffer / Padding	4 digits                    4       48

            Args:
                doc_type (int): Document type
                levels (List[Union[str, int, None]]): List of up to 7 values.
                section (Union[str, int, None]): Section number.

            Returns:
                toc_sort_key (str): 48 character TOC sort key
        """
        # 1. Doc Type (1 char)
        key = str(doc_type)

        # 2. Levels 1-7 (35 chars)
        # Pad list to 7 elements
        padded_levels = (levels + [None] * 7)[:7]
        for lvl in padded_levels:
            key += self._parse_level(lvl)

        # 3. Section & Float (8 chars)
        sec_str = str(section or "0.0")
        sec_parts = sec_str.split('.')
        main_sec = f"{int(sec_parts[0]):04}"[-4:]
        float_sec = f"{sec_parts[1]:<04}"[:4] if len(sec_parts) > 1 else "0000"
        key += f"{main_sec}{float_sec}"

        # 4. Reserved Padding (4 chars)
        key += "0000"

        if len(key) != 48:
            return self.DEFAULT_SORT_KEY

        return key

    def _parse_level(self, value: Union[str, int, None]) -> str:
        """
        Processes a level input (e.g., '19A' or 19) into a 5-digit bucket.
        Logic: 3-digit main number + 2-digit suffix.
        """
        if value is None:
            return "00000"

        # Extract digits and non-digits
        val_str = str(value).strip()
        match = re.match(r"(\d+)?([A-Za-z.]+)?", val_str)
        num_part = match.group(1) or "0"
        suffix_part = (match.group(2) or "").replace(".", "")

        num_out = f"{int(num_part):03}"[-3:]  # Keep last 3 digits
        suffix_out = self._normalize_suffix(suffix_part)

        return f"{num_out}{suffix_out}"

    def _normalize_suffix(self, value: str, mode: Literal["alpha", "roman"] = "alpha") -> str:
        """
            Dispatcher to handle the 2-digit conversion.

            Args:
                value (str): The value to normalize.
                mode (Literal["alpha", "roman"]): The mode to use.

            Returns:
                str: The normalized value.
        """
        if not value:
            return "00"

        if mode == "roman":
            return self.__roman_to_number(value)
        return self.__alpha_to_number(value)

    def __alpha_to_number(self, alpha_str: str) -> str:
        """
            Maps A -> 01, Z -> 26, AA -> 27.
            Returns a 2-character string padded with zero.

            Args:
                alpha_str: Alphanumeric string.

            Returns:
                2-character string padded with zero.

        """
        alpha_str = alpha_str.upper().strip()
        result = 0
        for char in alpha_str:
            if not char.isalpha():
                continue
            # Standard base-26 conversion
            result = result * 26 + (ord(char) - ord('A') + 1)

        if result > 99:
            # Fallback or error if JX exceeds 99;
            # for BSN integrity, we cap or wrap.
            result = 99

        return f"{result:02}"

    def __roman_to_number(self, roman_str: str) -> str:
        """
            Converts Roman numerals up to XCIX (99) to a 2-digit string.

            Args:
                roman_str: Roman numeral string.

            Returns:
                2-character string padded with zero.
        """
        roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}
        roman_str = roman_str.upper().strip()
        total = 0
        prev_value = 0

        for char in reversed(roman_str):
            if char not in roman_map:
                continue
            curr_value = roman_map[char]
            if curr_value < prev_value:
                total -= curr_value
            else:
                total += curr_value
            prev_value = curr_value

        # Cap at 99 for our 2-digit BSN bucket
        total = min(total, 99)
        return f"{total:02}"


if __name__ == "__main__":
    # 18 VAC 110-20-630
    toc_sort = TOCSortKeyGenerator()
    # key = toc_sort.generate_toc_sort_key(
    #     1, [
    #         18,
    #         110,
    #         20,
    #         "00000",
    #         "00000",
    #         "00000",
    #         "00000",
    #     ],
    #     630
    # )
    # 001 KAR 004:005
    key = toc_sort.generate_toc_sort_key(1, [
            1,
            4,
            "00000",
            "00000",
            "00000",
            "00000",
            "00000",
            ],
            5
        )
    print(key)