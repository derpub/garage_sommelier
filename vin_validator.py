import re

VIN_PATTERN = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")


def is_valid_vin(vin: str) -> bool:
    """Проверка формата VIN: 17 символов, латиница без I/O/Q + цифры."""
    if not vin:
        return False
    return bool(VIN_PATTERN.match(vin.upper()))