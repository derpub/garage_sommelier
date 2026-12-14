"""
Заглушки внешних API (FAPI Catalog / VIN Decoder Vehicle).
Позволяют запустить бота без реальных ключей.
"""


async def decode_vin(vin: str) -> dict:
    """Mock-расшифровка VIN."""
    return {
        "vin": vin.upper(),
        "make": "Toyota",
        "model": "Camry",
        "year": 2018,
        "engine": "2.5L",
    }


async def get_parts(make: str, model: str, year: int, query: str) -> list[dict]:
    """Mock-подбор запчастей и аналогов с привязкой к марке/модели."""
    # Базовый набор для Toyota Camry
    if make.lower() == "toyota" and model.lower() == "camry":
        return [
            {
                "oem": "04152-YZZA1",
                "analogs": [
                    {"brand": "MANN", "part_number": "HU 6006 z", "price": 650},
                    {"brand": "MAHLE", "part_number": "OX 416D", "price": 720},
                    {"brand": "KNECHT", "part_number": "OX 416D", "price": 700},
                ],
            }
        ]

    # Набор для BMW 3 Series
    if make.lower() == "bmw" and model.lower() == "3 series":
        return [
            {
                "oem": "11427541827",
                "analogs": [
                    {"brand": "MANN", "part_number": "HU 816 x", "price": 950},
                    {"brand": "MAHLE", "part_number": "OX 404D", "price": 1020},
                    {"brand": "Bosch", "part_number": "F 026 407 007", "price": 990},
                ],
            }
        ]

    # Универсальный набор для остальных
    return [
        {
            "oem": "00000-00000",
            "analogs": [
                {"brand": "GenericBrand", "part_number": "GEN-001", "price": 500},
                {"brand": "GenericBrand2", "part_number": "GEN-002", "price": 550},
                {"brand": "GenericBrand3", "part_number": "GEN-003", "price": 600},
            ],
        }
    ]