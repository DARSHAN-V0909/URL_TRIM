import random
import string

SHORT_CODE_LENGTH = 7
CHARSET = string.ascii_letters + string.digits  # a-z, A-Z, 0-9


def generate_short_code(length: int = SHORT_CODE_LENGTH) -> str:
    """
    Generate a random alphanumeric short code.

    Args:
        length: Number of characters in the short code (default: 7).

    Returns:
        A random alphanumeric string of the given length.
    """
    return "".join(random.choices(CHARSET, k=length))
